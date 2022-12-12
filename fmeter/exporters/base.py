import glob
import io
import multiprocessing
import os.path
import shutil
import threading
import time
import traceback
from datetime import datetime
from mimetypes import MimeTypes

import eventlet
from flask import send_file
from flask_babel import gettext as _

from sqlalchemy import asc

import fmeter
from fmeter.common import LoggableMixin
from fmeter.exceptions import ExportException
from fmeter.measurements.base import MeasureService
from fmeter.models import MeasureResult, Workstation, Equipment, Antenna
from fmeter.models import MeasureRun, Measure, db_session

from .db import ExporterDataAccessObject

kernel = fmeter.get_kernel()
socket = fmeter.get_kernel().socketio


def onerror(func, path, exc_info):
    """
    Error handler for ``shutil.rmtree``.

    If the error is due to an access error (read only file)
    it attempts to add write permission and then retries.

    If the error is for another reason it re-raises the error.

    Usage : ``shutil.rmtree(path, onerror=onerror)``
    """
    import stat
    if not os.access(path, os.W_OK):
        # Is the error an access error ?
        os.chmod(path, stat.S_IWUSR)
        func(path)


class ExportFeedback(LoggableMixin):
    """
    Exportok websocket visszajelzeseit kezelo osztaly
    """

    def __init__(self):
        super().__init__()

    @property
    def log_name(self) -> str:
        return 'export-feedback'

    @staticmethod
    def generate_timestamp() -> str:
        return datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")

    def emit_state(self, text=None, finished=False):
        """
        Allapot frissites.
        :param text: Naplo uzenet
        :param finished: Indikator leptetes
        :return:
        """
        if text is None:
            kernel.socketio.emit("export_state", {
                'finished': finished
            })
        else:
            kernel.socketio.emit("export_state", {
                'timestamp': self.generate_timestamp(),
                'text_log': text,
                'finished': finished
            })

    def emit_number_of_runs(self, size_of_volume):
        """
        Indikator maximalis lepesinek beallitasa
        :param size_of_volume: Maximum leptek
        :return:
        """
        kernel.socketio.emit("export_state", {
            'num_of_runs': size_of_volume
        })


class BaseExporter(LoggableMixin):
    pool = eventlet.GreenPool(size=kernel.app.config['EXPORT_POOL_SIZE'])

    """
    Export ososztaly. Felossege, hogy az aktualis munka-konyvtar tartalmat tomoriti, és letoltesre elokesziti,majd
    letoltes utan takarit.
    """

    TIMESTAMP_FORMAT_IN_NAMES = "%Y_%m_%d-%H_%M_%S"
    TIMESTAMP_FORMAT_IN_FEEDBACK = "%Y-%m-%d %H:%M:%S"

    def __init__(self, workstation, equipment, with_images=True, only_last_image=True, working_directory=None):
        super().__init__()
        self.equipment = equipment
        self.workstation = workstation
        self.measure_service = None
        self.measure = None

        self.with_images = with_images
        self.only_last_image = only_last_image

        self.dao = ExporterDataAccessObject(equipment=equipment)
        self.feedback = ExportFeedback()

        self.working_directory = working_directory

    @property
    def dpi(self):
        return kernel.app.config['EXPORT_IMAGE_DPI']

    @property
    def image_width(self):
        return kernel.app.config['EXPORT_RESOUTION_WIDTH']

    @property
    def image_height(self):
        return kernel.app.config['EXPORT_RESOUTION_HEIGHT']

    @property
    def service(self):
        """
        Aktualis meres szerviz
        :return:
        """
        if self.measure_service is None:
            self.measure_service = kernel.service(self.equipment.slug)
        return self.measure_service

    @property
    def export_root_directory_name(self):
        """
        Export konyvtar abszolut utvonal
        :return:
        """
        return os.path.join(kernel.app.config['EXPORT_FOLDER'])

    @property
    def final_output_file(self):
        raise NotImplementedError('Final name should be overridden')

    @property
    def final_output_file_with_extension(self):
        raise NotImplementedError('Final name should be overridden')

    @property
    def final_output_path(self):
        final_output_path = os.path.join(
            self.export_root_directory_name,
            self.final_output_file_with_extension
        )
        return final_output_path

    def run(self):
        with kernel.app.app_context():

            if self.working_directory is not None:
                os.makedirs(self.working_directory, exist_ok=True)

            self.feedback.emit_state(text=_("Exporting..."))
            try:
                export_start_time = time.time()

                pile = eventlet.GreenPile(size_or_pool=self.pool)

                self.export(pile=pile)
                # time.sleep(5)
                self.pool.waitall()

                export_time_took = time.time() - export_start_time
                self.feedback.emit_state(text=_("Exporting completed, took %(time)lf seconds", time=export_time_took))

                self.finish()

            except BaseException as e:
                self.logger.error(e)
                traceback.print_exc()
                self.feedback.emit_state(text=_("Server side exception during export ( %(excp)s )", excp=e))

    def export(self, pile: eventlet.GreenPile):
        raise NotImplementedError("Method export should overridden")

    def finish(self):
        self.feedback.emit_state(text=_("Packing..."))
        packing_start_time = time.time()

        compressor = ExportCompressor(
            working_directory=self.export_root_directory_name,
            input_root=self.working_directory,
            filename=self.final_output_file
        )
        compressor.compress_threaded()

        packing_time_took = time.time() - packing_start_time
        self.feedback.emit_state(text=_("Packing completed, took %(time)lf seconds", time=packing_time_took))

    def clean_up(self):

        if kernel.app.config['CLEANUP_AFTER_EXPORT']:
            self.feedback.emit_state(text=_("Cleanup started"))

            # Toroljuk a munka konyvtarat
            shutil.rmtree(self.working_directory)  # , onerror=onerror)
            self.logger.warning(
                "Cleanup after generate all export for measurement[%s]: %s" % (
                    self.equipment.slug,
                    self.working_directory
                )
            )
            # Toroljuk az exportalt csomaglt fajlt
            os.remove(os.path.join(self.export_root_directory_name, self.final_output_file_with_extension))

    def download_response(self):
        """
        Download export HTTP response
        Elotte be kell allitani az output_file_path
        :return:
        """
        self.logger.warning('Download compressed export output "%s"' % self.final_output_file_with_extension)
        self.feedback.emit_state(text=_("Sending file"))

        if os.path.exists(os.path.realpath(self.final_output_path)):
            return send_file(
                filename_or_fp=os.path.realpath(self.final_output_path),
                mimetype='application/zip',
                as_attachment=True
            )
        else:
            raise ExportException(message='Hiányzó export file %s' % self.final_output_path)

    def get_exports_list(self):
        """
        List exports on the file system.
        :return: List of available exports.
        """
        exports = []
        export_path = self.export_root_directory_name
        file_pattern = os.path.join(export_path, '*.csv')

        if not os.path.exists(export_path):
            return exports

        files = glob.glob(file_pattern)
        for file_path in files:
            exports.append({
                'path': file_path,
                'name': os.path.basename(file_path),
                'stat': os.stat(file_path),
                'mime': MimeTypes().guess_type(file_path)[0]
            })

        exports.sort(
            key=lambda export: export['stat'].st_ctime,
            reverse=True
        )

        return exports


class ExportCompressor(LoggableMixin):
    """
    Konyvtar kompresszalasert felelos osztaly
    """
    COMPRESSED_OUTPUT_FORMAT_TYPE = 'zip'

    def __init__(self, working_directory, input_root, filename):
        super().__init__()
        self.working_directory = working_directory
        self.input_root = input_root
        self.filename = filename

    @property
    def log_name(self) -> str:
        return 'compressor'

    def compress_threaded(self):
        thread = threading.Thread(
            name=f"Thread[{self.log_name}]",
            target=self.compress
        )
        thread.start()

    def compress(self):
        """
        Becsomagolja az aktualis munka konyvtar tartalmat egy fajlba az export konyvtarban
        :return:
        """
        final_destination = os.path.join(self.working_directory, self.filename)

        # self.logger.warning
        print('Compress %s to %s' % (
            self.input_root,
            final_destination
        ))

        shutil.make_archive(
            root_dir=self.input_root,
            format=self.COMPRESSED_OUTPUT_FORMAT_TYPE,
            base_name=final_destination,
            verbose=True
        )


class ExportFileWriter(LoggableMixin):
    """
    Export adat fajlok irasaert felelos objektim
    """
    CHARACTER_ENCODING = 'utf-8'
    DATA_EXTENSION = 'csv'
    STOP_TOKEN = "EOF"

    def __init__(self, working_directory, output_filename, mode='w'):
        super().__init__()
        self.working_directory = working_directory
        self.output_filename = output_filename
        self.mode = mode
        self.fh = None
        self.queue = multiprocessing.Queue(maxsize=10000)

    @property
    def log_name(self) -> str:
        return 'csv-writer'

    def _open_file(self, path, name, mode='w'):
        """
        Open file for export.
        :param path: Root path of the file
        :param name: File name
        :param mode: Write mode
        :return: File handler
        """
        os.makedirs(path, exist_ok=True)
        return io.open(
            file=os.path.join(path, '%s.%s' % (name, self.DATA_EXTENSION)),
            mode=mode,
            encoding=self.CHARACTER_ENCODING
        )

    def file_hook(self):
        with self._open_file(self.working_directory, self.output_filename, mode=self.mode) as dest_file:
            try:
                self.fh = dest_file
                self.logger.warning('Write to %s ...' % self.output_filename)
                while True:
                    try:
                        line = self.queue.get()
                        if line == self.STOP_TOKEN:
                            dest_file.close()
                            self.logger.warning('End of %s' % self.output_filename)
                            # time.sleep(0.000001)
                            return
                        else:
                            self.logger.info('[%s] Write (queue has %s items) to %s' % (
                                threading.current_thread().name,
                                self.queue.qsize(),
                                self.output_filename
                            ))
                            dest_file.write(line)
                            # dest_file.flush()

                    except BaseException as timeout_exception:
                        traceback.print_exc()
                        self.logger.warning(str(timeout_exception))
                    # finally:
                    #     dest_file.flush()
                    #     time.sleep(0.0001)
            except BaseException as e:
                traceback.print_exc()
                self.logger.error(str(e))
            finally:
                dest_file.close()

    def __enter__(self):
        self.process = multiprocessing.Process(target=self.file_hook)
        self.process.start()
        self.logger.warning('Start writing session of %s' % self.output_filename)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):

        self.queue.put(self.STOP_TOKEN)

        # Attempt for fixing BrokenPipe issue
        self.queue.close()
        self.queue.join_thread()

        self.logger.warning('End writing session of %s' % self.output_filename)
        self.process.join()
        return self

    def header(self, workstation: Workstation, measure_service: MeasureService, measure: Measure,
               measure_run: MeasureRun, antenna: Antenna):
        """
        Create export header data.
        :param measure:
        :param measure_service:
        :param antenna:
        :param workstation: Workstation entity
        :param measure_run: MeasureRun entity
        :return: Export header data map
        """
        header_data = measure_service.generate_export_header(
            measure=measure,
            measure_run=measure_run,
            workstation=workstation,
            antenna=antenna
        )
        for key in header_data.keys():
            try:
                self.logger.info('[%s] export measure header measure=%s' % (
                    threading.current_thread().name,
                    measure.name
                ))
                self.queue.put(
                    "%s: %s\n" % (
                        str(header_data[key]['label']),
                        str(header_data[key]['value'])
                    )
                )

            except BaseException as e:
                self.logger.error(str(e))
                traceback.print_exc()
            finally:
                time.sleep(0.000001)
                pass
        self.queue.put("\n")
        return self

    def body(self, measure: Measure, measure_result_list: list, measure_service: MeasureService):

        """
                Adatsorok irasa fajlba
                :param measure_service:
                :param measure_result_list:
                :param measure:
                :param file_handler: Fajl kezelo
                :param body_data: Exportalt adat torzs
                :return:
                """

        k_factor = measure.k_factor
        for measure_result in measure_result_list:
            try:
                self.logger.info('[%s] export measure-result body timestamp=%s' % (
                    threading.current_thread().name,
                    measure_result.created_at
                ))
                line = measure_service.generate_export_item(
                    measure_result=measure_result,
                    k_factor=k_factor
                )

                self.queue.put("%s\n" % ', '.join(str(e) for e in line))

            except BaseException as e:
                self.logger.error(str(e))
                traceback.print_exc()
            finally:
                time.sleep(0.000001)
                pass
        return self

    def markers(self, measure_result: MeasureResult, service: MeasureService):
        """
        Markerek irasa fajlba
        :param service:
        :param measure_result:
        :param file_handler: Fajl kezelo
        :param marker_data: Exportalt adat markerek
        :return:
        """

        marker_data = measure_result.effective_markers
        index = 1
        for marker in marker_data:
            try:
                self.logger.info('[%s] export measure-result markers timestamp=%s' % (
                    threading.current_thread().name,
                    measure_result.created_at
                ))
                self.queue.put("%s\n" % ', '.join(service.map_markers(index=index, marker=marker)))

            except BaseException as e:
                self.logger.error(str(e))
                traceback.print_exc()
            finally:
                time.sleep(0.000001)
                index += 1
                pass
        # self.queue.put("\n")

        return self


class ExportImageFileWriter(LoggableMixin):
    """
    Export kepek irasaert felelos objektum
    """
    EXPORT_IMAGE_EXTENSION_TYPE = 'jpg'

    def __init__(self, working_directory, output_filename, dpi, width, height):
        super().__init__()
        self.logger.debug('Generate image to %s/%s, dpi=%s, width=%s, height=%s',
            working_directory,
            output_filename,
            dpi,
            width,
            height
        )
        self.working_directory = working_directory
        self.output_filename = output_filename
        self.width = width
        self.height = height
        self.dpi = dpi
        self.plt = None
        self.fig = None
        self.ax = None

    @property
    def log_name(self) -> str:
        return 'image-writer'

    def __enter__(self):
        import matplotlib.pyplot as plt
        #TODO change the scaling here
        self.plt = plt
        fig, ax = plt.subplots()
        self.fig = fig
        self.ax = ax

        os.makedirs(self.working_directory, exist_ok=True)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.plt.savefig(
            fname=os.path.join(self.working_directory, '%s.%s' % (
                self.output_filename,
                self.EXPORT_IMAGE_EXTENSION_TYPE
            )),
            format=self.EXPORT_IMAGE_EXTENSION_TYPE,
            dpi=self.dpi
        )
        self.plt.clf()
        self.plt.cla()
        self.ax = None
        self.fig = None
        self.plt = None
        return self

    def meta(self, equipment: Equipment, measure: Measure, measure_result: MeasureResult,
             measure_service: MeasureService):
        DPI = self.fig.get_dpi()
        self.fig.set_size_inches(
            float(self.width) / float(DPI),
            # float(kernel.fmeter.config['EXPORT_RESOUTION_WIDTH']) / float(DPI),
            float(self.height) / float(DPI)
            # float(kernel.fmeter.config['EXPORT_RESOUTION_HEIGHT']) / float(DPI)
        )

        self.ax.grid()

        timestamp = datetime.utcfromtimestamp(measure_result.data['time']).strftime("-%Y_%m_%d-%H_%M_%S")
        #TODO change
        self.plt.title(measure_service.graph_title(
            measure=measure,
            equipment=equipment,
            timestamp=timestamp,
        ))
        #';'+str(measure_service.presentation

        self.plt.ylabel(measure_service.vertical_title)
        self.plt.xlabel(measure_service.horizontal_title)

        measure_service.apply_horizontal_axis(figurine=self.fig)
        measure_service.apply_vertical_axis(figurine=self.fig)

        return self

    def markers(self, measure_result: MeasureResult, measure_service: MeasureService):
        markers = measure_result.effective_markers
        x_markers = [measure_service.get_representable_value(p['title'], measure_result.created_at) for p in markers]
        y_markers = [measure_service.get_representable_value(p['label'], measure_result.created_at) for p in markers]
        self.ax.plot(x_markers, y_markers, 'ro', ms=5, lw=1, alpha=0.7, mfc='red')

        for index, m in enumerate(markers):
            self.ax.annotate(
                "%d" % (index + 1),
                xy=(x_markers[index], y_markers[index]),
                textcoords='offset points',
                xytext=(-3, 17),
                horizontalalignment='left',
                verticalalignment='top',
                arrowprops=dict(
                    arrowstyle='-',
                    facecolor='black',
                    alpha=0.5
                ),
                size=10,
                bbox=dict(
                    boxstyle="square",
                    facecolor='white',
                    alpha=0.5
                ),
            )

        """
         Description box for the markered values
        """
        self.plt.text(
            0.99, 0.99,
            "\n".join(["{index}. {text}\n {title}\n {label}\n".format(index=index + 1,
                                                                      text=m['text'],
                                                                      title=m['title'],
                                                                      label=m['label']) for index, m in enumerate(markers)]),
            ha='right', va='top',
            transform=self.ax.transAxes,
            bbox=dict(
                boxstyle="square",
                facecolor='white',
                alpha=1
            ),
        )

        return self

    def plot(self, measure_result: MeasureResult, measure_service: MeasureService):
        """
        Generate figure for make image export
        :param export_path:
        :param measure_service:
        :param measure_result:
        :param measure:
        :param equipment:
        :return:
        """

        measure_service.generate_plot(ax=self.ax, measure_result=measure_result)

        return self

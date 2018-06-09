import glob
import os.path
import shutil
import threading
import zipfile
from collections import OrderedDict
from mimetypes import MimeTypes
from datetime import datetime

import matplotlib.pyplot as plt
from flask import send_file, current_app

import app
from app.exceptions import ExportException
from app.measurements.base import MeasureService
from app.models import MeasureResult, Workstation, Equipment
from app.models import MeasureRun, Measure, db_session
from app.utils import fs_friendly_str

kernel = app.kernel()
socket = app.kernel().socketio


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


class BaseMeasurementExport:
    """
    Feladata az exporttal kapcsolatos adatok behuzasa dbbol es lekepzese memoriaba.
    """

    EXPORT_IMAGE_EXTENSION_TYPE = 'png'
    COMPRESSED_OUTPUT_FORMAT_TYPE = 'zip'
    DATA_FILE_TYPE = 'csv'
    FROM_SEPARATOR = '_'
    TO_SEPARATOR = '_'
    INTERVAL_SEPARATOR = '-'
    FILTER_SEPARATOR = '__'
    NAME_SEPARATOR = '-'

    def __init__(self, workstation_id, equipment: Equipment, from_time=None, to_time=None, to_zip=False,
                 generate_images=True, concat_measures=False):
        self.workstation = db_session.query(Workstation).get(workstation_id)
        self.from_time = from_time
        self.to_time = to_time
        self.equipment = equipment

        self.to_zip = to_zip
        self.generate_images = generate_images
        self.concat_measures = concat_measures

        self.measure = None
        self.measure_run = None

        current_app.logger.warning('Setup export ...')
        current_app.logger.info('Workstation: %s' % self.workstation.slug)
        current_app.logger.info('From: %s' % self.from_time)
        current_app.logger.info('To: %s' % self.to_time)
        current_app.logger.info('Generate pictures: %s' % self.generate_images)
        current_app.logger.info('Concat measures: %s' % self.concat_measures)
        current_app.logger.info('Extension: %s' % self.COMPRESSED_OUTPUT_FORMAT_TYPE)

    @property
    def exported_measure_name(self):
        """
        Fajlnevbe kerulo meres neve
        :return: A fajl neve a meres nevevel kezdodik, ha van meres
        """
        if kernel.app.config['DEBUG']:
            return fs_friendly_str('%s[%s]' % (
                self.measure.name,
                self.measure.id
            ) if self.measure is not None else '%s[%s]' % (
                self.equipment.name,
                self.equipment.id
            ))
        else:
            return fs_friendly_str(self.measure.name if self.measure is not None else self.equipment.name)

    @property
    def exported_measure_time(self):
        """
        Fajlnevbe kerulo meresi ido
        :return: Ures ha nincs futo meres, meresi ideje ha van.ó
        """

        if kernel.app.config['DEBUG']:
            return fs_friendly_str('%s[%s]' % (
                self.measure_run.start_at,
                self.measure_run.id
            ) if self.measure is not None else '[-]')
        else:
            return fs_friendly_str(self.measure_run.start_at if self.measure_run is not None else '')

    @property
    def filtered_period(self):
        return fs_friendly_str('%s%s%s%s%s' % (
            self.FROM_SEPARATOR,
            self.from_time,
            self.INTERVAL_SEPARATOR,
            self.TO_SEPARATOR,
            self.to_time
        ))

    @property
    def unique_export_measure_run_name(self):
        return fs_friendly_str('%s%s%s' % (
            self.exported_measure_name,
            self.NAME_SEPARATOR,
            self.exported_measure_time
        ))

    @property
    def unique_export_measure_volume(self):
        return fs_friendly_str('%s%s%s' % (
            self.unique_export_measure_run_name,
            self.FILTER_SEPARATOR,
            self.filtered_period
        ))

    def get_directory_name(self, name, prefix='', suffix='', path='.'):
        return os.path.join(path, '%s%s%s' % (prefix, name, suffix))

    def get_file_name(self, name, extension, prefix='', suffix='', path='.'):
        return os.path.join(path, '%s%s%s.%s' % (prefix, name, suffix, extension))

    @property
    def current_data_file_name(self):
        raise NotImplementedError('Exporter should define the data file name for an iteration.')

    @property
    def current_image_file_name(self):
        raise NotImplementedError('Exporter should define the image file name for an iteration.')

    @property
    def working_root_directory_name(self):
        raise NotImplementedError('Exporter should define the working directory name.')

    @property
    def final_output_file_name(self):
        raise NotImplementedError('Exporter should define the compressed file name name to download output.')

    def download_response(self):
        """
        Download export HTTP response
        Elotte be kell allitani az output_file_path
        :return:
        """
        # import time
        # time.sleep(5)

        if os.path.exists(os.path.realpath(self.output_file_path)):
            file_name = self.output_file_path
            mime_type = MimeTypes().guess_type(file_name)
            return send_file(os.path.realpath(self.output_file_path),
                             mimetype=mime_type[0],
                             as_attachment=True)
        else:
            raise ExportException(message='Hiányzó export file %s' % self.output_file_path)

    def get_exports_list(self):
        """
        List exports on the file system.
        :return: List of available exports.
        """
        exports = []
        export_path = self._get_export_path(measure_run=self.measure_run)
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

    def run_export(self, **kwargs):
        pass

    def export(self, export_path):
        """
        Process data and make exports
        :param from_time: Start time of the export
        :param to_time: End time of the export
        :param to_zip: Generate zipped data
        :return:
        """

        export_data = self.process()

        socket.emit("export_state", dict(
            text_log='[%s] - CSV fájlok generálása' % self.measure_run.measure.name
        ))

        # if False: #self.concat_measures:
        friendly_filename = self.current_data_file_name
        with self._open_file(self.working_root_directory_name, friendly_filename) as file_handler:
            self.file_write_header(
                file_handler=file_handler,
                header_data=export_data['data_header']
            )
            app.kernel().app.logger.info('%s header line written to %s' % (
                len(export_data['data_header']),
                friendly_filename
            ))

            self.file_write_markers(
                file_handler=file_handler,
                marker_data=export_data['data_markers']
            )
            app.kernel().app.logger.info('%s markers written to %s' % (
                len(export_data['data_markers']),
                friendly_filename
            ))

            self.file_write_body(
                file_handler=file_handler,
                body_data=export_data['data_items']
            )
            app.kernel().app.logger.info('%s data-line written to %s' % (
                len(export_data['data_items']),
                friendly_filename
            ))

            app.kernel().app.logger.info('New export "%s" created' % friendly_filename)
            socket.emit("export_state", dict(
                text_log='Mérés "%s-%s" exportálva.' % (
                    self.exported_measure_name,
                    self.exported_measure_time
                )
            ))
        # else:
        #     for item in export_data['data_items']:
        #         timestamp = fs_friendly_str(item[0])
        #         friendly_filename = self._generate_file_name(timestamp="-" + timestamp, extension='csv')
        #         with self._open_file(export_path, friendly_filename) as file_handler:
        #             for key in export_data['data_header'].keys():
        #                 file_handler.write(
        #                     "%s: %s\n" % (
        #                         export_data['data_header'][key]['label'],
        #                         export_data['data_header'][key]['value']
        #                     )
        #                 )
        #
        #             file_handler.write("\n")
        #             for marker in export_data['data_markers']:
        #                 file_handler.write("%s\n" % ', '.join(marker))
        #
        #             file_handler.write("\n")
        #             file_handler.write("%s\n" % ', '.join(item))
        #             app.kernel().app.logger.info('New export "%s" created' % friendly_filename)
        #             socket.emit("export_state", dict(
        #                 text_log='Mérés "%s-%s" exportálva.' % (
        #                     self.exported_measure_name,
        #                     self.exported_measure_time
        #                 )
        #             ))

        socket.emit("export_state", dict(
            finished=True
        ))

        return export_data

    def export_with_pictures(self, export_path):
        if not os.path.exists(export_path):
            os.makedirs(export_path)

        return self.export(export_path=export_path)

    def file_write_body(self, file_handler, body_data: dict) -> None:
        for result in body_data:
            file_handler.write("%s\n" % ', '.join(result))

    def file_write_markers(self, file_handler, marker_data: dict) -> None:
        file_handler.write("\n")
        for marker in marker_data:
            file_handler.write("%s\n" % ', '.join(marker))

    def file_write_header(self, file_handler, header_data: dict) -> None:
        for key in header_data.keys():
            file_handler.write(
                "%s: %s\n" % (
                    header_data[key]['label'],
                    header_data[key]['value']
                )
            )

    def clean_up(self):
        pass

    def process(self):
        measure_service = kernel.service(self.equipment.slug)

        data_header = self._create_header(measure_service=measure_service)
        data_items, data_markers, visualized_images = self._get_results(measure_service=measure_service)
        return OrderedDict({
            'data_header': data_header,
            'data_items': data_items,
            'data_markers': data_markers,
            'visualized_images': visualized_images
        })

    def _get_results(self, measure_service: MeasureService):
        """
        Create data from export items
        :return: Array of results
        """
        results = []
        markers = []
        pictures = []
        # TODO: ez itt mindig üres... Kell-e?
        # Igen kell, mivel ha a képeket fel akarjuk dolgozni akkor
        # legyen meg a helye. Most egy matplotlibes implementácios probléma miatt van így.

        k_factor = self.measure_run.measure.k_factor

        result_query = self.measure_run.measure.results_query

        kernel.app.logger.warning('Export measurement %s ...' % self.measure_run.measure.equipment.slug)
        socket.emit("export_state", dict(
            text_log='[%s] - adatok lekérése a DB-ről.' % self.measure_run.measure.name
        ))

        if self.from_time and self.to_time:
            measure_run_results = result_query.filter(
                MeasureResult.created_at > self.from_time,
                MeasureResult.created_at < self.to_time).order_by('created_at asc')
        else:
            measure_run_results = result_query.order_by('created_at asc')

        for measure_result in measure_run_results:
            results.append(measure_service.generate_export_item(
                measure_result=measure_result,
                k_factor=k_factor
            ))

        measure_result_list = list(measure_run_results)
        if len(measure_result_list) > 0:
            last_measure_run_result = measure_result_list[-1]

            markers = markers + measure_service.generate_export_from_marker(
                measure_result=last_measure_run_result
            )

            if self.generate_images:
                for measure_result in measure_result_list:
                    self.generate_image(
                        export_path=self._get_export_path(measure_run=self.measure_run),
                        measure_result=measure_result,
                        measure=self.measure_run.measure,
                        equipment=self.measure_run.measure.equipment,
                        measure_service=measure_service
                    )

        return results, markers, pictures

    def _create_header(self, measure_service: MeasureService):
        """
        Create export header data.
        :param workstation: Workstation entity
        :param measure_run: MeasureRun entity
        :return: Export header data map
        """
        return measure_service.generate_export_header(
            measure=self.measure,
            measure_run=self.measure_run,
            workstation=self.workstation
        )

    def _get_export_path(self, measure_run: MeasureRun = None):
        """
        Determine export root folder
        :param measure_run: Measure run entity
        :return: Export path
        """
        if measure_run is None:
            return kernel.app.config['EXPORT_FOLDER']
        else:
            return os.path.join(kernel.app.config['EXPORT_FOLDER'], str(measure_run.id))

    # def _generate_file_name(self, timestamp="", extension=None):
    #     """
    #     Generate export file name
    #     :return: Generated export file name based on export date.
    #     """
    #     generated_file_name = None
    #     if self.from_time and self.to_time:
    #         generated_file_name = '%s%s__ETTOL_%s-EDDIG_%s' % (
    #             self.exported_measure_name,
    #             self.exported_measure_time,
    #             self.from_time,
    #             self.to_time
    #         )
    #     else:
    #         generated_file_name = '%s' % self.exported_measure_name
    #
    #     friendly_file_name = fs_friendly_str(generated_file_name)
    #
    #     if extension is not None:
    #         friendly_file_name = '%s.%s' % (friendly_file_name, extension)
    #
    #     return friendly_file_name

    def _open_file(self, path, name, mode='w'):
        """
        Open file for export.
        :param path: Root path of the file
        :param name: File name
        :param mode: Write mode
        :return: File handler
        """
        os.makedirs(path, exist_ok=True)

        return open(os.path.join(path, name), mode, encoding='utf-8')

    def generate_image(self, export_path, measure_service: MeasureService,
                       measure_result: MeasureResult, measure: Measure,
                       equipment: Equipment):
        """
        Generate figure for make image export
        :param export_path:
        :param measure_service:
        :param measure_result:
        :param measure:
        :param equipment:
        :return:
        """

        socket.emit("export_state", dict(
            text_log='[%s] - kép fájlok generálása' % self.measure_run.measure.name
        ))

        points = measure_result.visualization_data['data']

        x_values = [measure_service.get_representable_value(p['x'], measure_result.created_at) for p in points]
        y_values = [measure_service.get_representable_value(p['y'], measure_result.created_at) for p in points]

        markers = measure_result.effective_markers
        x_markers = [measure_service.get_representable_value(p['title'], measure_result.created_at) for p in markers]
        y_markers = [measure_service.get_representable_value(p['label'], measure_result.created_at) for p in markers]

        fig, ax = plt.subplots()

        ax.plot(x_values, y_values)

        DPI = fig.get_dpi()
        kernel.app.logger.info('Current figurine DPI: %s' % DPI)
        fig.set_size_inches(float(kernel.app.config['EXPORT_RESOUTION_WIDTH']) / float(DPI),
                            float(kernel.app.config['EXPORT_RESOUTION_HEIGHT']) / float(DPI))

        ax.plot(x_markers, y_markers, 'ro', ms=5, lw=1, alpha=0.7, mfc='red')
        for index, m in enumerate(markers):
            ax.annotate(
                "%s \n %s \n %s" % (m['text'], m['title'], m['label']),
                xy=(x_markers[index], y_markers[index]),
                textcoords='offset points',
                xytext=(10, 10),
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

        ax.grid()

        timestamp = datetime.utcfromtimestamp(measure_result.data['time']) \
            .strftime("-%Y_%m_%d-%H_%M_%S")

        plt.title(measure_service.graph_title(measure=measure,
                                              equipment=equipment,
                                              timestamp=timestamp))

        plt.ylabel(measure_service.vertical_title)
        plt.xlabel(measure_service.horizontal_title)

        measure_service.apply_horizontal_axis(figurine=fig)
        measure_service.apply_vertical_axis(figurine=fig)

        if self.concat_measures:
            timestamp = ""

        file_name = os.path.join(export_path, '%s.%s' % (
            self.current_image_file_name,
            self.EXPORT_IMAGE_EXTENSION_TYPE))
        dpi = kernel.app.config['EXPORT_IMAGE_DPI']
        kernel.app.logger.info(
            'Generated new image from data-frame[%s] to %s (dpi=%s)' % (measure_result.id, file_name, dpi))
        plt.savefig(
            fname=file_name,
            format=self.EXPORT_IMAGE_EXTENSION_TYPE,
            dpi=dpi
        )

    def create_compressed_output_file_from_directory(self, input_folder, output_file):
        """

        :param input_folder:
        :param output_file:
        :return:
        """
        export_path = self._get_export_path(measure_run=self.measure_run)
        export_root = self._get_export_path()
        final_destination = os.path.join(export_root, self.final_output_file_name)
        final_destination_with_extension = os.path.join(export_root, self.final_output_file_name)

        shutil.make_archive(root_dir=input_folder, format="zip", base_name=final_destination)
        app.kernel().app.logger.warning('Move simple-export to %s' % (final_destination_with_extension))

        self.output_file_path = final_destination_with_extension

    def download_response_compressed_file(self, folder):
        """
        Create zip in separate Thread
        :return: send_file
        """
        zipper_thread = threading.Thread(
            target=self.create_compressed_output_file_from_directory,
            args=[folder]
        )
        zipper_thread.daemon = True
        zipper_thread.run()
        return send_file(
            os.path.realpath(self.output_file_abs_path + ".zip"),
            mimetype='application/zip',
            as_attachment=True
        )

    def run_in_separated_threas(self):
        # FIXME: igen, kell ha végre megy az export gyorsitani kell
        # thread = threading.Thread(target=self.export_with_pictures, kwargs=kwargs)
        # thread.daemon = True
        # thread.run()
        pass


class SingleMeasurementExport(BaseMeasurementExport):
    """
    Create an export process to export data items from a MeasureRun
    """

    def __init__(self, workstation_id, equipment, measure_run=None, from_time=None, to_time=None, to_zip=False):
        super().__init__(
            workstation_id=workstation_id,
            equipment=equipment,
            from_time=from_time,
            to_time=to_time,
            to_zip=to_zip
        )

        self.measure_run = measure_run
        self.measure = self.measure_run.measure
        current_app.logger.warning('Setup simple export for %s:%s ...' % (
            equipment.slug,
            self.measure.name
        ))

    def run_export(self, **kwargs):
        """
        Process export in a separate thread.
        :param kwargs:
        :return:
        """
        # thread = threading.Thread(target=self.export_with_pictures, kwargs=kwargs)
        # thread.daemon = True
        # thread.run()
        self.export_path = self._get_export_path(measure_run=self.measure_run)

        self.export_with_pictures()

        self.create_compressed_output_file_from_directory(
            input_folder=self.export_path,
            output_file=os.path.join(kernel.app.config['EXPORT_FOLDER'], self.final_output_file_name)
        )

        return self.export_path

    def clean_up(self):
        if kernel.app.config['CLEANUP_AFTER_EXPORT']:
            shutil.rmtree(self.export_path)  # , onerror=onerror)
            app.kernel().app.logger.warning(
                "Cleaup after generate all export for measurement[%s]: %s" % (
                    self.equipment.slug,
                    self.export_path
                )
            )
            os.remove(self.output_file_path)


class BatchMeasurementExport(BaseMeasurementExport):
    """
    Create an export process to export data items from multiple MeasureRun connected to a similar Measure
    """

    def __init__(self, measure_runs, workstation_id, equipment, from_time=None, to_time=None, to_zip=False,
                 generate_images=False, concat_measures=True, batch_mode_folder=None):
        super().__init__(
            workstation_id=workstation_id,
            equipment=equipment,
            from_time=from_time,
            to_time=to_time,
            to_zip=to_zip,
            generate_images=generate_images,
            concat_measures=concat_measures
        )

        self.zip_file_path = None
        self.batch_mode_folder = fs_friendly_str(batch_mode_folder)

        self.measure_runs = measure_runs

        current_app.logger.warning('Setup batch export for %s ...' % equipment.slug)

        socket.emit("export_state", dict(
            text_log='Kötegelt exportálás kezdése a %s mérésein.' % equipment.name
        ))



    def _get_export_path(self, measure_run: MeasureRun = None):
        """
        Determine batch_mode folder
        :param measure_run: Measure run entity
        :return: Export path
        """
        # if measure_run is None:
        #     return kernel.app.config['EXPORT_FOLDER']
        # else:
        return os.path.join(
            kernel.app.config['EXPORT_FOLDER'],
            'batch_mode',
            self.batch_mode_folder
        )

    def run_export(self, **kwargs):
        """
        Process export in a separate thread.
        :param kwargs:
        :return:
        """
        # thread = threading.Thread(target=self.export_with_pictures, kwargs=kwargs)
        # thread.daemon = True
        # thread.run()
        # self.export_with_pictures()

        current_app.logger.warning('Begin batch-export ...')
        for current_measure_run in self.measure_runs:
            app.kernel().app.logger.info('Export measure-run[%s] ...' % current_measure_run.id)
            socket.emit("export_state", dict(
                text_log='[%s] - mérés exportálása elindítva' % current_measure_run.measure.name
            ))
            self.measure_run = current_measure_run
            self.measure = db_session.query(Measure).get(current_measure_run.measure_id)
            # self.export_path = self._get_export_path(measure_run=self.measure_run)
            # self.filename = self.current_data_file_name

            self.export_with_pictures(export_path=self.working_root_directory_name)

        current_app.logger.warning('Finalizing batch-export ...')

        self.filename = self.final_output_file_name

        self.create_compressed_output_file_from_directory(
            input_folder=self.working_root_directory_name,
            output_file=self.final_output_file_name
        )

        current_app.logger.warning('Batch export post process done.')

        socket.emit("export_state", dict(
            text_log='Kötegelt export befejezve'
        ))

        return self.output_file_path

    def clean_up(self):
        if kernel.app.config['CLEANUP_AFTER_EXPORT']:
            temp_directories_root = os.path.join(
                kernel.app.config['EXPORT_FOLDER'],
                'batch_mode'
            )

            app.kernel().app.logger.warning(
                "Cleaup batch export files for measurement[%s]: %s" % (
                    self.equipment.slug,
                    self.zip_file_path
                )
            )
            shutil.rmtree(temp_directories_root, ignore_errors=True)  # , onerror=onerror)

class MergedMeasurementExport(BaseMeasurementExport):

    def __init__(self, workstation_id, equipment: Equipment, from_time=None, to_time=None, to_zip=False,
                 generate_images=True, concat_measures=False):
        super().__init__(workstation_id, equipment, from_time, to_time, to_zip, generate_images, concat_measures)

    def run_export(self, **kwargs):
        """
                Process export in a separate thread.
                :param kwargs:
                :return:
                """
        # thread = threading.Thread(target=self.export_with_pictures, kwargs=kwargs)
        # thread.daemon = True
        # thread.run()
        # self.export_with_pictures()

        current_app.logger.warning('Begin batch-export ...')
        for current_measure_run in self.measure_runs:
            app.kernel().app.logger.info('Export measure-run[%s] ...' % current_measure_run.id)
            socket.emit("export_state", dict(
                text_log='[%s] - mérés exportálása elindítva' % current_measure_run.measure.name
            ))
            self.measure_run = current_measure_run
            self.measure = db_session.query(Measure).get(current_measure_run.measure_id)
            # self.export_path = self._get_export_path(measure_run=self.measure_run)
            # self.filename = self.current_data_file_name

            self.export_with_pictures(export_path=self.working_root_directory_name)

        current_app.logger.warning('Finalizing batch-export ...')

        self.filename = self.final_output_file_name

        self.create_compressed_output_file_from_directory(
            input_folder=self.working_root_directory_name,
            output_file=self.final_output_file_name
        )

        current_app.logger.warning('Batch export post process done.')

        socket.emit("export_state", dict(
            text_log='Kötegelt export befejezve'
        ))

        return self.output_file_path

    def export(self, export_path):
        """

        :param export_path:
        :return:
        """

        export_data = self.process()

        socket.emit("export_state", dict(
            text_log='[%s] - CSV fájlok generálása' % self.measure_run.measure.name
        ))

        # if False: #self.concat_measures:
        friendly_filename = self.current_data_file_name
        with self._open_file(self.working_root_directory_name, friendly_filename) as file_handler:
            self.file_write_header(
                file_handler=file_handler,
                header_data=export_data['data_header']
            )
            app.kernel().app.logger.info('%s header line written to %s' % (
                len(export_data['data_header']),
                friendly_filename
            ))

            self.file_write_markers(
                file_handler=file_handler,
                marker_data=export_data['data_markers']
            )
            app.kernel().app.logger.info('%s markers written to %s' % (
                len(export_data['data_markers']),
                friendly_filename
            ))

            self.file_write_body(
                file_handler=file_handler,
                body_data=export_data['data_items']
            )
            app.kernel().app.logger.info('%s data-line written to %s' % (
                len(export_data['data_items']),
                friendly_filename
            ))

            app.kernel().app.logger.info('New export "%s" created' % friendly_filename)
            socket.emit("export_state", dict(
                text_log='Mérés "%s-%s" exportálva.' % (
                    self.exported_measure_name,
                    self.exported_measure_time
                )
            ))
        # else:
        #     for item in export_data['data_items']:
        #         timestamp = fs_friendly_str(item[0])
        #         friendly_filename = self._generate_file_name(timestamp="-" + timestamp, extension='csv')
        #         with self._open_file(export_path, friendly_filename) as file_handler:
        #             for key in export_data['data_header'].keys():
        #                 file_handler.write(
        #                     "%s: %s\n" % (
        #                         export_data['data_header'][key]['label'],
        #                         export_data['data_header'][key]['value']
        #                     )
        #                 )
        #
        #             file_handler.write("\n")
        #             for marker in export_data['data_markers']:
        #                 file_handler.write("%s\n" % ', '.join(marker))
        #
        #             file_handler.write("\n")
        #             file_handler.write("%s\n" % ', '.join(item))
        #             app.kernel().app.logger.info('New export "%s" created' % friendly_filename)
        #             socket.emit("export_state", dict(
        #                 text_log='Mérés "%s-%s" exportálva.' % (
        #                     self.exported_measure_name,
        #                     self.exported_measure_time
        #                 )
        #             ))

        socket.emit("export_state", dict(
            finished=True
        ))

        return export_data


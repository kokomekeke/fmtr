import glob
import io
import os.path
import shutil
import threading
import traceback
from collections import OrderedDict
from datetime import datetime
import time
from mimetypes import MimeTypes
from operator import itemgetter

import eventlet
from eventlet.green.Queue import Queue, Empty
from flask import send_file
from sqlalchemy import asc, desc

import app
from app.common import LoggableMixin
from app.exceptions import ExportException
from app.measurements.base import MeasureService
from app.models import MeasureResult, Workstation, Equipment, Antenna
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


class BaseMeasurementExport(object):
    """
    Feladata az exporttal kapcsolatos adatok behuzasa dbbol es lekepzese memoriaba.
    """

    def __init__(self):
        self.workstation = None
        self.equipment = None
        self.measure = None
        self.measure_run = None

    @property
    def exported_measure_name(self):
        """
        Fajlnevbe kerulo meres neve: <MERES_NEVE>
        :return: A fajl neve a meres nevevel kezdodik, ha van meres
        """
        return self.generate_measure_name(equipment=self.equipment, measure=self.measure)

    @property
    def exported_measure_time(self):
        """
        Fajlnevbe kerulo meresi ido: <MERES_FUTASI_IDEJE>
        :return: Ures ha nincs futo meres, meresi ideje ha van.ó
        """

        return self.generate_measure_time(measure=self.measure, run=self.measure_run)

    @property
    def filtered_period(self):
        """
        _ETTOL_<KEZDO_DATUM>-_EDDIG<VEG_DATUM>
        :return:
        """
        return self.generate_filtered_period(from_time=self.from_time, to_time=self.to_time)

    @property
    def unique_export_measure_run_name(self):
        """
        <MERES_NEVE>-<MERES_FUTASI_IDEJE>
        :return:
        """
        return self.generate_single_measure_run_name(
            equipment=self.equipment,
            measure=self.measure,
            run=self.measure_run
        )

    @property
    def unique_export_measure_volume(self):
        """
        <MERES_NEVE>-<MERES_FUTASI_IDEJE>_ETTOL_<KEZDO_DATUM>-_EDDIG<VEG_DATUM>
        :return:
        """
        return self.generate_measure_run_volume_name(
            equipment=self.equipment,
            measure=self.measure,
            run=self.measure_run,
            from_time=self.from_time,
            to_time=self.to_time
        )

    @property
    def current_data_file_absolute_path(self):
        """
        Absolute utvonal az aktualisan feldolgozott adat fajlhoz
        :return:
        """
        raise NotImplementedError('Exporter should define the data file name for an iteration.')

    @property
    def current_image_file_path(self):
        """
        Absolut utvonal az aktualisan generalt kephez
        :return:
        """
        raise NotImplementedError('Exporter should define the image file name for an iteration.')

    def export(self, export_path, measure: Measure, measure_run: MeasureRun):
        """
        Process data and make exports
        :param from_time: Start time of the export
        :param to_time: End time of the export
        :param to_zip: Generate zipped data
        :return:
        """

        os.makedirs(self.working_root_directory_absolute_path, exist_ok=True)

        export_data = self.process(measure=measure, measure_run=measure_run)

        self.emit_state(text='[%s:%s] - CSV fájlok generálása' % (
            measure.name,
            measure_run.start_at
        ))

        friendly_filename = self.current_data_file_absolute_path
        self.write_export_file(
            export_data=export_data,
            path=self.working_root_directory_absolute_path,
            filename=friendly_filename
        )

        friendly_image_file_name = self.current_image_file_path
        self.write_export_figures_to_file(
            visualized_images=export_data['visualized_images'],
            path=self.working_root_directory_absolute_path,
            filename=friendly_image_file_name
        )

        self.emit_state(finished=True)

        return export_data

    def process_for_export_measure_run(self, measure: Measure, measure_run: MeasureRun):
        with kernel.app.app_context():
            self.export_with_pictures(
                export_path=self.working_root_directory_absolute_path,
                measure_run=measure_run,
                measure=measure
            )

    def export_with_pictures(self, export_path, measure: Measure, measure_run: MeasureRun):
        if not os.path.exists(export_path):
            os.makedirs(export_path)

        return self.export(export_path=export_path, measure=measure, measure_run=measure_run)


class MeasureRunProcessor(LoggableMixin):
    EXPORT_IMAGE_EXTENSION_TYPE = 'png'
    COMPRESSED_OUTPUT_FORMAT_TYPE = 'zip'
    DATA_FILE_TYPE = 'csv'
    FROM_SEPARATOR = '_'
    TO_SEPARATOR = '_'
    INTERVAL_SEPARATOR = '-'
    FILTER_SEPARATOR = '__'
    NAME_SEPARATOR = '-'

    TIMESTAMP_FORMAT_IN_NAMES = "%Y_%m_%d-%H_%M_%S"

    def __init__(
            self,
            workstation: Workstation,
            equipment: Equipment,
            from_time: datetime = None,
            to_time: datetime = None,
            generate_images=True,
            generate_only_last=True,
    ):
        self.equipment = equipment

        super().__init__()

        self.measure_service = None

        self.from_time = from_time
        self.to_time = to_time
        self.generate_images = generate_images
        self.generate_only_last = generate_only_last

        self.workstation = workstation

        self.results = []

        self.export_from_database_pool_size = kernel.app.config['EXPORT_DATABASE_POOL_SIZE']
        self.results_pile = self.create_pile_and_pool(self.export_from_database_pool_size)
        self.export_processor_pool_size = kernel.app.config['EXPORT_PROCESSOR_POOL_SIZE']
        self.processor_pile = self.create_pile_and_pool(self.export_processor_pool_size)
        self.export_to_filestream_pool_size = kernel.app.config['EXPORT_FILESTREAM_POOL_SIZE']
        self.filewriter_pile = self.create_pile_and_pool(self.export_to_filestream_pool_size)

        self.logger.warning('Setup export ...')
        self.logger.info('Filestream pool size: %s' % self.export_to_filestream_pool_size)
        self.logger.info('Processor pool size: %s' % self.export_processor_pool_size)
        self.logger.info('Database pool size: %s' % self.export_from_database_pool_size)
        self.logger.info('Workstation: %s' % self.workstation.slug)
        self.logger.info('Equipment: %s' % self.equipment.name)
        self.logger.info('From: %s' % self.from_time)
        self.logger.info('To: %s' % self.to_time)
        self.logger.info('Generate pictures: %s' % self.generate_images)

    @property
    def distinguised_name(self):
        """
        Textual id of the queue.
        :return:
        """
        return str(self.equipment.slug)

    def generate_measure_name(self, equipment: Equipment, measure: Measure):
        """
        Fajlnevbe kerulo meres neve: <MERES_NEVE>
        :return: A fajl neve a meres nevevel kezdodik, ha van meres
        """
        if kernel.app.config['DEBUG']:
            return fs_friendly_str('%s[%s]' % (
                measure.name,
                measure.id
            ) if measure is not None else '%s[%s]' % (
                equipment.name,
                equipment.id
            ))
        else:
            return fs_friendly_str(measure.name if measure is not None else equipment.name)

    def generate_measure_time(self, measure: Measure, run: MeasureRun):
        """
        Fajlnevbe kerulo meresi ido: <MERES_FUTASI_IDEJE>
        :return: Ures ha nincs futo meres, meresi ideje ha van.ó
        """

        if kernel.app.config['DEBUG']:
            return fs_friendly_str('%s[%s]' % (
                run.start_at.strftime(self.TIMESTAMP_FORMAT_IN_NAMES),
                run.id
            ) if measure is not None else '[-]')
        else:
            return fs_friendly_str(str(run.start_at.strftime(
                self.TIMESTAMP_FORMAT_IN_NAMES) if run is not None else ''))

    def generate_filtered_period(self, from_time, to_time):
        """
        _ETTOL_<KEZDO_DATUM>-_EDDIG<VEG_DATUM>
        :return:
        """
        return fs_friendly_str('%s%s%s%s%s' % (
            self.FROM_SEPARATOR,
            from_time.strftime(self.TIMESTAMP_FORMAT_IN_NAMES) if from_time is not None else None,
            self.INTERVAL_SEPARATOR,
            self.TO_SEPARATOR,
            to_time.strftime(self.TIMESTAMP_FORMAT_IN_NAMES) if to_time is not None else None
        ))

    def generate_single_measure_run_name(self, equipment: Equipment, measure: Measure, run: MeasureRun):
        """
        <MERES_NEVE>-<MERES_FUTASI_IDEJE>
        :return:
        """
        return fs_friendly_str('%s%s%s' % (
            self.generate_measure_name(equipment=equipment, measure=measure),
            self.NAME_SEPARATOR,
            self.generate_measure_time(measure=measure, run=run)
        ))

    def generate_measure_run_volume_name(self, equipment: Equipment, measure: Measure, run: MeasureRun,
                                         from_time: datetime, to_time: datetime):
        """
        <MERES_NEVE>-<MERES_FUTASI_IDEJE>_ETTOL_<KEZDO_DATUM>-_EDDIG<VEG_DATUM>
        :return:
        """
        return fs_friendly_str('%s%s%s' % (
            self.generate_single_measure_run_name(equipment=equipment, measure=measure, run=run),
            self.FILTER_SEPARATOR,
            self.generate_filtered_period(from_time=from_time, to_time=to_time)
        ))

    def generate_measure_volume_name(self, equipment: Equipment, measure: Measure,
                                     from_time: datetime, to_time: datetime):
        """
        <MERES_NEVE>-<MERES_FUTASI_IDEJE>_ETTOL_<KEZDO_DATUM>-_EDDIG<VEG_DATUM>
        :return:
        """
        return fs_friendly_str('%s%s%s' % (
            self.generate_measure_name(equipment=equipment, measure=measure),
            self.FILTER_SEPARATOR,
            self.generate_filtered_period(from_time=from_time, to_time=to_time)
        ))

    def get_directory_name(self, name, prefix='', suffix='', path='.'):
        return os.path.join(path, '%s%s%s' % (prefix, name, suffix))

    def get_file_name(self, name, extension=None, prefix='', suffix='', path='.'):
        if extension is not None:
            # return os.path.join(path, '%s%s%s.%s' % (prefix, name, suffix, extension))
            return '%s%s%s.%s' % (prefix, name, suffix, extension)
        else:
            # return os.path.join(path, '%s%s%s' % (prefix, name, suffix))
            return '%s%s%s' % (prefix, name, suffix)

    def emit_state(self, text=None, finished=False):
        if text is None:
            socket.emit("export_state", dict(
                finished=finished
            ))
        else:
            socket.emit("export_state", dict(
                text_log=text,
                finished=finished
            ))

    def emit_number_of_runs(self, size_of_volume):
        socket.emit("export_state", dict(
            num_of_runs=size_of_volume
        ))

    @property
    def service(self):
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
    def working_root_directory_absolute_path(self):
        """
        Aktualis munka konyvtar abszolut utvonala
        :return:
        """
        raise NotImplementedError('Exporter should define the working directory name.')

    @property
    def final_output_file_absolute_path(self):
        """
        Kimeneti fajl neve kiterjesztes nelkul
        :return:
        """
        raise NotImplementedError('Exporter should define the compressed file name name to download output.')

    @property
    def final_output_file_with_extension(self):
        """
        Kimeneti fajl neve kiterjesztessel
        :return:
        """
        raise NotImplementedError('Exporter must define compressed file name name to download output with extension.')

    def download_response(self):
        """
        Download export HTTP response
        Elotte be kell allitani az output_file_path
        :return:
        """
        self.logger.warning('Download compressed export output "%s"' % self.final_output_file_with_extension)
        final_output_path = os.path.join(
            self.export_root_directory_name,
            self.final_output_file_with_extension
        )
        if os.path.exists(os.path.realpath(final_output_path)):
            return send_file(
                filename_or_fp=os.path.realpath(final_output_path),
                mimetype='application/zip',
                as_attachment=True
            )
        else:
            raise ExportException(message='Hiányzó export file %s' % final_output_path)

    def get_exports_list(self):
        """
        List exports on the file system.
        :return: List of available exports.
        """
        exports = []
        export_path = self.working_root_directory_absolute_path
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

    def _create_header(self, measure_service: MeasureService, measure: Measure, measure_run: MeasureRun,
                       antenna: Antenna):
        """
        Create export header data.
        :param workstation: Workstation entity
        :param measure_run: MeasureRun entity
        :return: Export header data map
        """

        return measure_service.generate_export_header(
            measure=measure,
            measure_run=measure_run,
            workstation=self.workstation,
            antenna=antenna
        )

    def _create_body_line(self, service: MeasureService, result: MeasureResult, k_factor=1.0):
        return service.generate_export_item(
            measure_result=result,
            k_factor=k_factor
        )

    def _create_figurine(self, measure_service: MeasureService, measure_result: MeasureResult, measure: Measure,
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
        import matplotlib.pyplot as plt

        self.emit_state(text='[%s:%s] - kép fájl generálása' % (measure.name, measure_result.created_at))

        points = measure_result.visualization_data['data']

        x_values = [measure_service.get_representable_value(p['x'], measure_result.created_at) for p in points]
        y_values = [measure_service.get_representable_value(p['y'], measure_result.created_at) for p in points]

        markers = measure_result.effective_markers
        x_markers = [measure_service.get_representable_value(p['title'], measure_result.created_at) for p in markers]
        y_markers = [measure_service.get_representable_value(p['label'], measure_result.created_at) for p in markers]

        fig, ax = plt.subplots()

        ax.plot(x_values, y_values)

        DPI = fig.get_dpi()
        self.logger.info('Current figurine DPI: %s' % DPI)
        fig.set_size_inches(
            float(kernel.app.config['EXPORT_RESOUTION_WIDTH']) / float(DPI),
            float(kernel.app.config['EXPORT_RESOUTION_HEIGHT']) / float(DPI)
        )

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

        timestamp = datetime.utcfromtimestamp(measure_result.data['time']).strftime("-%Y_%m_%d-%H_%M_%S")

        plt.title(measure_service.graph_title(
            measure=measure,
            equipment=equipment,
            timestamp=timestamp
        ))

        plt.ylabel(measure_service.vertical_title)
        plt.xlabel(measure_service.horizontal_title)

        measure_service.apply_horizontal_axis(figurine=fig)
        measure_service.apply_vertical_axis(figurine=fig)

        return plt

    def write_export_figures_to_file(self, visualized_images, path, filename):
        if self.generate_images:
            dpi = kernel.app.config['EXPORT_IMAGE_DPI']

            for data in visualized_images:
                plt = data['plot']
                suffix = data['timestamp']

                self.logger.info('Write export figures to %s (dpi=%s)' % (
                    filename,
                    dpi
                ))

                plt.savefig(
                    fname=os.path.join(path, '%s' % (
                        filename)),
                    format=self.EXPORT_IMAGE_EXTENSION_TYPE,
                    dpi=dpi
                )

    def write_export_file(self, export_data, path, filename, with_header=True, mode='w'):
        """
        Export fájl írása
        :param export_data: Export adatok
        :param path: Export fajl utvonal
        :param filename: Fajl neve
        :param with_header:
        :return:
        """

        # if False: #self.concat_measures:
        with self._open_file(
                path=path,
                name=filename,
                mode=mode
                # mode='w' if with_header else 'a'
        ) as file_handler:
            if with_header:
                self.file_write_header(
                    file_handler=file_handler,
                    header_data=export_data['data_header']
                )
                self.logger.info('%s header line written to %s' % (
                    len(export_data['data_header']),
                    filename
                ))

                self.file_write_markers(
                    file_handler=file_handler,
                    marker_data=export_data['data_markers']
                )
                self.logger.info('%s markers written to %s' % (
                    len(export_data['data_markers']),
                    filename
                ))

            self.file_write_body(
                file_handler=file_handler,
                body_data=export_data['data_items']
            )
            self.logger.info('%s data-line written to %s' % (
                len(export_data['data_items']),
                filename
            ))

            self.emit_state(text='[%s:%s] - mentése CSV-be.' % (
                export_data['measure_name'],
                export_data['run_time']
            ))

    def file_write_body(self, file_handler, body_data: dict) -> None:
        """
        Adatsorok irasa fajlba
        :param file_handler: Fajl kezelo
        :param body_data: Exportalt adat torzs
        :return:
        """
        for result in body_data:
            file_handler.write("%s\n" % ', '.join(result))

    def file_write_markers(self, file_handler, marker_data: dict) -> None:
        """
        Markerek irasa fajlba
        :param file_handler: Fajl kezelo
        :param marker_data: Exportalt adat markerek
        :return:
        """

        for marker in marker_data:
            file_handler.write("%s\n" % ', '.join(marker))
        file_handler.write("\n")

    def file_write_header(self, file_handler, header_data: dict) -> None:
        """
        Fejlec fajlba irasa
        :param file_handler: Fajl kezelo
        :param header_data: Exportalt adat fejlec
        :return:
        """
        try:
            for key in header_data.keys():
                file_handler.write(
                    "%s: %s\n" % (
                        header_data[key]['label'],
                        header_data[key]['value']
                    )
                )
            file_handler.write("\n")
        except BaseException as fs_exception:
            traceback.print_exc()
            self.logger.error('Exception %s: %s' % (type(fs_exception), str(fs_exception)))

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

    def create_compressed_output_file_from_directory(self, input_root_path, output_path, filename):
        """
        Besomagolja az aktualis munka konyvtar tartalmat egy fajlba az export konyvtarban
        :return:
        """

        final_destination = os.path.join(output_path, filename)

        shutil.make_archive(
            root_dir=input_root_path,
            format=self.COMPRESSED_OUTPUT_FORMAT_TYPE,
            base_name=final_destination
        )

    def setup_working_directory(self, working_directory):
        os.makedirs(working_directory, exist_ok=True)

    def process_figurines(self, plots, measure_service: MeasureService, measure_entity: Measure,
                          measure_result_list: list):

        if self.generate_only_last:  # Csak az utolso kepet generaljuk
            last_measure_run_result = measure_result_list[-1]

            self.logger.warning('Generate figure for measure measure=%s, result=%s' % (
                measure_entity.name,
                last_measure_run_result.created_at
            ))

            markers = measure_service.generate_export_from_marker(
                measure_result=last_measure_run_result
            )

            plt = self._create_figurine(
                measure_result=last_measure_run_result,
                measure=measure_entity,
                equipment=self.equipment,
                measure_service=measure_service
            )
            plots.append(dict(
                markers=markers,
                plot=plt,
                timestamp=last_measure_run_result.created_at
            ))

        else:  # Minden meresi eredmenyhez generalunk kepet
            self.logger.warning('Generate figures for measure measure=%s ...' % (
                measure_entity.name,
            ))

            for measure_result in measure_result_list:
                self.logger.warning('- figure measure=%s, result=%s' % (
                    measure_entity.name,
                    measure_result.created_at
                ))

                markers = measure_service.generate_export_from_marker(
                    measure_result=measure_result
                )

                plt = self._create_figurine(
                    measure_result=measure_result,
                    measure=measure_entity,
                    equipment=self.equipment,
                    measure_service=measure_service
                )

                plots.append(dict(
                    markers=markers,
                    plot=plt,
                    timestamp=measure_result.created_at
                ))

    def process_results(self, markers, body, measure_service: MeasureService, measure_entity: Measure,
                        measure_result_list: list):
        k_factor = measure_entity.k_factor
        for measure_result in measure_result_list:
            markers += measure_service.generate_export_from_marker(
                measure_result=measure_result
            )
            body.append(self._create_body_line(
                service=measure_service,
                result=measure_result,
                k_factor=k_factor
            ))

    def process_ordered(self, measure_service: MeasureService, measure: Measure, measure_run: MeasureRun,
                        antenna: Antenna,
                        results: list):
        data_header, data_items, data_markers, visualized_images = self.process_export(
            service=measure_service,
            measure=measure,
            run=measure_run,
            antenna=antenna,
            measure_result_list=results
        )

        return OrderedDict({
            'data_header': data_header,
            'data_items': sorted(data_items, key=itemgetter(0)),
            'data_markers': data_markers,
            'visualized_images': visualized_images,
            'measure_name': measure.name,
            'run_time': measure_run.start_at if measure_run is not None else None
        })

    def process_export(self, service: MeasureService, measure: Measure, run: MeasureRun,
                       antenna: Antenna,
                       measure_result_list):
        """
        Create data from export items
        :return: Array of results
        """
        header = []
        body = []
        markers = []
        pictures = []
        try:
            header = self._create_header(
                measure_service=service,
                measure=measure,
                measure_run=run,
                antenna=antenna
            )
        except BaseException as header_exception:
            traceback.print_exc()
            self.logger.error('Exception %s: %s' % (type(header_exception), str(header_exception)))
            self.emit_state(text='[%s:%s] Kivétel történt a fejléc elkészítésekor' % (measure.name, run.start_at))

        if len(measure_result_list) > 0:
            try:
                self.process_results(
                    markers=markers,
                    body=body,
                    measure_service=service,
                    measure_entity=measure,
                    measure_result_list=measure_result_list
                )
            except BaseException as header_exception:
                traceback.print_exc()
                self.logger.error('Exception %s: %s' % (type(header_exception), str(header_exception)))
                self.emit_state(
                    text='[%s:%s] Kivétel történt az adat törzs elkészítésekor' % (measure.name, run.start_at))

            try:
                if self.generate_images:  # Ha kepet generalunk
                    self.process_figurines(
                        plots=pictures,
                        measure_service=service,
                        measure_entity=measure,
                        measure_result_list=measure_result_list
                    )
                else:
                    self.logger.warning('No figures generated for measure measure=%s, run=%s' % (
                        measure.name,
                        run.start_at if run is not None else 'all'
                    ))
            except BaseException as header_exception:
                traceback.print_exc()
                self.logger.error('Exception %s: %s' % (type(header_exception), str(header_exception)))
                self.emit_state(text='[%s:%s] Kivétel történt kép generálásakor' % (measure.name, run.start_at))

        return header, body, markers, pictures

    @property
    def unique_export_measure_run_name(self):
        """
        <MERES_NEVE>-<MERES_FUTASI_IDEJE>
        :return:
        """
        return self.generate_single_measure_run_name(
            equipment=self.equipment,
            measure=self.measure,
            run=self.measure_run
        )

    @property
    def unique_export_measure_volume(self):
        """
        <MERES_NEVE>-<MERES_FUTASI_IDEJE>_ETTOL_<KEZDO_DATUM>-_EDDIG<VEG_DATUM>
        :return:
        """
        return self.generate_measure_run_volume_name(
            equipment=self.equipment,
            measure=self.measure,
            run=self.measure_run,
            from_time=self.from_time,
            to_time=self.to_time
        )

    def run(self):
        pass

    def clean_up(self):
        if kernel.app.config['CLEANUP_AFTER_EXPORT']:
            # Toroljuk a munka konyvtarat
            shutil.rmtree(self.working_root_directory_absolute_path)  # , onerror=onerror)
            self.logger.warning(
                "Cleanup after generate all export for measurement[%s]: %s" % (
                    self.equipment.slug,
                    self.working_root_directory_absolute_path
                )
            )
            # Toroljuk az exportalt csomaglt fajlt
            os.remove(os.path.join(self.export_root_directory_name, self.final_output_file_with_extension))

    def fetch_results(self, pile, results: list):
        raise NotImplementedError('Exporter get_results function should be overridden')

    def process_data(self, pile, results: list):
        raise NotImplementedError('Exporter get_results function should be overridden')

    def write_output(self, pile):
        raise NotImplementedError('Exporter get_results function should be overridden')

    def create_pile_and_pool(self, size):
        pool = eventlet.GreenPool(size=size)
        pile = eventlet.GreenPile(size_or_pool=pool)
        return pile

    def wait_for_done(self, pile):
        # pool.waitall()
        # if pool.waiting() > 0:
        #     self.logger.warning('Pool is working, wait for exit.')
        #     self.wait_for_done(pool=pool)
        # else:
        #     self.logger.warning('Pool is done.')
        try:
            pile.pool.waitall()
            # while pool.next():
            #     self.logger.warning('Pool is working, wait for exit.')
        except StopIteration as sie:
            self.logger.warning('Pool is done.')

    def make_output(self):
        self.emit_state(text='Export fájlok csomagolása ...')
        self.logger.warning('Compress output files ...')
        compress_begin_ts = datetime.now()
        self.create_compressed_output_file_from_directory(
            input_root_path=self.working_root_directory_absolute_path,
            output_path=self.export_root_directory_name,
            filename=self.final_output_file_absolute_path
        )
        compress_end_ts = datetime.now()
        compress_delta = (compress_end_ts - compress_begin_ts).total_seconds()
        self.logger.warning('Comporessing output took %s s' % compress_delta)
        self.emit_state(text='A csomagolás %s s-ig tartott.' % compress_delta)

    def read_data_parallel(self, results):
        self.logger.warning('Read data from database ...')
        fetch_begin_ts = datetime.now()
        self.results_pile = self.fetch_results(pile=self.results_pile,
                                               results=results)  # Adatok lekerese az adatbazisbol
        self.wait_for_done(pile=self.results_pile)
        fetch_end_ts = datetime.now()
        fetch_delta = (fetch_end_ts - fetch_begin_ts).total_seconds()
        self.logger.warning('Fetching data took %s s' % fetch_delta)
        self.emit_state(text='A beolvasás %s s-ig tartott.' % fetch_delta)

    def process_data_parallel(self, results):
        self.logger.warning('Process data ...')
        process_begin_ts = datetime.now()
        self.processor_pile = self.process_data(pile=self.processor_pile, results=results)  # Adatok feldolgozasa
        self.wait_for_done(pile=self.processor_pile)
        process_end_ts = datetime.now()
        process_delta = (process_end_ts - process_begin_ts).total_seconds()
        self.logger.warning('Processing data took %s s' % process_delta)
        self.emit_state(text='A feldolgozás %s s-ig tartott.' % process_delta)

    def write_data_parallel(self, results):
        self.logger.warning('Write to files ...')
        filewrite_begin_ts = datetime.now()
        self.filewriter_pile = self.write_output(pile=self.filewriter_pile, results=results)  # Adatok fajlba irasa
        self.wait_for_done(pile=self.filewriter_pile)
        filewrite_end_ts = datetime.now()
        filewrite_delta = (filewrite_end_ts - filewrite_begin_ts).total_seconds()
        self.logger.warning('Writing output took %s s' % filewrite_delta)
        self.emit_state(text='A kimenet kiírása %s s-ig tartott.' % filewrite_delta)

    def get_antenna(self, measure: Measure):
        if 'antenna' in measure.configuration.keys():
            antenna_id = measure.configuration['antenna']
            antenna = db_session.query(Antenna).get(antenna_id)
        else:
            antenna = None
        return antenna


class SingleMeasurementExport(MeasureRunProcessor):
    """
    Create an export process to export data items from a MeasureRun
    """

    def __init__(self, workstation, equipment, measure_run=None, from_time=None, to_time=None):
        super().__init__(
            workstation=workstation,
            equipment=equipment,
            from_time=from_time,
            to_time=to_time
        )

        self.measure_run = measure_run
        self.measure = self.measure_run.measure
        self.logger.warning('Setup simple export for %s:%s ...' % (
            equipment.slug,
            self.measure.name
        ))

    @property
    def current_data_file_absolute_path(self):
        return self.get_file_name(
            name=self.unique_export_measure_run_name,
            extension=self.DATA_FILE_TYPE,
        )

    @property
    def current_image_file_path(self):
        return self.get_file_name(
            name=self.unique_export_measure_run_name,
            extension=self.EXPORT_IMAGE_EXTENSION_TYPE,
        )

    @property
    def working_root_directory_absolute_path(self):
        return os.path.join(
            kernel.app.config['EXPORT_FOLDER'],
            str(self.equipment.slug),
            str(self.measure.id),
            str(self.measure_run.id)
        )

    @property
    def final_output_file_absolute_path(self):
        return self.get_file_name(
            name=self.unique_export_measure_run_name,
            path=self.export_root_directory_name
        )

    @property
    def final_output_file_with_extension(self):
        return self.get_file_name(
            name=self.unique_export_measure_run_name,
            extension=self.COMPRESSED_OUTPUT_FORMAT_TYPE,
            path=self.export_root_directory_name
        )

    def fetch_results(self, results: list) -> eventlet.GreenPool:
        pool = eventlet.GreenPool(size=1)
        pool.spawn(self.fetch_results_for_run, measure=self.measure, run=self.measure_run, results=results)
        return pool

    def fetch_results_for_run(self, measure: Measure, run: MeasureRun, results: list):
        with kernel.app.app_context():
            results += list(run.results_query)

    def process_data(self, results: list) -> eventlet.GreenPool:
        pool = eventlet.GreenPool(size=1)

        antenna = self.get_antenna(measure=self.measure)

        pool.spawn(
            self.process_data_for_run,
            service=self.service,
            antenna=antenna,
            measure=self.measure,
            run=self.measure_run,
            results=results
        )
        return pool

    def process_data_for_run(self, service: MeasureService, measure: Measure, run: MeasureRun, antenna: Antenna,
                             results: list):
        with kernel.app.app_context():
            export_data = self.process_ordered(
                antenna=antenna,
                measure_service=service,
                measure=measure,
                measure_run=run,
                results=results
            )

            if self.generate_images:
                self.write_export_figures_to_file(
                    visualized_images=export_data['visualized_images'],
                    path=self.working_root_directory_absolute_path,
                    filename=self.current_image_file_path
                )

            self.write_export_file(
                export_data=export_data,
                path=self.working_root_directory_absolute_path,
                filename=self.current_data_file_absolute_path,
                with_header=True
            )

    def run(self):
        self.setup_working_directory(working_directory=self.working_root_directory_absolute_path)
        self.logger.warning('Working directory %s' % (self.working_root_directory_absolute_path))

        results = []

        self.logger.warning('Read data from database ...')
        results_pool = self.fetch_results(results=results)  # Adatok lekerese az adatbazisbol
        results_pool.waitall()  # Kivarjuk az adatokat behuzo szalakat

        self.logger.warning('Process data and write to files ...')
        processor_pool = self.process_data(results=results)  # Adatok feldolgozasa
        processor_pool.waitall()

        self.logger.warning('Compress output files ...')

        self.create_compressed_output_file_from_directory(
            input_root_path=self.working_root_directory_absolute_path,
            output_path=self.export_root_directory_name,
            filename=self.final_output_file_absolute_path
        )
        self.logger.warning('Move simple-export to %s' % (self.final_output_file_with_extension))


class BatchMeasurementExport(MeasureRunProcessor):
    """
    Create an export process to export data items from multiple MeasureRun connected to a similar Measure
    """

    def __init__(
            self, measure_runs,
            workstation,
            equipment: Equipment,
            from_time=None,
            to_time=None,
            generate_images=False
    ):
        super().__init__(
            workstation=workstation,
            equipment=equipment,
            from_time=from_time,
            to_time=to_time,
            generate_images=generate_images
        )

        self.processed_results = dict()

        self.measure_runs = measure_runs
        self.measure = None
        self.measure_run = None

        size_of_volume = measure_runs.count()
        self.logger.info('Export data from %s-%s, %s measure-run chosen' % (
            from_time,
            to_time,
            size_of_volume
        ))
        self.emit_number_of_runs(size_of_volume * (3 if self.generate_images else 2))

        self.logger.warning('Setup batch export for %s ...' % equipment.slug)

        self.emit_state(text='Kötegelt exportálás kezdése a %s mérésein.' % equipment.name)

    def current_data_file_absolute_path(self, measure: Measure, run, from_time, to_time):
        return self.get_file_name(
            name=self.generate_measure_run_volume_name(
                equipment=self.equipment,
                measure=measure,
                run=run,
                from_time=from_time,
                to_time=to_time,
            ),
            extension=self.DATA_FILE_TYPE
        )

    def current_image_file_path(self, measure: Measure, run, from_time, to_time):
        return self.get_file_name(
            name=self.generate_measure_run_volume_name(
                equipment=self.equipment,
                measure=measure,
                run=run,
                from_time=from_time,
                to_time=to_time,
            ),
            extension=self.EXPORT_IMAGE_EXTENSION_TYPE
        )

    @property
    def working_root_directory_absolute_path(self):
        return os.path.join(kernel.app.config['EXPORT_FOLDER'], 'batched', '%s_%s_%s' % (
            self.equipment.slug,
            self.from_time,
            self.to_time
        ))

    @property
    def final_output_file_absolute_path(self):
        return fs_friendly_str(self.get_file_name(
            name=self.get_file_name(
                name=self.equipment.name,
                suffix=self.generate_filtered_period(
                    from_time=self.from_time,
                    to_time=self.to_time
                )
            ),
            # path=self.export_root_directory_name
        ))

    @property
    def final_output_file_with_extension(self):
        return fs_friendly_str(self.get_file_name(
            name=self.final_output_file_absolute_path,
            extension=self.COMPRESSED_OUTPUT_FORMAT_TYPE,
            # path=self.export_root_directory_name
        ))

    def run(self):
        self.setup_working_directory(working_directory=self.working_root_directory_absolute_path)
        self.logger.warning('Working directory %s' % (self.working_root_directory_absolute_path))

        results = dict()

        self.logger.warning('Read data from database ...')
        fetch_begin_ts = datetime.now()
        self.results_pile = self.fetch_results(
            pile=self.results_pile,
            results=results
        )  # Adatok lekerese az adatbazisbol
        # fetch_end_ts = datetime.now()
        # fetch_delta = (fetch_end_ts - fetch_begin_ts).total_seconds()
        # self.logger.warning('Fetching data took %s s' % fetch_delta)
        # self.emit_state(text='A beolvasás %s s-ig tartott.' % fetch_delta)

        self.logger.warning('Process data ...')
        # process_begin_ts = datetime.now()
        self.processor_pile = self.process_data(pile=self.processor_pile, results=results)  # Adatok feldolgozasa

        # process_end_ts = datetime.now()
        # process_delta = (process_end_ts - process_begin_ts).total_seconds()
        # self.logger.warning('Processing data took %s s' % process_delta)
        # self.emit_state(text='A feldolgozás %s s-ig tartott.' % process_delta)

        self.logger.warning('Write to files ...')
        # filewrite_begin_ts = datetime.now()
        # self.filewriter_pile = self.write_output(pile=self.filewriter_pile, results=results)  # Adatok fajlba irasa

        filewrite_end_ts = datetime.now()
        # filewrite_delta = (filewrite_end_ts - filewrite_begin_ts).total_seconds()
        # self.logger.warning('Writing output took %s s' % filewrite_delta)
        # self.emit_state(text='A kimenet kiírása %s s-ig tartott.' % filewrite_delta)

        # self.read_data_parallel(results=results)

        # self.process_data_parallel(results=results)
        #
        # self.write_data_parallel(results=self.processed_results)

        self.wait_for_done(pile=self.results_pile)
        self.wait_for_done(pile=self.processor_pile)
        self.wait_for_done(pile=self.filewriter_pile)

        batch_delta = (filewrite_end_ts - fetch_begin_ts).total_seconds()
        self.logger.warning('Batched export took %s s' % batch_delta)
        self.emit_state(text='A kötelegelt export %s s-ig tartott.' % batch_delta)

        self.make_output()

    def fetch_results(self, pile, results: dict):
        runs = list(self.measure_runs)

        for measure_run in runs:
            try:
                self.logger.warning(
                    'Fetch results for equipment=%s, measure=%s, run=%s, waiting=%s, running=%s, free=%s.' % (
                        self.equipment.slug,
                        measure_run.measure.name,
                        measure_run.start_at,
                        pile.pool.waiting(),
                        pile.pool.running(),
                        pile.pool.free(),
                    ))

                antenna = self.get_antenna(measure=measure_run.measure)

                pile.spawn(
                    self.fetch_results_for_run,
                    antenna=antenna,
                    measure=measure_run.measure,
                    run=measure_run,
                    results=results
                )
            except BaseException as e:
                traceback.print_exc()
                self.logger.error('Exception %s: %s' % (type(e), str(e)))

        return pile

    def fetch_results_for_run(self, measure: Measure, run: MeasureRun, antenna: Antenna, results: dict):
        with kernel.app.app_context():
            # results.clear()
            # results[str(run.id)] = list(run.results_query)
            results = list(run.results_query)
            db_session.close_session(thread_id=threading.get_ident())

            self.emit_state(
                text='[%s:%s] - betöltés' % (
                    measure.name,
                    run.start_at
                )
            )
            self.emit_state(
                finished=True
            )

            self.processor_pile.spawn(
                self.process_data_for_run,
                antenna=antenna,
                service=self.service,
                measure=measure,
                run=run,
                # processed_results=self.processed_results,
                results=results
            )

    def process_data(self, pile, results: dict):
        # runs = list(self.measure_runs)
        #
        # for measure_run in runs:
        #     try:
        #         self.logger.warning(
        #             'Process output for equipment=%s, measure=%s, run=%s, waiting=%s, running=%s, free=%s.' % (
        #                 self.equipment.slug,
        #                 measure_run.measure.name,
        #                 measure_run.start_at,
        #                 pile.pool.waiting(),
        #                 pile.pool.running(),
        #                 pile.pool.free(),
        #             ))
        #         pile.spawn(
        #             self.process_data_for_run,
        #             service=self.service,
        #             measure=measure_run.measure,
        #             run=measure_run,
        #             processed_results=self.processed_results,
        #             results=results[str(measure_run.id)]
        #         )
        #     except BaseException as e:
        #         self.logger.error('Exception %s: %s' % (type(e), str(e)))

        return pile

    def process_data_for_run(self, service: MeasureService, measure: Measure, run: MeasureRun, antenna: Antenna,
                             results: list):

        with kernel.app.app_context():
            try:
                self.emit_state(
                    text='[%s:%s] - feldolgozás' % (
                        measure.name,
                        run.start_at
                    )
                )

                export_data = self.process_ordered(
                    antenna=antenna,
                    measure_service=service,
                    measure=measure,
                    measure_run=run,
                    results=results
                )

                # processed_results[str(run.id)] = dict(
                #     data=export_data,
                #     measure=measure,
                #     run=run
                # )
                self.filewriter_pile.spawn(
                    self.write_measure_output_csv,
                    measure=measure,
                    # processed_results=self.processed_results,
                    run=run,
                    export_data=export_data
                )
                if self.generate_images:
                    self.filewriter_pile.spawn(
                        self.write_measure_output_images,
                        measure=measure,
                        # processed_results=self.processed_results,
                        run=run,
                        export_data=export_data
                    )

                # self.emit_state(
                #     finished=True
                # )
                db_session.close_session(thread_id=threading.get_ident())
            except BaseException as e:
                traceback.print_exc()
                self.logger.error('Exception %s: %s' % (type(e), str(e)))

    def write_output(self, pile) -> eventlet.GreenPile:

        # for measure_key in results.keys():
        #     try:
        #         pile.spawn(
        #             self.write_measure_output,
        #             measure=results[measure_key]['measure'],
        #             processed_results=self.processed_results,
        #             run=results[measure_key]['run']
        #         )
        #     except BaseException as e:
        #         traceback.print_exc()
        #         self.logger.error('Exception %s: %s' % (type(e), str(e)))
        return pile

    def write_measure_output_images(self, measure: Measure, run: MeasureRun, export_data):
        try:
            self.write_export_figures_to_file(
                visualized_images=export_data['visualized_images'],
                path=self.working_root_directory_absolute_path,
                filename=self.current_image_file_path(
                    measure=run.measure,
                    run=run,
                    from_time=self.from_time,
                    to_time=self.to_time
                )
            )

            self.emit_state(
                finished=True
            )
        except BaseException as e:
            traceback.print_exc()
            self.logger.error('Exception creating image-files %s: %s' % (type(e), str(e)))

    def write_measure_output_csv(self, measure: Measure, run: MeasureRun, export_data):

        with kernel.app.app_context():
            try:

                self.write_export_file(
                    export_data=export_data,
                    path=self.working_root_directory_absolute_path,
                    filename=self.current_data_file_absolute_path(
                        measure=run.measure,
                        run=run,
                        from_time=self.from_time,
                        to_time=self.to_time
                    ),
                    with_header=True
                )
                self.emit_state(
                    finished=True
                )

                # db_session.close_session(thread_id=threading.get_ident())
            except BaseException as e:
                traceback.print_exc()
                self.logger.error('Exception %s: %s' % (type(e), str(e)))


class MergedMeasurementExport(MeasureRunProcessor):

    def __init__(
            self, workstation,
            measure_seq: list,
            equipment: Equipment,
            from_time=None,
            to_time=None,
            generate_images=False
    ):
        measures = equipment.filter_measures(from_time=from_time, to_time=to_time, measure_seq=measure_seq)
        runs = equipment.filter_measure_runs(from_time=from_time, to_time=to_time, measure_seq=measure_seq)

        super().__init__(
            workstation=workstation,
            equipment=equipment,
            from_time=from_time,
            to_time=to_time,
            generate_images=False
        )

        self.export_processor_batch_size = kernel.app.config['EXPORT_PROCESSOR_BATCH_SIZE']

        self.measures = measures
        self.merged_export_data = dict()
        self.first_run = None

        size_of_volume = runs.count()
        self.logger.info('Export data from %s-%s, %s measure-run chosen' % (
            from_time,
            to_time,
            size_of_volume
        ))
        self.emit_number_of_runs(size_of_volume * (3 if self.generate_images else 2))

        self.logger.warning('Setup merged export for %s ...' % equipment.slug)

        self.emit_state(text='Összefűzött exportálás kezdése a %s mérésein.' % equipment.name)

        self.queues = dict()
        for measure in self.measures:
            self.queues[str(measure.id)] = Queue()

    @property
    def working_root_directory_absolute_path(self):
        return os.path.join(kernel.app.config['EXPORT_FOLDER'], 'merged', '%s_%s_%s' % (
            self.equipment.slug,
            self.from_time,
            self.to_time
        ))

    def current_image_file_path(self, measure: Measure, run, from_time, to_time):
        return self.get_file_name(
            name=self.generate_measure_run_volume_name(
                equipment=self.equipment,
                measure=measure,
                run=run,
                from_time=from_time,
                to_time=to_time,
            ),
            extension=self.EXPORT_IMAGE_EXTENSION_TYPE
        )

    def current_data_file_absolute_path(self, measure: Measure, run, from_time, to_time):
        return self.get_file_name(
            name=self.generate_measure_volume_name(
                equipment=self.equipment,
                measure=measure,
                from_time=from_time,
                to_time=to_time,
            ),
            extension=self.DATA_FILE_TYPE
        )

    @property
    def final_output_file_absolute_path(self):
        return fs_friendly_str(self.get_file_name(
            name=self.get_file_name(
                name=self.equipment.name,
                suffix=self.generate_filtered_period(
                    from_time=self.from_time,
                    to_time=self.to_time
                )
            ),
            # path=self.export_root_directory_name
        ))

    @property
    def final_output_file_with_extension(self):
        return fs_friendly_str(self.get_file_name(
            name=self.final_output_file_absolute_path,
            extension=self.COMPRESSED_OUTPUT_FORMAT_TYPE,
            # path=self.export_root_directory_name
        ))

    def run(self):
        fetch_begin_ts = datetime.now()

        self.setup_working_directory(working_directory=self.working_root_directory_absolute_path)
        self.logger.warning('Working directory %s' % (self.working_root_directory_absolute_path))

        results = dict()

        try:
            self.logger.warning('Write out data ...')
            self.filewriter_hooks(pile=self.filewriter_pile)
        except BaseException as e:
            traceback.print_exc()
            self.logger.error('Exception %s: %s' % (
                type(e),
                str(e)
            ))

        try:
            self.logger.warning('Read data from database ...')
            self.fetch_results(
                pile=self.results_pile,
                results=results
            )  # Adatok lekerese az adatbazisbol

            self.logger.warning('Wait for fetching ...')
            self.wait_for_done(pile=self.results_pile)
            self.logger.warning('Wait for processing ...')
            self.wait_for_done(pile=self.processor_pile)

        except BaseException as exception_in_parallel_read:
            traceback.print_exc()
            self.logger.error('Exception %s: %s' % (
                type(exception_in_parallel_read),
                str(exception_in_parallel_read)
            ))

        try:
            for queue_key in self.queues.keys():
                self.queues[queue_key].put('END')

            #
            # # # self.filewriter_pile.spawn(self.write_output, pile=self.filewriter_pile)  # Adatok fajlba irasa
            self.wait_for_done(pile=self.filewriter_pile)
            #
            # # self.filewriter_hooks(pile=self.filewriter_pile)
            #

            #
        except BaseException as exception_in_parallel_process:
            traceback.print_exc()
            self.logger.error('Exception %s: %s' % (
                type(exception_in_parallel_process),
                str(exception_in_parallel_process)
            ))

        filewrite_end_ts = datetime.now()

        batch_delta = (filewrite_end_ts - fetch_begin_ts).total_seconds()
        self.logger.warning('Merged export took %s s' % batch_delta)
        self.emit_state(text='Az összefűzött export %s s-ig tartott.' % batch_delta)
        #
        self.make_output()

    def fetch_results(self, pile, results: dict) -> eventlet.GreenPile:
        try:
            measures = self.measures
            self.logger.warning('[%s] Fetch %s measures ...' % (
                self.equipment.slug,
                measures.count()
            ))

            for measure in measures.yield_per(1):
                try:
                    # first_measure_run = measure.first_run(from_timestamp=self.from_time, to_timestamp=self.to_time)

                    # self.logger.warning('Fetch runs for equipment=%s, measure=%s, run=%s.' % (
                    #     self.equipment.slug,
                    #     measure.name,
                    #     first_measure_run.start_at,
                    # ))
                    self.logger.info('[%s:%s] * Spawn process runs' % (
                        self.equipment.slug,
                        measure.name
                    ))
                    pile.spawn(self.fetch_results_for_run, measure=measure)
                    # self.fetch_results_for_run(measure=measure)
                except BaseException as exception_at_spawn_iteration:
                    traceback.print_exc()
                    self.logger.error('Exception %s: %s' % (
                        type(exception_at_spawn_iteration),
                        str(exception_at_spawn_iteration)
                    ))

            self.logger.warning('[%s] Measures fetched.' % (
                self.equipment.slug
            ))
        except BaseException as exception_at_spawn:
            traceback.print_exc()
            self.logger.error('Exception %s: %s' % (type(exception_at_spawn), str(exception_at_spawn)))

        return pile

    def fetch_results_for_run(self, measure: Measure):

        with kernel.app.app_context():
            try:
                antenna = self.get_antenna(measure=measure)
                measure_entity = db_session.query(Measure).get(measure.id)
                measure_runs_query = measure_entity.get_measure_runs_by_interval(from_ts=self.from_time,
                                                                                 to_ts=self.to_time)
                measure_runs = measure_runs_query.order_by(asc(MeasureRun.start_at))
                self.logger.warning('[%s:%s] Fetch %s measure runs ...' % (
                    self.equipment.slug,
                    measure.name,
                    measure_runs_query.count()
                ))

                for run in measure_runs.yield_per(self.export_processor_batch_size):
                    self.emit_state(
                        text='[%s:%s] - betöltés' % (
                            measure.name,
                            run.start_at
                        )
                    )

                    try:
                        self.logger.info('[%s:%s] * Spawn process for results from %s' % (
                            self.equipment.slug,
                            measure.name,
                            run.start_at
                        ))
                        self.processor_pile.spawn(
                            self.process_data_for_run,
                            antenna=antenna,
                            service=self.service,
                            measure=measure,
                            run=run
                        )
                    except BaseException as e:
                        traceback.print_exc()
                        self.logger.error('Exception %s: %s' % (type(e), str(e)))
            except BaseException as e:
                traceback.print_exc()
                self.logger.error('Exception %s: %s' % (type(e), str(e)))
            finally:
                db_session.close_session(thread_id=threading.get_ident())
                self.logger.info('[%s:%s] Measure runs fetched.' % (
                    self.equipment.slug,
                    measure.name
                ))

    def process_data(self, pile, results: dict) -> eventlet.GreenPile:

        return pile

    def process_data_for_run(self, service: MeasureService, measure: Measure, run: MeasureRun, antenna: Antenna):

        with kernel.app.app_context():
            export_data = None

            try:
                self.emit_state(
                    text='[%s:%s] - feldolgozás' % (
                        measure.name,
                        run.start_at
                    )
                )

                export_data = self.process_ordered(
                    antenna=antenna,
                    measure_service=service,
                    measure=measure,
                    measure_run=run,
                    results=list(run.results_query)
                )

                # merged_export_data[fs_friendly_str(measure.name)] = export_data
                self.emit_state(
                    finished=True
                )

                self.logger.info('Data queued for equipment=%s measure=%s run=%s' % (
                    self.equipment.slug,
                    measure.name,
                    run.start_at
                ))
                self.queues[str(measure.id)].put(dict(
                    measure=measure,
                    export_data=export_data,
                    run=run
                ))
                # try:
                #     self.filewriter_pile.spawn(
                #         self.write_measure_output_csv,
                #         measure=measure,
                #         export_data=export_data,
                #         run=run
                #     )
                # except BaseException as e:
                #     self.logger.error('Exception %s: %s' % (type(e), str(e)))
                # try:
                #     self.filewriter_pile.spawn(
                #         self.write_measure_output_image,
                #         measure=measure,
                #         export_data=export_data,
                #         run=run
                #     )
                # except BaseException as e:
                #     self.logger.error('Exception %s: %s' % (type(e), str(e)))
            except BaseException as e:
                traceback.print_exc()
                self.logger.error('Exception %s: %s' % (type(e), str(e)))
            finally:
                db_session.close_session(thread_id=threading.get_ident())
                return export_data

    def write_output(self, pile) -> eventlet.GreenPile:

        for measure_key in self.queues.keys():
            queue = self.queues[measure_key]
            while not queue.empty():
                result = queue.get()

            try:
                pile.spawn(
                    self.write_measure_output_csv,
                    measure=result['measure'],
                    export_data=result['export_data'],
                    run=result['run']
                )
            except BaseException as e:
                traceback.print_exc()
                self.logger.error('Exception %s: %s' % (type(e), str(e)))
            try:
                pile.spawn(
                    self.write_measure_output_image,
                    measure=result['measure'],
                    export_data=result['export_data'],
                    run=result['run']
                )
            except BaseException as e:
                traceback.print_exc()
                self.logger.error('Exception %s: %s' % (type(e), str(e)))
        return pile

    def filewriter_hooks(self, pile):
        self.logger.warning('Setup filewriter queues ...')
        for measure_key in self.queues.keys():
            try:
                self.logger.info('[%s:%s] * Spawn filewriter hook ...' % (
                    self.equipment.slug,
                    measure_key
                ))
                queue = self.queues[measure_key]
                pile.spawn(
                    self.filewriter_hook,
                    queue=queue,
                    pile=pile
                )
                # self.filewriter_hook(
                #     queue=queue,
                #     pile=pile
                # )
            except BaseException as e:
                traceback.print_exc()

                self.logger.error('Exception %s: %s' % (type(e), str(e)))

    def filewriter_hook(self, queue: Queue, pile):
        self.logger.warning('Run hook started')
        first = True
        try:
            while True:
                try:
                    msg = queue.get(block=False, timeout=0.001)
                    self.logger.warning('Run iteration begins, message=%s' % str(msg)[0:100])
                    if msg == 'END':
                        return
                    else:
                        measure = msg['measure']
                        run = msg['run']
                        self.logger.info('[%s:%s] * Spawn background write to %s' % (
                            self.equipment.slug,
                            measure.name,
                            run.start_at
                        ))
                        pile.spawn(
                            self.write_measure_output_csv,
                            measure=msg['measure'],
                            export_data=msg['export_data'],
                            run=msg['run'],
                            with_header=first
                        )
                        if self.generate_images:
                            pile.spawn(
                                self.write_measure_output_image,
                                measure=msg['measure'],
                                export_data=msg['export_data'],
                                run=msg['run'],
                            )
                        # self.write_measure_output_csv(
                        #     measure=msg['measure'],
                        #     export_data=msg['export_data'],
                        #     run=msg['run'],
                        #     with_header=first
                        # )
                        #
                        # if self.generate_images:
                        #     self.write_measure_output_image(
                        #         measure=measure,
                        #         run=run,
                        #         export_data=msg['export_data'],
                        #     )

                        first = False
                    self.logger.warning('Run iteration ended')
                except Empty as empty:
                    time.sleep(0.001)
                    # continue
                except BaseException as e:
                    traceback.print_exc()
                    self.logger.error('Exception %s: %s' % (type(e), str(e)))
        except BaseException as hook_exception:
            traceback.print_exc()
            self.logger.error('Exception %s: %s' % (type(hook_exception), str(hook_exception)))
        finally:
            self.logger.warning('Run hook ended')

    def write_measure_output_csv(self, measure: Measure, run: MeasureRun, export_data, with_header=True):
        with kernel.app.app_context():
            try:
                self.logger.warning('[%s:%s] Write export data file for run at %s' % (
                    self.equipment.slug,
                    measure.name,
                    run.start_at
                ))
                self.write_export_file(
                    export_data=export_data,
                    path=self.working_root_directory_absolute_path,
                    filename=self.current_data_file_absolute_path(
                        measure=measure,
                        run=run,
                        from_time=self.from_time,
                        to_time=self.to_time
                    ),
                    with_header=with_header,
                    mode='w' if with_header else 'a'
                )

                self.emit_state(
                    finished=True
                )

                # db_session.close_session(thread_id=threading.get_ident())
            except BaseException as e:
                traceback.print_exc()

                self.logger.error('Exception %s: %s' % (type(e), str(e)))

    def write_measure_output_image(self, measure: Measure, run: MeasureRun, export_data):

        with kernel.app.app_context():
            try:
                self.logger.warning('[%s:%s] Write export image file for run at %s' % (
                    self.equipment.slug,
                    measure.name,
                    run.start_at
                ))
                self.write_export_figures_to_file(
                    visualized_images=export_data['visualized_images'],
                    path=self.working_root_directory_absolute_path,
                    filename=self.current_image_file_path(
                        measure=measure,
                        run=run,
                        from_time=self.from_time,
                        to_time=self.to_time
                    )
                )

                self.emit_state(
                    finished=True
                )
            except BaseException as e:
                traceback.print_exc()
                self.logger.error('Exception creating image-files %s: %s' % (type(e), str(e)))

            # db_session.close_session(thread_id=threading.get_ident())


class ExporterDataAccessObject(LoggableMixin):

    def __init__(self, equipment):
        super().__init__()
        self.equipment = equipment

    def fetch_measure_runs(self, from_time: datetime, to_time: datetime, measure_seq: list):
        measure_runs = self.equipment.filter_measure_runs(
            to_time=to_time,
            from_time=from_time,
            measure_seq=measure_seq
        )
        return measure_runs

    def fetch_measures(self, from_time: datetime, to_time: datetime, measure_seq: list):
        measures = self.equipment.filter_measures(
            from_time=from_time,
            to_time=to_time,
            measure_seq=measure_seq
        )
        return measures

    def fetch_measure_runs_by_measure(self, measure, from_time: datetime, to_time: datetime):
        measure_runs = measure.get_measure_runs_by_interval(
            from_ts=from_time,
            to_ts=to_time
        )
        return measure_runs


class ExportFeedback(LoggableMixin):

    def emit_state(self, text=None, finished=False):
        if text is None:
            socket.emit("export_state", dict(
                finished=finished
            ))
        else:
            socket.emit("export_state", dict(
                text_log=text,
                finished=finished
            ))

    def emit_number_of_runs(self, size_of_volume):
        socket.emit("export_state", dict(
            num_of_runs=size_of_volume
        ))


class BaseExporter(LoggableMixin):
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

        self.pool = eventlet.GreenPool(size=1)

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
        if self.working_directory is not None:
            os.makedirs(self.working_directory, exist_ok=True)
        self.feedback.emit_state(text='Exportálás ...')
        try:

            pile = eventlet.GreenPile(size_or_pool=self.pool)

            self.export(pile=pile)
            time.sleep(5)
            self.pool.waitall()
            self.finish()
        except BaseException as e:
            self.logger.error(e)
            traceback.print_exc()

    def export(self, pile: eventlet.GreenPile):
        raise NotImplementedError('Method export should overridden')

    def finish(self):
        self.feedback.emit_state(text='Csomagolás ...')
        compressor = ExportCompressor(
            working_directory=self.export_root_directory_name,
            input_root=self.working_directory,
            filename=self.final_output_file
        )
        compressor.compress()

        self.feedback.emit_state(text='Csomagolás sikeresen befejezve.')

    def clean_up(self):

        self.feedback.emit_state(text='Letöltött adatok takarítása ...')
        if kernel.app.config['CLEANUP_AFTER_EXPORT']:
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
        self.feedback.emit_state(text='Letöltés ...')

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


class SingleMeasurementExporter(BaseExporter):

    def __init__(self, workstation, equipment, measure_run, with_images=True, only_last_image=True, with_header=True):
        super().__init__(
            workstation=workstation,
            equipment=equipment,
            with_images=with_images,
            only_last_image=only_last_image,
            working_directory=os.path.join(kernel.app.config['EXPORT_FOLDER'], 'single', str(measure_run.id))
        )

        self.measure_run = measure_run
        self.measure = measure_run.measure
        self.measure_service = kernel.service(equipment.slug)
        self.with_header = with_header

        self.data_filename = '%s_%s' % (
            self.measure.name,
            datetime.strftime(self.measure_run.start_at, self.TIMESTAMP_FORMAT_IN_NAMES)
        )

        self.image_filename = '%s_%s' % (
            self.measure.name,
            datetime.strftime(self.measure_run.start_at, self.TIMESTAMP_FORMAT_IN_NAMES)
        )

    @property
    def final_output_file(self):
        return '%s_%s' % (
            self.measure.name,
            datetime.strftime(self.measure_run.start_at, self.TIMESTAMP_FORMAT_IN_NAMES)
        )

    @property
    def final_output_file_with_extension(self):
        return '%s.%s' % (
            self.final_output_file,
            ExportCompressor.COMPRESSED_OUTPUT_FORMAT_TYPE
        )

    def write_image(self, measure_result: MeasureResult):
        with ExportImageFileWriter(
                working_directory=self.working_directory,
                # relative_path=self.measure_run.id,
                output_filename=self.image_filename,
                dpi=self.dpi,
                width=self.image_width,
                height=self.image_height
        ) as writer:
            writer.meta(equipment=self.equipment, measure=self.measure, measure_result=measure_result,
                        measure_service=self.measure_service)
            writer.markers(measure_result=measure_result, measure_service=self.measure_service)
            writer.plot(measure_result=measure_result, measure_service=self.measure_service)

    def write_data_file(self, measure_run: MeasureRun):
        with ExportFileWriter(
                working_directory=self.working_directory,
                # relative_path=self.measure_run.id,
                output_filename=self.data_filename,
                mode='w' if self.with_header else 'a'
        ) as writer:
            if self.with_header:
                writer.header(
                    workstation=self.workstation,
                    measure=self.measure,
                    measure_run=measure_run,
                    measure_service=self.measure_service,
                    antenna=Antenna()
                )

                for measure_result in measure_run.results:
                    writer.markers(measure_result=measure_result)

            writer.body(
                measure=self.measure,
                measure_result_list=measure_run.results,
                measure_service=self.measure_service
            )

    def export(self, pile: eventlet.GreenPile):

        self.export_mesure_run(measure_run=self.measure_run)

    def export_mesure_run(self, measure_run: MeasureRun):
        self.write_data_file(measure_run=measure_run)

        if self.with_images and self.only_last_image:
            measure_result = measure_run.last_result
            self.write_image(measure_result=measure_result)
        elif self.with_images and not self.only_last_image:
            for measure_result in measure_run.results:
                self.write_image(measure_result=measure_result)
        else:
            pass


class BatchMeasurementExporter(BaseExporter):

    def __init__(self,
                 measure_seq: list,
                 workstation: Workstation,
                 equipment: Equipment,
                 from_time=None,
                 to_time=None,
                 concatenate_results=False,
                 with_images=True,
                 only_last_image=True):
        super().__init__(
            workstation=workstation,
            equipment=equipment,
            with_images=with_images,
            only_last_image=only_last_image,

            working_directory=os.path.join(kernel.app.config['EXPORT_FOLDER'], 'batch', '%s_%s_%s' % (
                equipment.slug,
                datetime.strftime(from_time, self.TIMESTAMP_FORMAT_IN_NAMES),
                datetime.strftime(to_time, self.TIMESTAMP_FORMAT_IN_NAMES)
            ))
        )
        self.from_time = from_time
        self.to_time = to_time
        self.measure_seq = measure_seq
        self.concatenate_results = concatenate_results

    def get_data_filename(self, measure_run: MeasureRun):
        if self.concatenate_results:
            return '%s_%s_%s-%s' % (
                self.equipment.slug,
                measure_run.measure.name,
                datetime.strftime(self.from_time, self.TIMESTAMP_FORMAT_IN_NAMES),
                datetime.strftime(self.to_time, self.TIMESTAMP_FORMAT_IN_NAMES)
            )
        else:
            return '%s_%s_%s' % (
                self.equipment.slug,
                measure_run.measure.name,
                datetime.strftime(measure_run.start_at, self.TIMESTAMP_FORMAT_IN_NAMES)
            )

    def get_image_filename(self, measure_run: MeasureRun):
        if self.concatenate_results:
            return '%s_%s_%s-%s' % (
                self.equipment.slug,
                measure_run.measure.name,
                datetime.strftime(self.from_time, self.TIMESTAMP_FORMAT_IN_NAMES),
                datetime.strftime(self.to_time, self.TIMESTAMP_FORMAT_IN_NAMES)
            )
        else:
            return '%s_%s_%s' % (
                self.equipment.slug,
                measure_run.measure.name,
                datetime.strftime(measure_run.start_at, self.TIMESTAMP_FORMAT_IN_NAMES)
            )

    @property
    def final_output_file(self):
        return '%s_%s-%s' % (
            self.equipment.slug,
            datetime.strftime(self.from_time, self.TIMESTAMP_FORMAT_IN_NAMES),
            datetime.strftime(self.to_time, self.TIMESTAMP_FORMAT_IN_NAMES)
        )

    @property
    def final_output_file_with_extension(self):
        return '%s.%s' % (
            self.final_output_file,
            ExportCompressor.COMPRESSED_OUTPUT_FORMAT_TYPE
        )

    def fetch_measure_runs(self):
        measure_runs = self.dao.fetch_measure_runs(
            from_time=self.from_time,
            to_time=self.to_time,
            measure_seq=self.measure_seq
        )
        return measure_runs

    def run(self):
        self.feedback.emit_number_of_runs(self.fetch_measure_runs().count())
        super().run()

    def parallel_export(self, pile: eventlet.GreenPile, measure_run, first_run):
        try:
            run_exporter = SingleMeasurementExporter(
                equipment=self.equipment,

                workstation=self.workstation,
                with_images=self.with_images,
                only_last_image=self.only_last_image,
                measure_run=measure_run,
                with_header=first_run
            )
            run_exporter.data_filename = self.get_data_filename(measure_run=measure_run)
            run_exporter.data_filename = self.get_image_filename(measure_run=measure_run)
            run_exporter.working_directory = self.working_directory
            run_exporter.export(pile=pile)
            self.feedback.emit_state(text='[%s:%s] mérés exportálva' % (
                measure_run.measure.name,
                datetime.strftime(measure_run.start_at, self.TIMESTAMP_FORMAT_IN_FEEDBACK),
            ))
            self.feedback.emit_state(finished=True)
        except BaseException as e:
            self.logger.error(str(e))

    def export(self, pile: eventlet.GreenPile):
        first_run = True

        if self.concatenate_results:
            for measure_run in self.fetch_measure_runs():
                self.parallel_export(measure_run=measure_run, first_run=first_run, pile=pile)
                if self.concatenate_results:
                    first_run = False
        else:
            for measure_run in self.fetch_measure_runs():
                # pile.spawn(self.parallel_export, measure_run=measure_run, first_run=first_run, pile=pile)
                self.parallel_export(measure_run=measure_run, first_run=first_run, pile=pile)
                self.logger.warning('[%s:%s] spawned export process' % (
                    measure_run.measure.name,
                    datetime.strftime(measure_run.start_at, self.TIMESTAMP_FORMAT_IN_FEEDBACK),
                ))
                if self.concatenate_results:
                    first_run = False


class MergedMeasurementExporter(BaseExporter):

    def __init__(self,
                 measure_seq: list,
                 workstation: Workstation,
                 equipment: Equipment,
                 from_time=None,
                 to_time=None,
                 with_images=True,
                 only_last_image=True):
        super().__init__(
            workstation=workstation,
            equipment=equipment,
            with_images=with_images,
            only_last_image=only_last_image,
            working_directory=os.path.join(kernel.app.config['EXPORT_FOLDER'], 'merged', '%s_%s_%s' % (
                equipment.slug,
                datetime.strftime(from_time, self.TIMESTAMP_FORMAT_IN_NAMES),
                datetime.strftime(to_time, self.TIMESTAMP_FORMAT_IN_NAMES)
            ))
        )
        self.from_time = from_time
        self.to_time = to_time
        self.measure_seq = measure_seq

    @property
    def final_output_file(self):
        return '%s_%s-%s' % (
            self.equipment.slug,
            datetime.strftime(self.from_time, self.TIMESTAMP_FORMAT_IN_NAMES),
            datetime.strftime(self.to_time, self.TIMESTAMP_FORMAT_IN_NAMES)
        )

    @property
    def final_output_file_with_extension(self):
        return '%s.%s' % (
            self.final_output_file,
            ExportCompressor.COMPRESSED_OUTPUT_FORMAT_TYPE
        )

    def fetch_measures(self):
        measures = self.dao.fetch_measures(from_time=self.from_time, to_time=self.to_time, measure_seq=self.measure_seq)
        return measures

    def fetch_measure_runs(self, measure):
        measure_runs = measure.get_measure_runs_by_interval(
            from_ts=self.from_time,
            to_ts=self.to_time
        )
        return measure_runs

    def run(self):
        self.feedback.emit_number_of_runs(self.dao.fetch_measure_runs(
            from_time=self.from_time,
            to_time=self.to_time,
            measure_seq=self.measure_seq
        ).count())
        super().run()

    def export(self, pile: eventlet.GreenPile):
        equipment = self.equipment
        for measure in self.fetch_measures():
            run_exporter = BatchMeasurementExporter(
                equipment=equipment,
                workstation=self.workstation,
                with_images=self.with_images,
                only_last_image=self.only_last_image,
                measure_seq=[measure.id],
                concatenate_results=True,
                from_time=self.from_time,
                to_time=self.to_time
            )
            run_exporter.working_directory = self.working_directory
            run_exporter.export(pile=pile)


class ExportCompressor(LoggableMixin):
    COMPRESSED_OUTPUT_FORMAT_TYPE = 'zip'

    def __init__(self, working_directory, input_root, filename):
        super().__init__()
        self.working_directory = working_directory
        self.input_root = input_root
        self.filename = filename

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

        # self.logger.warning
        print('Compression took %s sec.' % (
            1
        ))


class ExportFileWriter:
    CHARACTER_ENCODING = 'utf-8'
    DATA_EXTENSION = 'csv'

    def __init__(self, working_directory, output_filename, mode='w'):
        self.working_directory = working_directory
        self.output_filename = output_filename
        self.mode = mode
        self.fh = None

    def _open_file(self, path, name, mode='w'):
        """
        Open file for export.
        :param path: Root path of the file
        :param name: File name
        :param mode: Write mode
        :return: File handler
        """
        os.makedirs(path, exist_ok=True)
        return io.open(os.path.join(path, '%s.%s' % (name, self.DATA_EXTENSION)), mode,
                       encoding=self.CHARACTER_ENCODING)

    def __enter__(self):
        self.fh = self._open_file(self.working_directory, self.output_filename, mode=self.mode)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.fh.close()
        self.fh = None
        return self

    def header(self, workstation: Workstation, measure_service: MeasureService, measure: Measure,
               measure_run: MeasureRun, antenna: Antenna):
        """
        Create export header data.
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
            self.fh.write(
                "%s: %s\n" % (
                    header_data[key]['label'],
                    header_data[key]['value']
                )
            )
        self.fh.write("\n")
        return self

    def body(self, measure: Measure, measure_result_list: list, measure_service: MeasureService):

        """
                Adatsorok irasa fajlba
                :param file_handler: Fajl kezelo
                :param body_data: Exportalt adat torzs
                :return:
                """
        k_factor = measure.k_factor
        for measure_result in measure_result_list:
            line = measure_service.generate_export_item(
                measure_result=measure_result,
                k_factor=k_factor
            )
            self.fh.write("%s\n" % ', '.join(str(e) for e in line))
        return self

    def markers(self, measure_result: MeasureResult):
        """
        Markerek irasa fajlba
        :param file_handler: Fajl kezelo
        :param marker_data: Exportalt adat markerek
        :return:
        """
        marker_data = measure_result.effective_markers
        for marker in marker_data:
            self.fh.write("%s\n" % ', '.join([
                marker['text'],
                marker['title'],
                marker['label']
            ]))
        self.fh.write("\n")

        return self


class ExportImageFileWriter:
    EXPORT_IMAGE_EXTENSION_TYPE = 'png'

    def __init__(self, working_directory, output_filename, dpi, width, height):
        self.working_directory = working_directory
        self.output_filename = output_filename
        self.width = width
        self.height = height
        self.dpi = dpi
        self.plt = None
        self.fig = None
        self.ax = None

    def __enter__(self):
        import matplotlib.pyplot as plt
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
        self.ax = None
        self.fig = None
        self.plt = None
        return self

    def meta(self, equipment: Equipment, measure: Measure, measure_result: MeasureResult,
             measure_service: MeasureService):
        DPI = self.fig.get_dpi()
        self.fig.set_size_inches(
            float(self.width) / float(DPI),
            # float(kernel.app.config['EXPORT_RESOUTION_WIDTH']) / float(DPI),
            float(self.height) / float(DPI)
            # float(kernel.app.config['EXPORT_RESOUTION_HEIGHT']) / float(DPI)
        )

        self.ax.grid()

        timestamp = datetime.utcfromtimestamp(measure_result.data['time']).strftime("-%Y_%m_%d-%H_%M_%S")
        self.plt.title(measure_service.graph_title(
            measure=measure,
            equipment=equipment,
            timestamp=timestamp
        ))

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

        points = measure_result.visualization_data['data']

        x_values = [measure_service.get_representable_value(p['x'], measure_result.created_at) for p in points]
        y_values = [measure_service.get_representable_value(p['y'], measure_result.created_at) for p in points]

        self.ax.plot(x_values, y_values)

        return self

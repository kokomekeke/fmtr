import glob
import json
import os.path
import shutil
import threading
import traceback
import zipfile
from collections import OrderedDict
from mimetypes import MimeTypes
from datetime import datetime
from multiprocessing.pool import Pool

import multiprocessing
from operator import itemgetter

import eventlet
from flask import send_file, current_app
from sqlalchemy import desc

import app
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


class MeasureRunProcessor(object):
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
        self.measure_service = None

        self.from_time = from_time
        self.to_time = to_time
        self.generate_images = generate_images
        self.generate_only_last = generate_only_last

        self.workstation = workstation
        self.equipment = equipment

        self.results = []

        self.export_from_database_pool_size = kernel.app.config['EXPORT_DATABASE_POOL_SIZE']
        self.results_pile = self.create_pile_and_pool(self.export_from_database_pool_size)
        self.export_processor_pool_size = kernel.app.config['EXPORT_PROCESSOR_POOL_SIZE']
        self.processor_pile = self.create_pile_and_pool(self.export_processor_pool_size)
        self.export_to_filestream_pool_size = kernel.app.config['EXPORT_FILESTREAM_POOL_SIZE']
        self.filewriter_pile = self.create_pile_and_pool(self.export_to_filestream_pool_size)

        current_app.logger.warning('Setup export ...')
        current_app.logger.info('Filestream pool size: %s' % self.export_to_filestream_pool_size)
        current_app.logger.info('Processor pool size: %s' % self.export_processor_pool_size)
        current_app.logger.info('Database pool size: %s' % self.export_from_database_pool_size)
        current_app.logger.info('Workstation: %s' % self.workstation.slug)
        current_app.logger.info('Equipment: %s' % self.equipment.name)
        current_app.logger.info('From: %s' % self.from_time)
        current_app.logger.info('To: %s' % self.to_time)
        current_app.logger.info('Generate pictures: %s' % self.generate_images)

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
        kernel.app.logger.warning('Download compressed export output "%s"' % self.final_output_file_with_extension)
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

    def _create_header(self, measure_service: MeasureService, measure: Measure, measure_run: MeasureRun):
        """
        Create export header data.
        :param workstation: Workstation entity
        :param measure_run: MeasureRun entity
        :return: Export header data map
        """

        antenna_id = measure.configuration['antenna']
        antenna_entity = db_session.query(Antenna).get(antenna_id)

        return measure_service.generate_export_header(
            measure=measure,
            measure_run=measure_run,
            workstation=self.workstation,
            antenna=antenna_entity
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
        kernel.app.logger.info('Current figurine DPI: %s' % DPI)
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

                kernel.app.logger.info('Write export figures to %s (dpi=%s)' % (
                    filename,
                    dpi
                ))

                plt.savefig(
                    fname=os.path.join(path, '%s' % (
                        filename)),
                    format=self.EXPORT_IMAGE_EXTENSION_TYPE,
                    dpi=dpi
                )

    def write_export_file(self, export_data, path, filename, with_header=True):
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
                mode='w'
                # mode='w' if with_header else 'a'
        ) as file_handler:
            if with_header:
                self.file_write_header(
                    file_handler=file_handler,
                    header_data=export_data['data_header']
                )
                app.kernel().app.logger.info('%s header line written to %s' % (
                    len(export_data['data_header']),
                    filename
                ))

            self.file_write_markers(
                file_handler=file_handler,
                marker_data=export_data['data_markers']
            )
            app.kernel().app.logger.info('%s markers written to %s' % (
                len(export_data['data_markers']),
                filename
            ))

            self.file_write_body(
                file_handler=file_handler,
                body_data=export_data['data_items']
            )
            app.kernel().app.logger.info('%s data-line written to %s' % (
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
        file_handler.write("\n")
        for marker in marker_data:
            file_handler.write("%s\n" % ', '.join(marker))

    def file_write_header(self, file_handler, header_data: dict) -> None:
        """
        Fejlec fajlba irasa
        :param file_handler: Fajl kezelo
        :param header_data: Exportalt adat fejlec
        :return:
        """
        for key in header_data.keys():
            file_handler.write(
                "%s: %s\n" % (
                    header_data[key]['label'],
                    header_data[key]['value']
                )
            )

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

            kernel.app.logger.warning('Generate figure for measure measure=%s, result=%s' % (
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
            kernel.app.logger.warning('Generate figures for measure measure=%s ...' % (
                measure_entity.name,
            ))

            for measure_result in measure_result_list:
                kernel.app.logger.warning('- figure measure=%s, result=%s' % (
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
                        results: list):

        data_header, data_items, data_markers, visualized_images = self.process_export(
            service=measure_service,
            measure=measure,
            run=measure_run,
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
                       measure_result_list):
        """
        Create data from export items
        :return: Array of results
        """
        header = []
        body = []
        markers = []
        pictures = []
        # TODO: ez itt mindig üres... Kell-e?
        # Igen kell, mivel ha a képeket fel akarjuk dolgozni akkor
        # legyen meg a helye. Most egy matplotlibes implementácios probléma miatt van így.

        header = self._create_header(
            measure_service=service,
            measure=measure,
            measure_run=run
        )

        if len(measure_result_list) > 0:
            self.process_results(
                markers=markers,
                body=body,
                measure_service=service,
                measure_entity=measure,
                measure_result_list=measure_result_list
            )

            if self.generate_images:  # Ha kepet generalunk
                self.process_figurines(
                    plots=pictures,
                    measure_service=service,
                    measure_entity=measure,
                    measure_result_list=measure_result_list
                )
            else:
                kernel.app.logger.warning('No figures generated for measure measure=%s, run=%s' % (
                    measure.name,
                    run.start_at if run is not None else 'all'
                ))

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
            app.kernel().app.logger.warning(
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
        #     app.kernel().app.logger.warning('Pool is working, wait for exit.')
        #     self.wait_for_done(pool=pool)
        # else:
        #     app.kernel().app.logger.warning('Pool is done.')
        try:
            pile.pool.waitall()
            # while pool.next():
            #     app.kernel().app.logger.warning('Pool is working, wait for exit.')
        except StopIteration as sie:
            app.kernel().app.logger.warning('Pool is done.')

    def make_output(self):
        app.kernel().app.logger.warning('Compress output files ...')
        compress_begin_ts = datetime.now()
        self.create_compressed_output_file_from_directory(
            input_root_path=self.working_root_directory_absolute_path,
            output_path=self.export_root_directory_name,
            filename=self.final_output_file_absolute_path
        )
        compress_end_ts = datetime.now()
        compress_delta = (compress_end_ts - compress_begin_ts).total_seconds()
        app.kernel().app.logger.warning('Comporessing output took %s s' % compress_delta)
        self.emit_state(text='A csomagolás %s s-ig tartott.' % compress_delta)

    def read_data_parallel(self, results):
        app.kernel().app.logger.warning('Read data from database ...')
        fetch_begin_ts = datetime.now()
        self.results_pile = self.fetch_results(pile=self.results_pile,
                                               results=results)  # Adatok lekerese az adatbazisbol
        self.wait_for_done(pile=self.results_pile)
        fetch_end_ts = datetime.now()
        fetch_delta = (fetch_end_ts - fetch_begin_ts).total_seconds()
        app.kernel().app.logger.warning('Fetching data took %s s' % fetch_delta)
        self.emit_state(text='A beolvasás %s s-ig tartott.' % fetch_delta)

    def process_data_parallel(self, results):
        app.kernel().app.logger.warning('Process data ...')
        process_begin_ts = datetime.now()
        self.processor_pile = self.process_data(pile=self.processor_pile, results=results)  # Adatok feldolgozasa
        self.wait_for_done(pile=self.processor_pile)
        process_end_ts = datetime.now()
        process_delta = (process_end_ts - process_begin_ts).total_seconds()
        app.kernel().app.logger.warning('Processing data took %s s' % process_delta)
        self.emit_state(text='A feldolgozás %s s-ig tartott.' % process_delta)

    def write_data_parallel(self, results):
        app.kernel().app.logger.warning('Write to files ...')
        filewrite_begin_ts = datetime.now()
        self.filewriter_pile = self.write_output(pile=self.filewriter_pile, results=results)  # Adatok fajlba irasa
        self.wait_for_done(pile=self.filewriter_pile)
        filewrite_end_ts = datetime.now()
        filewrite_delta = (filewrite_end_ts - filewrite_begin_ts).total_seconds()
        app.kernel().app.logger.warning('Writing output took %s s' % filewrite_delta)
        self.emit_state(text='A kimenet kiírása %s s-ig tartott.' % filewrite_delta)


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
        current_app.logger.warning('Setup simple export for %s:%s ...' % (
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
        pool.spawn(
            self.process_data_for_run,
            service=self.service,
            measure=self.measure,
            run=self.measure_run,
            results=results
        )
        return pool

    def process_data_for_run(self, service: MeasureService, measure: Measure, run: MeasureRun, results: list):
        with kernel.app.app_context():
            export_data = self.process_ordered(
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
        app.kernel().app.logger.warning('Working directory %s' % (self.working_root_directory_absolute_path))

        results = []

        app.kernel().app.logger.warning('Read data from database ...')
        results_pool = self.fetch_results(results=results)  # Adatok lekerese az adatbazisbol
        results_pool.waitall()  # Kivarjuk az adatokat behuzo szalakat

        app.kernel().app.logger.warning('Process data and write to files ...')
        processor_pool = self.process_data(results=results)  # Adatok feldolgozasa
        processor_pool.waitall()

        app.kernel().app.logger.warning('Compress output files ...')

        self.create_compressed_output_file_from_directory(
            input_root_path=self.working_root_directory_absolute_path,
            output_path=self.export_root_directory_name,
            filename=self.final_output_file_absolute_path
        )
        app.kernel().app.logger.warning('Move simple-export to %s' % (self.final_output_file_with_extension))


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
        kernel.app.logger.info('Export data from %s-%s, %s measure-run chosen' % (
            from_time,
            to_time,
            size_of_volume
        ))
        self.emit_number_of_runs(size_of_volume * 3)

        current_app.logger.warning('Setup batch export for %s ...' % equipment.slug)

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
        app.kernel().app.logger.warning('Working directory %s' % (self.working_root_directory_absolute_path))

        results = dict()

        app.kernel().app.logger.warning('Read data from database ...')
        fetch_begin_ts = datetime.now()
        self.results_pile = self.fetch_results(
            pile=self.results_pile,
            results=results
        )  # Adatok lekerese az adatbazisbol
        # fetch_end_ts = datetime.now()
        # fetch_delta = (fetch_end_ts - fetch_begin_ts).total_seconds()
        # app.kernel().app.logger.warning('Fetching data took %s s' % fetch_delta)
        # self.emit_state(text='A beolvasás %s s-ig tartott.' % fetch_delta)

        app.kernel().app.logger.warning('Process data ...')
        # process_begin_ts = datetime.now()
        self.processor_pile = self.process_data(pile=self.processor_pile, results=results)  # Adatok feldolgozasa

        # process_end_ts = datetime.now()
        # process_delta = (process_end_ts - process_begin_ts).total_seconds()
        # app.kernel().app.logger.warning('Processing data took %s s' % process_delta)
        # self.emit_state(text='A feldolgozás %s s-ig tartott.' % process_delta)

        app.kernel().app.logger.warning('Write to files ...')
        # filewrite_begin_ts = datetime.now()
        # self.filewriter_pile = self.write_output(pile=self.filewriter_pile, results=results)  # Adatok fajlba irasa

        filewrite_end_ts = datetime.now()
        # filewrite_delta = (filewrite_end_ts - filewrite_begin_ts).total_seconds()
        # app.kernel().app.logger.warning('Writing output took %s s' % filewrite_delta)
        # self.emit_state(text='A kimenet kiírása %s s-ig tartott.' % filewrite_delta)

        # self.read_data_parallel(results=results)

        # self.process_data_parallel(results=results)
        #
        # self.write_data_parallel(results=self.processed_results)

        self.wait_for_done(pile=self.results_pile)
        self.wait_for_done(pile=self.processor_pile)
        self.wait_for_done(pile=self.filewriter_pile)

        batch_delta = (filewrite_end_ts - fetch_begin_ts).total_seconds()
        app.kernel().app.logger.warning('Batched export took %s s' % batch_delta)
        self.emit_state(text='A kötelegelt export %s s-ig tartott.' % batch_delta)

        self.make_output()

    def fetch_results(self, pile, results: dict):
        runs = list(self.measure_runs)

        for measure_run in runs:
            try:
                current_app.logger.warning(
                    'Fetch results for equipment=%s, measure=%s, run=%s, waiting=%s, running=%s, free=%s.' % (
                        self.equipment.slug,
                        measure_run.measure.name,
                        measure_run.start_at,
                        pile.pool.waiting(),
                        pile.pool.running(),
                        pile.pool.free(),
                    ))
                pile.spawn(
                    self.fetch_results_for_run,
                    measure=measure_run.measure,
                    run=measure_run,
                    results=results
                )
            except BaseException as e:
                current_app.logger.error('Exception %s: %s' % (type(e), str(e)))

        return pile

    def fetch_results_for_run(self, measure: Measure, run: MeasureRun, results: dict):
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
        #         current_app.logger.warning(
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
        #         current_app.logger.error('Exception %s: %s' % (type(e), str(e)))

        return pile

    def process_data_for_run(self, service: MeasureService, measure: Measure, run: MeasureRun, results: list):

        with kernel.app.app_context():
            try:
                self.emit_state(
                    text='[%s:%s] - feldolgozás' % (
                        measure.name,
                        run.start_at
                    )
                )

                export_data = self.process_ordered(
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
                current_app.logger.error('Exception %s: %s' % (type(e), str(e)))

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
        #         current_app.logger.error('Exception %s: %s' % (type(e), str(e)))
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
            current_app.logger.error('Exception creating image-files %s: %s' % (type(e), str(e)))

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
                current_app.logger.error('Exception %s: %s' % (type(e), str(e)))


class MergedMeasurementExport(MeasureRunProcessor):

    def __init__(
            self, workstation,
            measures,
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

        self.measures = measures
        self.merged_export_data = dict()
        self.first_run = None

        size_of_volume = self.measures.count()
        kernel.app.logger.info('Export data from %s-%s, %s measure-run chosen' % (
            from_time,
            to_time,
            size_of_volume
        ))
        self.emit_number_of_runs(size_of_volume)

        current_app.logger.warning('Setup merged export for %s ...' % equipment.slug)

        self.emit_state(text='Összefűzött exportálás kezdése a %s mérésein.' % equipment.name)

        self.queues = dict()
        for measure in self.measures:
            self.queues[str(measure.id)] = multiprocessing.Queue()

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
        self.setup_working_directory(working_directory=self.working_root_directory_absolute_path)
        app.kernel().app.logger.warning('Working directory %s' % (self.working_root_directory_absolute_path))

        results = dict()

        app.kernel().app.logger.warning('Read data from database ...')
        fetch_begin_ts = datetime.now()
        self.results_pile = self.fetch_results(
            pile=self.results_pile,
            results=results
        )  # Adatok lekerese az adatbazisbol

        app.kernel().app.logger.warning('Wait for fetching ...')
        self.wait_for_done(pile=self.results_pile)
        app.kernel().app.logger.warning('Wait for processing ...')
        self.wait_for_done(pile=self.processor_pile)
        app.kernel().app.logger.warning('Write out data ...')

        self.filewriter_pile = self.write_output(pile=self.filewriter_pile)  # Adatok fajlba irasa
        self.wait_for_done(pile=self.filewriter_pile)

        filewrite_end_ts = datetime.now()

        batch_delta = (filewrite_end_ts - fetch_begin_ts).total_seconds()
        app.kernel().app.logger.warning('Batched export took %s s' % batch_delta)
        self.emit_state(text='A kötelegelt export %s s-ig tartott.' % batch_delta)

        self.make_output()

    def fetch_results(self, pile, results: dict) -> eventlet.GreenPile:
        measures = list(self.measures)

        for measure in measures:
            try:
                first_measure_run = measure.first_run(from_timestamp=self.from_time, to_timestamp=self.to_time)

                current_app.logger.warning('Fetch results for equipment=%s, measure=%s, run=%s.' % (
                    self.equipment.slug,
                    measure.name,
                    first_measure_run.start_at,
                ))
                pile.spawn(self.fetch_results_for_run, measure=measure, results=[])
            except BaseException as e:
                current_app.logger.error('Exception %s: %s' % (type(e), str(e)))
        return pile

    def fetch_results_for_run(self, measure: Measure, results: list):
        with kernel.app.app_context():
            try:
                measure_runs = measure.get_measure_runs_by_interval(from_ts=self.from_time, to_ts=self.to_time)
                kernel.app.logger.info('Measure runs fetched')
                results = measure.get_measure_results_by_interval(from_ts=self.from_time, to_ts=self.to_time)
                kernel.app.logger.info('Measure results fetched')

                first_run = measure.first_run(from_timestamp=self.from_time, to_timestamp=self.to_time)
                kernel.app.logger.info('First run fetched')
                # for run in measure_runs:
                #     try:
                #         results += list(run.results_query)
                #
                #         self.emit_state(
                #             finished=True
                #         )
                #     except BaseException as e:
                #         current_app.logger.error('Exception %s: %s' % (type(e), str(e)))

                db_session.close_session(thread_id=threading.get_ident())


                try:
                    self.processor_pile.spawn(
                        self.process_data_for_run,
                        service=self.service,
                        measure=measure,
                        run=first_run,
                        results=list(results),
                        # merged_export_data=self.merged_export_data
                    )
                except BaseException as e:
                    current_app.logger.error('Exception %s: %s' % (type(e), str(e)))



            except BaseException as e:
                current_app.logger.error('Exception %s: %s' % (type(e), str(e)))

    def process_data(self, pile, results: dict) -> eventlet.GreenPile:

        # for measure_key in results.keys():
        #     try:
        #         pile.spawn(
        #             self.process_data_for_run,
        #             service=self.service,
        #             measure=results[measure_key]['measure'],
        #             run=results[measure_key]['run'],
        #             results=results[measure_key]['results'],
        #             merged_export_data=self.merged_export_data
        #         )
        #     except BaseException as e:
        #         current_app.logger.error('Exception %s: %s' % (type(e), str(e)))

        return pile

    def process_data_for_run(self, service: MeasureService, measure: Measure, run: MeasureRun, results: list):

        with kernel.app.app_context():
            export_data = None
            try:
                export_data = self.process_ordered(
                    measure_service=service,
                    measure=measure,
                    measure_run=run,
                    results=results
                )

                # merged_export_data[fs_friendly_str(measure.name)] = export_data
                self.emit_state(
                    finished=True
                )

                db_session.close_session(thread_id=threading.get_ident())

                kernel.app.logger.info('Data queued')
                self.queues[str(measure.id)].put(dict(
                    measure=measure,
                    export_data=export_data,
                    run=run
                ))
            except BaseException as e:
                traceback.print_exc()
                current_app.logger.error('Exception %s: %s' % (type(e), str(e)))
            finally:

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
                    current_app.logger.error('Exception %s: %s' % (type(e), str(e)))
                try:
                    pile.spawn(
                        self.write_measure_output_image,
                        measure=result['measure'],
                        export_data=result['export_data'],
                        run=result['run']
                    )
                except BaseException as e:
                    current_app.logger.error('Exception %s: %s' % (type(e), str(e)))
        return pile

    # def write_measure_output(self, measure: Measure, run: MeasureRun, export_data):
    #
    #     with kernel.app.app_context():
    #         try:
    #
    #             try:
    #                 self.write_export_file(
    #                     export_data=export_data,
    #                     path=self.working_root_directory_absolute_path,
    #                     filename=self.current_data_file_absolute_path(
    #                         measure=measure,
    #                         run=run,
    #                         from_time=self.from_time,
    #                         to_time=self.to_time
    #                     ),
    #                     with_header=True
    #                 )
    #             except BaseException as e:
    #                 current_app.logger.error('Exception creating data-file %s: %s' % (type(e), str(e)))
    #
    #             try:
    #                 self.write_export_figures_to_file(
    #                     visualized_images=self.merged_export_data[fs_friendly_str(measure.name)]['visualized_images'],
    #                     path=self.working_root_directory_absolute_path,
    #                     filename=self.current_image_file_path(
    #                         measure=measure,
    #                         run=run,
    #                         from_time=self.from_time,
    #                         to_time=self.to_time
    #                     )
    #                 )
    #             except BaseException as e:
    #                 traceback.print_exc()
    #                 current_app.logger.error('Exception creating image-files %s: %s' % (type(e), str(e)))
    #
    #             self.emit_state(
    #                 finished=True
    #             )
    #
    #             # db_session.close_session(thread_id=threading.get_ident())
    #         except BaseException as e:
    #             current_app.logger.error('Exception %s: %s' % (type(e), str(e)))

    def write_measure_output_csv(self, measure: Measure, run: MeasureRun, export_data):

        with kernel.app.app_context():
            try:

                self.write_export_file(
                    export_data=export_data,
                    path=self.working_root_directory_absolute_path,
                    filename=self.current_data_file_absolute_path(
                        measure=measure,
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

                current_app.logger.error('Exception %s: %s' % (type(e), str(e)))

    def write_measure_output_image(self, measure: Measure, run: MeasureRun, export_data):

        with kernel.app.app_context():
            try:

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
                current_app.logger.error('Exception creating image-files %s: %s' % (type(e), str(e)))

            # db_session.close_session(thread_id=threading.get_ident())

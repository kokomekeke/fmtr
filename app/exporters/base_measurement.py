import glob
import json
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

    TIMESTAMP_FORMAT_IN_NAMES = "%Y_%m_%d-%H_%M_%S"

    def __init__(
            self, workstation_id,
            equipment: Equipment,
            from_time=None,
            to_time=None,
            to_zip=False,
            generate_images=True,
            generate_only_last=True,
    ):
        self.workstation = db_session.query(Workstation).get(workstation_id)
        self.equipment = equipment

        self.from_time = from_time
        self.to_time = to_time

        self.to_zip = to_zip
        self.generate_images = generate_images
        self.generate_only_last = generate_only_last

        self.measure = None
        self.measure_run = None

        current_app.logger.warning('Setup export ...')
        current_app.logger.info('Workstation: %s' % self.workstation.slug)
        current_app.logger.info('From: %s' % self.from_time)
        current_app.logger.info('To: %s' % self.to_time)
        current_app.logger.info('Generate pictures: %s' % self.generate_images)
        current_app.logger.info('Extension: %s' % self.COMPRESSED_OUTPUT_FORMAT_TYPE)

    @property
    def exported_measure_name(self):
        """
        Fajlnevbe kerulo meres neve: <MERES_NEVE>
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
        Fajlnevbe kerulo meresi ido: <MERES_FUTASI_IDEJE>
        :return: Ures ha nincs futo meres, meresi ideje ha van.ó
        """

        if kernel.app.config['DEBUG']:
            return fs_friendly_str('%s[%s]' % (
                self.measure_run.start_at.strftime(self.TIMESTAMP_FORMAT_IN_NAMES),
                self.measure_run.id
            ) if self.measure is not None else '[-]')
        else:
            return fs_friendly_str(str(self.measure_run.start_at.strftime(
                self.TIMESTAMP_FORMAT_IN_NAMES) if self.measure_run is not None else ''))

    @property
    def filtered_period(self):
        """
        _ETTOL_<KEZDO_DATUM>-_EDDIG<VEG_DATUM>
        :return:
        """
        return fs_friendly_str('%s%s%s%s%s' % (
            self.FROM_SEPARATOR,
            self.from_time.strftime(self.TIMESTAMP_FORMAT_IN_NAMES) if self.from_time is not None else None,
            self.INTERVAL_SEPARATOR,
            self.TO_SEPARATOR,
            self.to_time.strftime(self.TIMESTAMP_FORMAT_IN_NAMES) if self.to_time is not None else None
        ))

    @property
    def unique_export_measure_run_name(self):
        """
        <MERES_NEVE>-<MERES_FUTASI_IDEJE>
        :return:
        """
        return fs_friendly_str('%s%s%s' % (
            self.exported_measure_name,
            self.NAME_SEPARATOR,
            self.exported_measure_time
        ))

    @property
    def unique_export_measure_volume(self):
        """
        <MERES_NEVE>-<MERES_FUTASI_IDEJE>_ETTOL_<KEZDO_DATUM>-_EDDIG<VEG_DATUM>
        :return:
        """
        return fs_friendly_str('%s%s%s' % (
            self.unique_export_measure_run_name,
            self.FILTER_SEPARATOR,
            self.filtered_period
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
    def final_output_file_absolute_path_with_extension(self):
        """
        Kimeneti fajl neve kiterjesztessel
        :return:
        """
        raise NotImplementedError(
            'Exporter should define the compressed file name name to download output with extension.')

    @property
    def export_root_directory_name(self):
        """
        Export konyvtar abszolut utvonal
        :return:
        """
        return os.path.join(kernel.app.config['EXPORT_FOLDER'])

    def download_response(self):
        """
        Download export HTTP response
        Elotte be kell allitani az output_file_path
        :return:
        """
        final_output_path = os.path.join(
            self.export_root_directory_name,
            self.final_output_file_absolute_path_with_extension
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

        os.makedirs(name=self.working_root_directory_absolute_path, exist_ok=True)

        export_data = self.process()

        socket.emit("export_state", dict(
            text_log='[%s] - CSV fájlok generálása' % self.measure_run.measure.name
        ))

        # if False: #self.concat_measures:
        friendly_filename = self.current_data_file_absolute_path

        self.write_export_file(
            export_data=export_data,
            path=self.working_root_directory_absolute_path,
            filename=friendly_filename
        )

        socket.emit("export_state", dict(
            finished=True
        ))

        return export_data

    def export_with_pictures(self, export_path):
        if not os.path.exists(export_path):
            os.makedirs(export_path)

        return self.export(export_path=export_path)

    def write_export_file(self, export_data, path, filename, with_header=True):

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

            print('||||||||||||||||||||||||||||||||||||||||||||||||||||||||')
            print(export_data.keys())
            print(export_data['data_markers'])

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

            app.kernel().app.logger.info('New export "%s" created' % filename)
            socket.emit("export_state", dict(
                text_log='Mérés "%s-%s" exportálva.' % (
                    self.exported_measure_name,
                    self.exported_measure_time
                )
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

        result_query = self.measure_run.results_query

        kernel.app.logger.warning('Export measurement %s ...' % self.equipment.slug)
        socket.emit("export_state", dict(
            text_log='[%s] - adatok lekérése a DB-ről.' % self.measure.name
        ))

        if self.from_time and self.to_time:
            measure_run_results = result_query.filter(
                MeasureResult.created_at >= self.from_time,
                MeasureResult.created_at <= self.to_time
            ).order_by('created_at asc')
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

            if self.generate_images:  # Ha kepet generalunk

                if self.generate_only_last:  # Csak az utolso kepet generaljuk
                    self.generate_image(
                        measure_result=last_measure_run_result,
                        measure=self.measure,
                        equipment=self.equipment,
                        measure_service=measure_service
                    )

                else:  # Minden meresi eredmenyhez generalunk kepet
                    for measure_result in measure_result_list:
                        self.generate_image(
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

    def generate_image(
            self,
            measure_service: MeasureService,
            measure_result: MeasureResult,
            measure: Measure,
            equipment: Equipment
    ):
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

        timestamp = datetime.utcfromtimestamp(measure_result.data['time']) \
            .strftime("-%Y_%m_%d-%H_%M_%S")

        plt.title(measure_service.graph_title(measure=measure,
                                              equipment=equipment,
                                              timestamp=timestamp))

        plt.ylabel(measure_service.vertical_title)
        plt.xlabel(measure_service.horizontal_title)

        measure_service.apply_horizontal_axis(figurine=fig)
        measure_service.apply_vertical_axis(figurine=fig)

        file_name = os.path.join(self.working_root_directory_absolute_path, self.current_image_file_path)
        dpi = kernel.app.config['EXPORT_IMAGE_DPI']
        kernel.app.logger.info('Generated new image from data-frame[%s] to %s (dpi=%s)' % (
            measure_result.id,
            file_name,
            dpi
        ))
        plt.savefig(
            fname=file_name,
            format=self.EXPORT_IMAGE_EXTENSION_TYPE,
            dpi=dpi
        )

    def create_compressed_output_file_from_directory(self):
        """
        Besomagolja az aktualis munka konyvtar tartalmat egy fajlba az export konyvtarban
        :return:
        """

        final_destination = os.path.join(
            self.export_root_directory_name,
            self.final_output_file_absolute_path
        )
        final_destination_with_extension = os.path.join(
            self.export_root_directory_name,
            self.final_output_file_absolute_path_with_extension
        )

        shutil.make_archive(
            root_dir=self.working_root_directory_absolute_path,
            format=self.COMPRESSED_OUTPUT_FORMAT_TYPE,
            base_name=final_destination
        )
        app.kernel().app.logger.warning('Move simple-export to %s' % (final_destination_with_extension))

    def run_in_separated_thread(self):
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
    def final_output_file_absolute_path_with_extension(self):
        return self.get_file_name(
            name=self.unique_export_measure_run_name,
            extension=self.COMPRESSED_OUTPUT_FORMAT_TYPE,
            path=self.export_root_directory_name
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
        self.export_path = self._get_export_path(measure_run=self.measure_run)

        self.export_with_pictures(export_path=self.export_path)

        self.create_compressed_output_file_from_directory()

        return self.final_output_file_absolute_path_with_extension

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
            os.remove(self.final_output_file_absolute_path_with_extension)


class BatchMeasurementExport(BaseMeasurementExport):
    """
    Create an export process to export data items from multiple MeasureRun connected to a similar Measure
    """

    def __init__(
            self, measure_runs, workstation_id,
            equipment: Equipment,
            from_time=None,
            to_time=None,
            to_zip=False,
            generate_images=False
    ):
        super().__init__(
            workstation_id=workstation_id,
            equipment=equipment,
            from_time=from_time,
            to_time=to_time,
            to_zip=to_zip,
            generate_images=generate_images
        )

        self.zip_file_path = None
        # self.batch_mode_folder = fs_friendly_str(batch_mode_folder)

        self.measure_runs = measure_runs

        current_app.logger.warning('Setup batch export for %s ...' % equipment.slug)

        socket.emit("export_state", dict(
            text_log='Kötegelt exportálás kezdése a %s mérésein.' % equipment.name
        ))

    @property
    def current_data_file_absolute_path(self):
        return self.get_file_name(
            name=self.unique_export_measure_volume,
            extension=self.DATA_FILE_TYPE
        )

    @property
    def current_image_file_path(self):
        return self.get_file_name(
            name=self.unique_export_measure_volume,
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
        return self.get_file_name(
            name=self.unique_export_measure_volume,
            path=self.export_root_directory_name
        )

    @property
    def final_output_file_absolute_path_with_extension(self):
        return self.get_file_name(
            name=self.unique_export_measure_volume,
            extension=self.COMPRESSED_OUTPUT_FORMAT_TYPE,
            path=self.export_root_directory_name
        )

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

            self.export_with_pictures(export_path=self.working_root_directory_absolute_path)

        current_app.logger.warning('Finalizing batch-export ...')

        self.create_compressed_output_file_from_directory()

        current_app.logger.warning('Batch export post process done.')

        socket.emit("export_state", dict(
            text_log='Kötegelt export befejezve'
        ))

        return self.final_output_file_absolute_path_with_extension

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


class MergedMeasurementExport(BatchMeasurementExport):

    def __init__(
            self, workstation_id,
            measure_runs,
            equipment: Equipment,
            from_time=None,
            to_time=None,
            generate_images=False
    ):
        super().__init__(
            workstation_id=workstation_id,
            measure_runs=measure_runs,
            equipment=equipment,
            from_time=from_time,
            to_time=to_time,
            generate_images=generate_images
        )

        self.merged_export_data = None

    @property
    def working_root_directory_absolute_path(self):
        return os.path.join(kernel.app.config['EXPORT_FOLDER'], 'merged', '%s_%s_%s' % (
            self.equipment.slug,
            self.from_time,
            self.to_time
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
        # self.export_with_pictures()

        current_app.logger.warning('Begin merged-export ...')
        for current_measure_run in self.measure_runs:
            app.kernel().app.logger.info('Export measure-run[%s] ...' % current_measure_run.id)
            socket.emit("export_state", dict(
                text_log='[%s] - mérés exportálása elindítva' % current_measure_run.measure.name
            ))
            self.measure_run = current_measure_run
            self.measure = db_session.query(Measure).get(current_measure_run.measure_id)
            # self.export_path = self._get_export_path(measure_run=self.measure_run)
            # self.filename = self.current_data_file_name

            self.export_with_pictures(export_path=self.working_root_directory_absolute_path)

        current_app.logger.warning('Finalizing merged-export (%s) ...' % str(len(self.merged_export_data.keys())))

        for measure_key in self.merged_export_data.keys():
            current_app.logger.info('- "%s" exported.' % measure_key)
            self.write_export_file(
                export_data=self.merged_export_data[measure_key],
                path=self.working_root_directory_absolute_path,
                filename=self.current_data_file_absolute_path,
                with_header=False
            )

        self.create_compressed_output_file_from_directory()

        current_app.logger.warning('Merged export post process done.')

        socket.emit("export_state", dict(
            text_log='Összefűzött export befejezve'
        ))

        return self.final_output_file_absolute_path_with_extension

    def export(self, export_path):
        """
        Process data and make exports
        :param from_time: Start time of the export
        :param to_time: End time of the export
        :param to_zip: Generate zipped data
        :return:
        """

        os.makedirs(self.working_root_directory_absolute_path, exist_ok=True)

        export_data = self.process()

        if self.merged_export_data is None:
            self.merged_export_data = dict()
            self.merged_export_data[str(self.measure.id)] = export_data
        else:
            if str(self.measure.id) in self.merged_export_data.keys():
                self.merged_export_data[str(self.measure.id)]['data_markers'] += export_data['data_markers']
                self.merged_export_data[str(self.measure.id)]['data_items'] += export_data['data_items']
            else:
                self.merged_export_data[str(self.measure.id)] = export_data

        socket.emit("export_state", dict(
            text_log='[%s] - %s exportálva' % (
                self.measure.name,
                self.measure_run.start_at
            )
        ))
        socket.emit("export_state", dict(
            finished=True
        ))

        return export_data

    # def export(self, export_path):
    #     """
    #
    #     :param export_path:
    #     :return:
    #     """
    #
    #     export_data = self.process()
    #
    #     socket.emit("export_state", dict(
    #         text_log='[%s] - CSV fájlok generálása' % self.measure_run.measure.name
    #     ))
    #
    #     # if False: #self.concat_measures:
    #     friendly_filename = self.current_data_file_absolute_path
    #     with self._open_file(friendly_filename, mode='a') as file_handler:
    #         self.file_write_header(
    #             file_handler=file_handler,
    #             header_data=export_data['data_header']
    #         )
    #         app.kernel().app.logger.info('%s header line written to %s' % (
    #             len(export_data['data_header']),
    #             friendly_filename
    #         ))
    #
    #         self.file_write_markers(
    #             file_handler=file_handler,
    #             marker_data=export_data['data_markers']
    #         )
    #         app.kernel().app.logger.info('%s markers written to %s' % (
    #             len(export_data['data_markers']),
    #             friendly_filename
    #         ))
    #
    #         self.file_write_body(
    #             file_handler=file_handler,
    #             body_data=export_data['data_items']
    #         )
    #         app.kernel().app.logger.info('%s data-line written to %s' % (
    #             len(export_data['data_items']),
    #             friendly_filename
    #         ))
    #
    #         app.kernel().app.logger.info('New export "%s" created' % friendly_filename)
    #         socket.emit("export_state", dict(
    #             text_log='Mérés "%s-%s" exportálva.' % (
    #                 self.exported_measure_name,
    #                 self.exported_measure_time
    #             )
    #         ))
    #     # else:
    #     #     for item in export_data['data_items']:
    #     #         timestamp = fs_friendly_str(item[0])
    #     #         friendly_filename = self._generate_file_name(timestamp="-" + timestamp, extension='csv')
    #     #         with self._open_file(export_path, friendly_filename) as file_handler:
    #     #             for key in export_data['data_header'].keys():
    #     #                 file_handler.write(
    #     #                     "%s: %s\n" % (
    #     #                         export_data['data_header'][key]['label'],
    #     #                         export_data['data_header'][key]['value']
    #     #                     )
    #     #                 )
    #     #
    #     #             file_handler.write("\n")
    #     #             for marker in export_data['data_markers']:
    #     #                 file_handler.write("%s\n" % ', '.join(marker))
    #     #
    #     #             file_handler.write("\n")
    #     #             file_handler.write("%s\n" % ', '.join(item))
    #     #             app.kernel().app.logger.info('New export "%s" created' % friendly_filename)
    #     #             socket.emit("export_state", dict(
    #     #                 text_log='Mérés "%s-%s" exportálva.' % (
    #     #                     self.exported_measure_name,
    #     #                     self.exported_measure_time
    #     #                 )
    #     #             ))
    #
    #     socket.emit("export_state", dict(
    #         finished=True
    #     ))
    #
    #     return export_data

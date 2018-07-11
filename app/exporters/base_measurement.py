import concurrent
import glob
import io
import os.path
import shutil
import threading
import traceback
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor, ALL_COMPLETED, Future, ProcessPoolExecutor
from datetime import datetime
import time
from mimetypes import MimeTypes
from operator import itemgetter

import eventlet
import multiprocessing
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


class ExporterDataAccessObject(LoggableMixin):
    """
    Export adathozzaferesi objektum.
    """

    def __init__(self, equipment):
        super().__init__()
        self.equipment = equipment

    @property
    def distinguised_name(self) -> str:
        return 'export-dao'

    def fetch_measure_runs(self, from_time: datetime, to_time: datetime, measure_seq: list):
        self.logger.info('query measure-runs equipment=%s from=%s, to=%s, measure_ids=%s ...' % (
            self.equipment.slug,
            from_time,
            to_time,
            measure_seq
        ))
        measure_runs = self.equipment.filter_measure_runs(
            to_time=to_time,
            from_time=from_time,
            measure_seq=measure_seq
        )
        return measure_runs

    def fetch_measures(self, from_time: datetime, to_time: datetime, measure_seq: list):
        self.logger.info('query measures equipment=%s from=%s, to=%s, measure_ids=%s ...' % (
            self.equipment.slug,
            from_time,
            to_time,
            measure_seq
        ))
        measures = self.equipment.filter_measures(
            from_time=from_time,
            to_time=to_time,
            measure_seq=measure_seq
        )
        return measures

    def fetch_measure_runs_by_measure(self, measure, from_time: datetime, to_time: datetime):
        self.logger.info('query measure-runs by measure equipment=%s, measure=%s from=%s, to=%s ...' % (
            self.equipment.slug,
            measure.name,
            from_time,
            to_time
        ))
        measure_runs = measure.get_measure_runs_by_interval(
            from_ts=from_time,
            to_ts=to_time
        )
        return measure_runs

    def fetch_measure_results_by_measure_run(self, measure_run: MeasureRun):
        self.logger.info('query measure-results by measure-run equipment=%s, run=%s ...' % (
            self.equipment.slug,
            measure_run.start_at
        ))
        return measure_run.results_query

    def fetch_measure_by_measure_run(self, measure_run: MeasureRun):
        self.logger.info('query measure by measure-run equipment=%s, run=%s ...' % (
            self.equipment.slug,
            measure_run.start_at
        ))
        return db_session.query(MeasureRun).filter_by(id=measure_run.id).one().measure

    def fetch_measure(self, measure_id):
        return db_session.query(Measure).get(id=measure_id).one()

    def fetch_measure_results_by_measure(self, measure: Measure, from_time: datetime, to_time: datetime):
        self.logger.info('query measure-results equipment=%s from=%s, to=%s, measure=%s ...' % (
            self.equipment.slug,
            from_time,
            to_time,
            measure.name
        ))
        measure_results = measure.get_measure_results_by_interval(
            from_ts=from_time,
            to_ts=to_time
        ).order_by(asc(MeasureResult.created_at))
        return measure_results


class ExportFeedback(LoggableMixin):
    """
    Exportok websocket visszajelzeseit kezelo osztaly
    """

    def __init__(self):
        super().__init__()

    @property
    def distinguised_name(self) -> str:
        return 'export-feedback'

    def emit_state(self, text=None, finished=False):
        """
        Allapot frissites.
        :param text: Naplo uzenet
        :param finished: Indikator leptetes
        :return:
        """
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
        """
        Indikator maximalis lepesinek beallitasa
        :param size_of_volume: Maximum leptek
        :return:
        """
        socket.emit("export_state", dict(
            num_of_runs=size_of_volume
        ))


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
            self.feedback.emit_state(text='Exportálás ...')
            try:

                pile = eventlet.GreenPile(size_or_pool=self.pool)

                self.export(pile=pile)
                # time.sleep(5)
                self.pool.waitall()
                self.finish()
            except BaseException as e:
                self.logger.error(e)
                traceback.print_exc()
                self.feedback.emit_state(text='Szerver oldali kivétel történt export közben.')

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
    """
    Szimpla meresi futas exportalasaert felelos osztaly
    """

    def __init__(self, workstation, equipment, measure_run=None, measure=None, working_directory=None, with_images=True,
                 only_last_image=True,
                 with_header=True):
        super().__init__(
            workstation=workstation,
            equipment=equipment,
            with_images=with_images,
            only_last_image=only_last_image,
            working_directory=os.path.join(kernel.app.config['EXPORT_FOLDER'], 'single',
                                           str(measure_run.id)) if working_directory is None else working_directory,
        )
        self.measure_run = measure_run

        if measure is None:
            self.measure = self.dao.fetch_measure_by_measure_run(measure_run=measure_run)
        else:
            self.measure = measure

        if measure_run is not None:
            self.data_filename = '%s_%s' % (
                self.measure.name,
                datetime.strftime(self.measure_run.start_at, self.TIMESTAMP_FORMAT_IN_NAMES)
            )

            self.image_filename = '%s_%s' % (
                self.measure.name,
                datetime.strftime(self.measure_run.start_at, self.TIMESTAMP_FORMAT_IN_NAMES)
            )
        else:
            self.data_filename = 'dummy'
            self.image_filename = 'dummy'

        self.measure_service = kernel.service(equipment.slug)
        self.with_header = with_header

        self.writer = None

    @property
    def distinguised_name(self) -> str:
        return 'single-exporter'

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

    def write_data_file(self, measure_run: MeasureRun, pile: eventlet.GreenPile):
        with ExportFileWriter(
                working_directory=self.working_directory,
                # relative_path=self.measure_run.id,
                output_filename=self.data_filename,
                mode='w' if self.with_header else 'a'
        ) as writer:
            results = self.dao.fetch_measure_results_by_measure_run(measure_run=measure_run)
            if self.with_header:
                writer.header(
                    workstation=self.workstation,
                    measure=self.measure,
                    measure_run=measure_run,
                    measure_service=self.measure_service,
                    antenna=Antenna()
                )
                for measure_result in results:
                    writer.markers(measure_result=measure_result)

            writer.body(
                measure=self.measure,
                measure_result_list=results,
                measure_service=self.measure_service
            )

    def export(self, pile: eventlet.GreenPile):
        self.export_mesure_run(measure_run=self.measure_run, pile=pile)

    def export_mesure_run(self, measure_run: MeasureRun, pile: eventlet.GreenPile):
        self.write_data_file(measure_run=measure_run, pile=pile)

        if self.with_images and self.only_last_image:
            measure_result = measure_run.last_result
            self.write_image(measure_result=measure_result)
        elif self.with_images and not self.only_last_image:
            for measure_result in measure_run.results:
                self.write_image(measure_result=measure_result)
        else:
            pass


class BatchMeasurementExporter(BaseExporter):
    """
    Kotegelt exportert felelos objektum
    """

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

    @property
    def distinguised_name(self) -> str:
        return 'batch-exporter'

    def get_data_filename(self, measure: Measure, measure_run: MeasureRun):
        if self.concatenate_results:
            return '%s_%s_%s-%s' % (
                self.equipment.slug,
                measure.name,
                datetime.strftime(self.from_time, self.TIMESTAMP_FORMAT_IN_NAMES),
                datetime.strftime(self.to_time, self.TIMESTAMP_FORMAT_IN_NAMES)
            )
        else:
            return '%s_%s_%s' % (
                self.equipment.slug,
                measure.name,
                datetime.strftime(measure_run.start_at, self.TIMESTAMP_FORMAT_IN_NAMES)
            )

    def get_image_filename(self, measure: Measure, measure_run: MeasureRun):
        if self.concatenate_results:
            return '%s_%s_%s-%s' % (
                self.equipment.slug,
                measure.name,
                datetime.strftime(self.from_time, self.TIMESTAMP_FORMAT_IN_NAMES),
                datetime.strftime(self.to_time, self.TIMESTAMP_FORMAT_IN_NAMES)
            )
        else:
            return '%s_%s_%s' % (
                self.equipment.slug,
                measure.name,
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

        with kernel.app.app_context():

            try:
                run_exporter = SingleMeasurementExporter(
                    equipment=self.equipment,
                    workstation=self.workstation,
                    with_images=self.with_images,
                    only_last_image=self.only_last_image,
                    measure_run=measure_run,
                    with_header=first_run
                )

                run_exporter.data_filename = self.get_data_filename(measure_run=measure_run,
                                                                    measure=run_exporter.measure)
                run_exporter.image_filename = self.get_image_filename(measure_run=measure_run,
                                                                      measure=run_exporter.measure)
                run_exporter.working_directory = self.working_directory
                run_exporter.export(pile=pile)
                self.feedback.emit_state(text='[%s:%s] mérés exportálva' % (
                    run_exporter.measure.name,
                    datetime.strftime(measure_run.start_at, self.TIMESTAMP_FORMAT_IN_FEEDBACK),
                ))
                # time.sleep(0.000001)
                self.feedback.emit_state(finished=True)
                db_session.close_session(thread_id=threading.get_ident())
            except BaseException as e:
                self.logger.error(str(e))
                traceback.print_exc()
                self.feedback.emit_state(text='[%s:%s] hiba a mérés exportálásakor' % (
                    self.dao.fetch_measure_by_measure_run(measure_run=measure_run).name,
                    datetime.strftime(measure_run.start_at, self.TIMESTAMP_FORMAT_IN_FEEDBACK),
                ))
            finally:
                # db_session.close_session(thread_id=threading.get_ident())
                pass
                #

    def export(self, pile: eventlet.GreenPile):

        first_run = True
        with kernel.app.app_context():
            if self.concatenate_results:
                for measure_run in self.fetch_measure_runs():
                    pile.spawn(self.parallel_export, measure_run=measure_run, first_run=first_run, pile=pile)
                    if self.concatenate_results:
                        first_run = False
            else:
                index = 0

                # batch_pile = eventlet.GreenPile(size_or_pool=self.pool)

                for measure_run in self.fetch_measure_runs():
                    try:
                        pile.spawn(self.parallel_export, measure_run=measure_run, first_run=first_run, pile=pile)
                        self.logger.warning('[%s] spawned export process %s' % (
                            datetime.strftime(measure_run.start_at, self.TIMESTAMP_FORMAT_IN_FEEDBACK),
                            index
                        ))
                        index += 1

                        if self.concatenate_results:
                            first_run = False

                    except BaseException as e:
                        traceback.print_exc()
                        self.logger.error(str(e))
                        self.feedback.emit_state(text='[%s:%s] hiba a mérés exportálásakor' % (
                            self.dao.fetch_measure_by_measure_run(measure_run=measure_run).name,
                            datetime.strftime(measure_run.start_at, self.TIMESTAMP_FORMAT_IN_FEEDBACK),
                        ))

                # for f in pile.next():
                #     try:
                #
                #         self.logger.warning('[%s] export process %s finished' % (
                #             # measure_run.measure.name,
                #             datetime.strftime(measure_run.start_at, self.TIMESTAMP_FORMAT_IN_FEEDBACK),
                #             f
                #         ))
                #     except BaseException as e:
                #         traceback.print_exc()
                #         self.logger.error(str(e))

                # for f in concurrent.futures.as_completed(fs, timeout=None):
                #     f.result()
                #     # pile.spawn(self.parallel_export, measure_run=measure_run, first_run=first_run, pile=pile)
                #     # self.parallel_export(measure_run=measure_run, first_run=first_run, pile=pile)
                #     self.logger.warning('[%s:%s] future completed' % (
                #         measure_run.measure.name,
                #         datetime.strftime(measure_run.start_at, self.TIMESTAMP_FORMAT_IN_FEEDBACK),
                #     ))


class PartMeasurementExporter(SingleMeasurementExporter):

    def __init__(self, workstation, equipment, measure, from_time, to_time, working_directory, with_images=True,
                 only_last_image=True,
                 with_header=True):
        super().__init__(
            workstation=workstation,
            equipment=equipment,
            measure=measure,
            with_images=with_images,
            only_last_image=only_last_image,
            with_header=with_header,
            working_directory=working_directory
        )
        self.from_ts = from_time
        self.to_ts = to_time

    def export(self, pile: eventlet.GreenPile):
        self.export_measure(self.measure, pile=pile)

    def export_measure(self, measure: Measure, pile: eventlet.GreenPile):
        self.write_data_file_merged(measure=measure, pile=pile)

        # if self.with_images and self.only_last_image:
        #     measure_run = measure.last_run_by_created_at
        #     measure_result = measure_run.last_result
        #     self.write_image(measure_result=measure_result)
        # elif self.with_images and not self.only_last_image:
        #     for measure_result in measure_run.results:
        #         self.write_image(measure_result=measure_result)
        # else:
        #     pass

    def build_report(self, writer, measure_run: MeasureRun, measure: Measure):
        with kernel.app.app_context():
            try:
                results = self.dao.fetch_measure_results_by_measure(
                    measure=measure,
                    from_time=self.from_ts,
                    to_time=self.to_ts
                )

                if self.with_header:
                    writer.header(
                        workstation=self.workstation,
                        measure=measure,
                        measure_run=measure_run,
                        measure_service=self.measure_service,
                        antenna=Antenna()
                    )

                    for measure_result in results:
                        writer.markers(measure_result=measure_result)

                writer.body(
                    measure=measure,
                    measure_result_list=results,
                    measure_service=self.measure_service
                )

                writer.queue.put(ExportFileWriter.STOP_TOKEN)
            except BaseException as e:
                self.logger.error(str(e))
                traceback.print_exc()

    def write_data_file_merged(self, measure: Measure, pile: eventlet.GreenPile):

        merge_pile = eventlet.GreenPile(size_or_pool=self.pool)

        with ExportFileWriter(
                working_directory=self.working_directory,
                # relative_path=self.measure_run.id,
                output_filename=self.data_filename,
                mode='w'
        ) as writer:
            try:
                measure_run = measure.first_run_by_created_at(from_ts=self.from_ts)

                merge_pile.spawn(
                    func=self.build_report,
                    writer=writer,
                    measure=measure,
                    measure_run=measure_run,
                    # results=results
                )
            except BaseException as fwe:
                self.logger.error(str(fwe))
                traceback.print_exc()
            finally:
                try:
                    for t in merge_pile:
                        pass
                except StopIteration as sie:
                    self.logger.info('[%s] measure exporter thread finished', measure.name)
                    self.feedback.emit_state(text='[%s] %s mérés exportálva' % (
                        measure.name,
                        measure.get_measure_runs_by_interval(
                            from_ts=self.from_time,
                            to_ts=self.to_time).count()
                    ))
                    self.feedback.emit_state(finished=True)
                except BaseException as fwe:
                    self.logger.error(str(fwe))
                    traceback.print_exc()


class MergedMeasurementExporter(BaseExporter):
    """
    Osszefuzott exportert felelos osztaly
    """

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
    def distinguised_name(self) -> str:
        return 'merged-exporter'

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
        # self.feedback.emit_number_of_runs(self.dao.fetch_measure_runs(
        #     from_time=self.from_time,
        #     to_time=self.to_time,
        #     measure_seq=self.measure_seq
        # ).count())
        self.feedback.emit_number_of_runs(
            self.dao.fetch_measures(from_time=self.from_time, to_time=self.to_time, measure_seq=None).count())
        super().run()

    # def write_worker(self, run_exporter: PartMeasurementExporter, pile: eventlet.GreenPile):
    #     run_exporter.export(pile=pile)
    #
    #     self.feedback.emit_state(text='[%s] %s mérés-futás exportálva' % (
    #         run_exporter.measure.name,
    #         run_exporter.measure.get_measure_runs_by_interval(from_ts=self.from_time,
    #                                                           to_ts=self.to_time).count()
    #     ))
    #     self.feedback.emit_state(finished=True)

    def parallel_export(self, equipment: Equipment, measure: Measure, pile: eventlet.GreenPile):
        with kernel.app.app_context():

            try:
                run_exporter = PartMeasurementExporter(
                    equipment=equipment,
                    workstation=self.workstation,
                    with_images=self.with_images,
                    only_last_image=self.only_last_image,
                    measure=measure,
                    from_time=self.from_time,
                    to_time=self.to_time,
                    working_directory=self.working_directory
                )
                run_exporter.data_filename = self.get_data_filename(measure=measure)
                run_exporter.image_filename = self.get_image_filename(measure=measure)

                run_exporter.export(pile=pile)

                # self.feedback.emit_state(text='[%s] %s mérés exportálva' % (
                #     run_exporter.measure.name,
                #     run_exporter.measure.get_measure_runs_by_interval(from_ts=self.from_time,
                #                                                       to_ts=self.to_time).count()
                # ))
                # self.feedback.emit_state(finished=True)
                # pile.spawn(
                #     func=self.write_worker,
                #     run_exporter=run_exporter,
                #     pile=pile
                # )
                db_session.close_session(thread_id=threading.get_ident())

                # time.sleep(0.000001)
            except BaseException as e:
                traceback.print_exc()
                self.logger.error(str(e))
                self.feedback.emit_state(text='[%s] hiba a mérés exportálásakor' % (
                    measure.name
                ))

    def export(self, pile: eventlet.GreenPile):
        with kernel.app.app_context():
            equipment = self.equipment
            for measure in self.fetch_measures():
                try:
                    pile.spawn(
                        func=self.parallel_export,
                        equipment=equipment,
                        measure=measure,
                        pile=pile
                    )

                except BaseException as e:
                    traceback.print_exc()
                    self.logger.error(str(e))
                    self.feedback.emit_state(text='[%s] hiba a mérés exportálásakor' % (
                        measure.name
                    ))

    def get_data_filename(self, measure):
        return '%s_%s_%s-%s' % (
            self.equipment.slug,
            measure.name,
            datetime.strftime(self.from_time, self.TIMESTAMP_FORMAT_IN_NAMES),
            datetime.strftime(self.to_time, self.TIMESTAMP_FORMAT_IN_NAMES)
        )

    def get_image_filename(self, measure):
        return '%s_%s_%s-%s' % (
            self.equipment.slug,
            measure.name,
            datetime.strftime(self.from_time, self.TIMESTAMP_FORMAT_IN_NAMES),
            datetime.strftime(self.to_time, self.TIMESTAMP_FORMAT_IN_NAMES)
        )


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
    def distinguised_name(self) -> str:
        return 'compressor'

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
    def distinguised_name(self) -> str:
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
            buffering=100,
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
        # self.fh = self._open_file(self.working_directory, self.output_filename, mode=self.mode)
        self.process.start()
        self.logger.warning('Start writing session of %s' % self.output_filename)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):

        self.queue.put(self.STOP_TOKEN)
        self.logger.warning('End writing session of %s' % self.output_filename)
        self.process.join()

        # self.fh.close()
        # self.fh = None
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
                # time.sleep(0.000001)
                pass
        self.queue.put("\n")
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
                # time.sleep(0.000001)
                pass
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
            try:
                self.logger.info('[%s] export measure-result markers timestamp=%s' % (
                    threading.current_thread().name,
                    measure_result.created_at
                ))
                self.queue.put("%s\n" % ', '.join([
                    str(marker['text']),
                    str(marker['title']),
                    str(marker['label'])
                ]))

            except BaseException as e:
                self.logger.error(str(e))
                traceback.print_exc()
            finally:
                # time.sleep(0.000001)
                pass
        # self.queue.put("\n")

        return self


class ExportImageFileWriter(LoggableMixin):
    """
    Export kepek irasaert felelos objektum
    """
    EXPORT_IMAGE_EXTENSION_TYPE = 'png'

    def __init__(self, working_directory, output_filename, dpi, width, height):
        super().__init__()
        self.working_directory = working_directory
        self.output_filename = output_filename
        self.width = width
        self.height = height
        self.dpi = dpi
        self.plt = None
        self.fig = None
        self.ax = None

    @property
    def distinguised_name(self) -> str:
        return 'image-writer'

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

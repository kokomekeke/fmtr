import os.path
import threading
import eventlet
import time
import traceback
from datetime import datetime

from flask_babel import _


import fmeter
from fmeter.models import MeasureResult, Workstation, Equipment, Antenna
from fmeter.models import MeasureRun, Measure, db_session

from .base import (
    BaseExporter,
    ExportCompressor,
    ExportFileWriter,
    ExportImageFileWriter
)


kernel = fmeter.get_kernel()
socket = fmeter.get_kernel().socketio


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
        print("measure",measure)
        if measure is None:
            self.measure = self.dao.fetch_measure_by_measure_run(measure_run=measure_run)
        else:
            self.measure = measure
        print("self.measure",self.measure)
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
        print("measurerun", measure_run)
        self.measure_service = kernel.service(equipment.slug)
        self.with_header = with_header

        self.writer = None

    @property
    def log_name(self) -> str:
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
                antenna = db_session.query(Antenna).get(measure_run.parameters['antenna'])
                writer.header(
                    workstation=self.workstation,
                    measure=self.measure,
                    measure_run=measure_run,
                    measure_service=self.measure_service,
                    antenna=antenna
                )
                for measure_result in results:
                    writer.markers(measure_result=measure_result, service=self.service)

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
    def __init__(
            self,
            measure_seq: list,
            workstation: Workstation,
            equipment: Equipment,
            from_time=None,
            to_time=None,
            concatenate_results=False,
            with_images=True,
            only_last_image=True,
            filter_to_filename=True,
    ):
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
        self.filter_to_filename = filter_to_filename

    @property
    def log_name(self) -> str:
        return 'batch-exporter'

    def get_data_filename(self, measure: Measure, measure_run: MeasureRun):
        if self.concatenate_results:
            return '%s_%s-%s' % (
                measure.name,
                datetime.strftime(self.from_time, self.TIMESTAMP_FORMAT_IN_NAMES),
                datetime.strftime(self.to_time, self.TIMESTAMP_FORMAT_IN_NAMES)
            )
        else:
            return '%s_%s' % (
                measure.name,
                datetime.strftime(measure_run.start_at, self.TIMESTAMP_FORMAT_IN_NAMES)
            )

    def get_image_filename(self, measure: Measure, measure_run: MeasureRun):
        if self.concatenate_results:
            return '%s_%s-%s' % (
                measure.name,
                datetime.strftime(self.from_time, self.TIMESTAMP_FORMAT_IN_NAMES),
                datetime.strftime(self.to_time, self.TIMESTAMP_FORMAT_IN_NAMES)
            )
        else:
            return '%s_%s' % (
                measure.name,
                datetime.strftime(measure_run.start_at, self.TIMESTAMP_FORMAT_IN_NAMES)
            )

    @property
    def final_output_file(self):
        if self.filter_to_filename:
            return '%s_%s-%s' % (
                self.equipment.slug,
                datetime.strftime(self.from_time, self.TIMESTAMP_FORMAT_IN_NAMES),
                datetime.strftime(self.to_time, self.TIMESTAMP_FORMAT_IN_NAMES)
            )
        else:
            return self.equipment.slug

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
        """
        Batch

        """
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

                self.feedback.emit_state(text=_(
                    "%(m_name)s:%(ts)s measure exported",
                    m_name=run_exporter.measure.name,
                    ts=datetime.strftime(measure_run.start_at, self.TIMESTAMP_FORMAT_IN_FEEDBACK),
                ))

                # time.sleep(0.000001)
                self.feedback.emit_state(finished=True)
                db_session.close_session(thread_id=threading.get_ident())
            except BaseException as e:
                self.logger.error(str(e))
                traceback.print_exc()

                self.feedback.emit_state(text=_(
                    "%(m_name)s:%(ts)s exception during measure export ( %(excp)s )",
                    m_name=self.dao.fetch_measure_by_measure_run(measure_run=measure_run).name,
                    ts=datetime.strftime(measure_run.start_at, self.TIMESTAMP_FORMAT_IN_FEEDBACK),
                    excp=e
                ))

            finally:
                pass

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
                        self.feedback.emit_state(text='[%s:%s] hiba a mérés exportálásakor\n%s' % (
                            self.dao.fetch_measure_by_measure_run(measure_run=measure_run).name,
                            datetime.strftime(measure_run.start_at, self.TIMESTAMP_FORMAT_IN_FEEDBACK),
                            str(e)
                        ))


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

    def build_report(self, writer, measure_run: MeasureRun, measure: Measure, results):
        """

        Args:
            writer:
            measure_run:
            measure:
            results:

        Returns:

        """
        measure_without_antenna_tuple = (4, 5, 9, 66, 6, 59, 60, 67, 99, 106, 33, 1, 8, 2, 51, 68, 36, 85, 7, 3, 10, 84)
        with kernel.app.app_context():
            try:

                # ToDo: megnezni hogy ez csak tandberg export-e. Mert ha igen, akkor a quesry-t ki kel egésziteni azzal, ogy a measures-ből csak a tandberg eq_id-hoz tartozó sorokat vizsgálja

                print(measure.id)

                """
                    Note: az adott measure id-k nem használnak antennát, ezért kikell szűrni őket a megfelelő működés érdekében
                """
                if(measure.id not in measure_without_antenna_tuple):
                    antenna = db_session.query(Antenna).get(measure.configuration['antenna'])
                else:
                    antenna = None

            except BaseException as e:
                self.logger.error(str(e),". Antenna is None")
                traceback.print_exc()
                antenna = 2

            try:

                if self.with_header:

                    writer.header(
                        workstation=self.workstation,
                        measure=measure,
                        measure_run=measure_run,
                        measure_service=self.measure_service,
                        antenna=antenna
                    )

                    for measure_result in results:
                        writer.markers(measure_result=measure_result, service=self.service)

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

                results = self.dao.fetch_measure_results_by_measure(
                    measure=measure,
                    from_time=self.from_ts,
                    to_time=self.to_ts
                )


                merge_pile.spawn(
                    func=self.build_report,
                    writer=writer,
                    measure=measure,
                    measure_run=measure_run,
                    results=results
                )
                time.sleep(0.000001)

            except BaseException as fwe:
                self.logger.error(str(fwe))
                traceback.print_exc()
            finally:
                try:
                    for t in merge_pile:
                        pass

                    self.feedback.emit_state(text='[%s] %s mérés exportálva' % (
                        measure.name,
                        measure.get_measure_runs_by_interval(
                            from_ts=self.from_ts,
                            to_ts=self.to_ts).count()
                    ))
                    self.feedback.emit_state(finished=True)


                except StopIteration as sie:
                    self.logger.info('[%s] measure exporter thread finished', measure.name)
                    self.feedback.emit_state(text='[%s] %s mérés exportálva' % (
                        measure.name,
                        measure.get_measure_runs_by_interval(
                            from_ts=self.from_ts,
                            to_ts=self.to_ts).count()
                    ))
                    self.feedback.emit_state(finished=True)
                except BaseException as fwe:
                    self.logger.error(str(fwe))
                    traceback.print_exc()


class MergedMeasurementExporter(BaseExporter):
    """
    Osszefuzott exportert felelos osztaly
    """
    def __init__(
            self,
            measure_seq: list,
            workstation: Workstation,
            equipment: Equipment,
            from_time=None,
            to_time=None,
            with_images=True,
            only_last_image=True,
            filter_to_filename=True,
    ):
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
        self.filter_to_filename = filter_to_filename

    @property
    def log_name(self) -> str:
        return 'merged-exporter'

    @property
    def final_output_file(self):
        if self.filter_to_filename:
            return '%s_%s-%s' % (
                self.equipment.slug,
                datetime.strftime(self.from_time, self.TIMESTAMP_FORMAT_IN_NAMES),
                datetime.strftime(self.to_time, self.TIMESTAMP_FORMAT_IN_NAMES)
            )
        else:
            return self.equipment.slug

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
        self.feedback.emit_number_of_runs(self.dao.fetch_measures(
            from_time=self.from_time,
            to_time=self.to_time,
            measure_seq=None
        ).count())
        super().run()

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
                print("df",run_exporter.data_filename)
                run_exporter.image_filename = self.get_image_filename(measure=measure)
                print("imgf",run_exporter.image_filename)

                run_exporter.export(pile=pile)

                db_session.close_session(thread_id=threading.get_ident())

            except BaseException as e:
                traceback.print_exc()
                self.logger.error(str(e))
                self.feedback.emit_state(text='[%s] hiba a mérés exportálásakor\n%s' % (
                    measure.name,
                    str(e)
                ))

    def export(self, pile: eventlet.GreenPile):
        """
        This function spawns a green thread for each fecched measure, and exports them parallelly

        Args:
            pile: integer

        Returns:

        """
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
                    self.feedback.emit_state(text='[%s] hiba a mérés exportálásakor\n%s' % (
                        measure.name,
                        str(e)
                    ))

    def get_data_filename(self, measure):
        if self.filter_to_filename:
            return '%s_%s_%s-%s' % (
                self.equipment.slug,
                measure.name,
                datetime.strftime(self.from_time, self.TIMESTAMP_FORMAT_IN_NAMES),
                datetime.strftime(self.to_time, self.TIMESTAMP_FORMAT_IN_NAMES)
            )
        else:
            return '%s_%s' % (
                self.equipment.slug,
                measure.name,
            )

    def get_image_filename(self, measure):
        if self.filter_to_filename:
            return '%s_%s_%s-%s' % (
                self.equipment.slug,
                measure.name,
                datetime.strftime(self.from_time, self.TIMESTAMP_FORMAT_IN_NAMES),
                datetime.strftime(self.to_time, self.TIMESTAMP_FORMAT_IN_NAMES)
            )
        else:
            return '%s_%s' % (
                self.equipment.slug,
                measure.name,
            )

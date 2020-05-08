import logging
import os
import shutil
import sys
import unittest
import zipfile

import datetime
from collections import Counter

from fmeter.exporters.base_measurement import ExportCompressor, ExportFileWriter, ExportImageFileWriter
from fmeter.measurements.base import MeasureService
from fmeter.models import Workstation, Measure, MeasureRun, Equipment, Antenna, MeasureResult

logger = logging.getLogger()
logger.level = logging.DEBUG
stream_handler = logging.StreamHandler(sys.stdout)
logger.addHandler(stream_handler)


class ExportCompressorTestCase(unittest.TestCase):
    # WORKING_DIRECTORY = 'test_working_directory'
    WORKING_DIRECTORY = '../export_tests/test_working_directory_for_compress'
    HOME_DIRECTORY = '../export_tests'
    FILE_A = 'test_file_a.txt'
    FILE_B = 'test_file_b.txt'
    COMPRESSED_FILE_NAME = 'test_compressed'
    COMPRESSED_FILE_NAME_WITH_EXTENSION = 'test_compressed.zip'

    OUTPUT_FILE_NAME = os.path.join(HOME_DIRECTORY, COMPRESSED_FILE_NAME_WITH_EXTENSION)

    def setUp(self):
        os.makedirs(os.path.join(self.WORKING_DIRECTORY), exist_ok=True)

        with open(os.path.join(self.WORKING_DIRECTORY, self.FILE_A), mode='w') as fa:
            fa.write('This is the A test file.')
        with open(os.path.join(self.WORKING_DIRECTORY, self.FILE_B), mode='w') as fb:
            fb.write('This is the B test file.')

    def tearDown(self):
        shutil.rmtree(self.WORKING_DIRECTORY)
        os.remove(self.OUTPUT_FILE_NAME)
        shutil.rmtree(self.HOME_DIRECTORY)

    def test_compress(self):
        compressor = ExportCompressor(
            working_directory=self.HOME_DIRECTORY,
            input_root=self.WORKING_DIRECTORY,
            filename=self.COMPRESSED_FILE_NAME
        )
        compressor.compress()

        self.assertTrue(os.path.exists(self.OUTPUT_FILE_NAME))

        zip = zipfile.ZipFile(self.OUTPUT_FILE_NAME)
        self.assertListEqual([
            './',
            self.FILE_A,
            self.FILE_B
        ], zip.namelist())


class ExportFileWriterTestCase(unittest.TestCase):
    WORKING_DIRECTORY = '../export_tests/test_working_directory_for_write'

    def tearDown(self):
        # shutil.rmtree(self.WORKING_DIRECTORY)
        pass

    def setUp(self):
        self.equipment = Equipment(
            id=2,
            workstation_id=1,
            name='test_equipment',
            slug='test_equipment_slug',
            permissions=[],
            is_working=False,
            ip_addr='127.0.0.1',
            port='5000',
            antennas=[],
            roles=[]
        )
        self.measure = Measure(
            id=3,
            measure_runs=[],
            workstation_id=1,
            equipment_id=2,
            config=u'{}',
            run_time=1000,
            name='test_measurement',
            major=True,
            created_at=datetime.datetime.now(),
            # schedule = relationship("ScheduleMeasure", back_populates="measure")
            equipment=[
                self.equipment
            ],
            schedules=[],
        )
        self.workstation = Workstation(
            id=1,
            name='test_workstation',
            slug='test_workstation_slug',
            latitude='0.0.0',
            longitude='0.0.0',
            measures=[
                self.measure
            ],
            location_name='test_location_name'
        )
        self.measure_run = MeasureRun(
            id=4,
            start_at=datetime.datetime.now(),
            measure_id=3,
            measure=[self.measure],
            results=[]
        )
        self.antenna = Antenna(
            id=5,
            workstation_id=1,
            name='test_antenna',
            k_factor=1.00,
            equipments=[self.equipment],
            workstation=self.workstation
        )
        self.measure_result = MeasureResult(
            id=6,
            measure_run_id=4,
            results='{"amp_k_fact": 0, "result": ["-127.4"], "time": 1529663203.6207087}',
            chart_data='{"amp_k_fact": 0, "begin_time": {"__reduce__": [{"py/type": "datetime.datetime"}, ["B+IGFgwaIgleqQ=="]], "py/object": "datetime.datetime"}, "labels": [], "result": "-127.4", "chart": {"y": -106.5, "x": "2018-06-22 12:26:43"}, "data": [{"y": -69.2, "x": "2018-06-22 12:26:34"}, {"y": -82.8, "x": "2018-06-22 12:26:35"}, {"y": -104.9, "x": "2018-06-22 12:26:36"}, {"y": -108.2, "x": "2018-06-22 12:26:37"}, {"y": -106.9, "x": "2018-06-22 12:26:38"}, {"y": -102.5, "x": "2018-06-22 12:26:39"}, {"y": -95.1, "x": "2018-06-22 12:26:40"}, {"y": -90.6, "x": "2018-06-22 12:26:41"}, {"y": -113.0, "x": "2018-06-22 12:26:42"}, {"y": -106.5, "x": "2018-06-22 12:26:43"}], "time": 1529663203.6207087}',
            serialized_additional_calculation='{}',
            serialized_markers='[{"index": 0, "label": "-69.2 dBuV", "text": "zero", "box": {"offsetX": 0, "width": 119.427734375, "selected": false, "x": 10.185313379043603, "height": 50, "offsetY": 0, "y": 13.843755868544589}, "title": "2018-06-22 12:26:34", "selected": false}, {"index": 1, "label": "-82.8 dBuV", "text": "", "box": {"offsetX": 0, "width": 119.427734375, "selected": false, "x": 21.15932421081419, "height": 34, "offsetY": 0, "y": 40.124319248826275}, "title": "2018-06-22 12:26:35", "selected": false}, {"index": 2, "label": "-104.9 dBuV", "text": "", "box": {"offsetX": 0, "width": 119.427734375, "selected": false, "x": 32.133335042584775, "height": 34, "offsetY": 0, "y": 82.83023474178404}, "title": "2018-06-22 12:26:36", "selected": false}, {"index": 3, "label": "-108.2 dBuV", "text": "", "box": {"offsetX": 0, "width": 119.427734375, "selected": false, "x": 43.10734587435537, "height": 34, "offsetY": 0, "y": 89.20713615023473}, "title": "2018-06-22 12:26:37", "selected": false}, {"index": 4, "label": "-106.9 dBuV", "text": "", "box": {"offsetX": 0, "width": 119.427734375, "selected": false, "x": 54.08135670612596, "height": 34, "offsetY": 0, "y": 86.69502347417841}, "title": "2018-06-22 12:26:38", "selected": false}, {"index": 5, "label": "-102.5 dBuV", "text": "", "box": {"offsetX": 0, "width": 119.427734375, "selected": false, "x": 65.05536753789654, "height": 34, "offsetY": 0, "y": 78.1924882629108}, "title": "2018-06-22 12:26:39", "selected": false}, {"index": 6, "label": "-95.1 dBuV", "text": "", "box": {"offsetX": 0, "width": 119.427734375, "selected": false, "x": 76.02937836966714, "height": 34, "offsetY": 0, "y": 63.892769953051626}, "title": "2018-06-22 12:26:40", "selected": false}, {"index": 7, "label": "-90.6 dBuV", "text": "", "box": {"offsetX": 0, "width": 119.427734375, "selected": false, "x": 87.00338920143771, "height": 34, "offsetY": 0, "y": 55.19699530516431}, "title": "2018-06-22 12:26:41", "selected": true}, {"index": 8, "label": "-113 dBuV", "text": "", "box": {"offsetX": 0, "width": 119.427734375, "selected": false, "x": 97.97740003320831, "height": 34, "offsetY": 0, "y": 98.48262910798121}, "title": "2018-06-22 12:26:42", "selected": false}, {"index": 9, "label": "-106.5 dBuV", "text": "", "box": {"offsetX": 0, "width": 119.427734375, "selected": false, "x": 108.9514108649789, "height": 34, "offsetY": 0, "y": 85.92206572769953}, "title": "2018-06-22 12:26:43", "selected": false}]',
            created_at=datetime.datetime.now()
        )

        class DummyMeasureService(MeasureService):
            equipment_param_keys = [
                'a',
                'b'
            ]
            export_type = 'test_export_type'

            @property
            def horizontal_title(self):
                return 'test_horizontal'

            @property
            def vertical_title(self):
                return 'test_vertical'



        self.service = DummyMeasureService(equipment_entity=self.equipment)

    def test_dry_run(self):
        with ExportFileWriter(
                working_directory=self.WORKING_DIRECTORY,
                output_filename='dry_run.csv'
        ) as writer:
            pass

    def test_header(self):
        filename = 'only_header.csv'

        with ExportFileWriter(
                working_directory=self.WORKING_DIRECTORY,
                output_filename=filename
        ) as writer:
            writer.header(
                workstation=self.workstation,
                measure_service=self.service,
                measure=self.measure,
                measure_run=self.measure_run,
                antenna=self.antenna
            )

        with open(os.path.join(self.WORKING_DIRECTORY, filename), mode='r') as f:
            lines = f.readlines()
            self.assertEquals(len(lines), 7)

    def test_body(self):
        filename = 'only_body.csv'

        with ExportFileWriter(
                working_directory=self.WORKING_DIRECTORY,
                output_filename=filename
        ) as writer:
            writer.body(
                measure_service=self.service,
                measure=self.measure,
                measure_result_list=[self.measure_result]
            )

        with open(os.path.join(self.WORKING_DIRECTORY, filename), mode='r') as f:
            lines = f.readlines()
            self.assertEquals(len(lines), 1)

    def test_markers(self):
        filename = 'only_markers.csv'

        with ExportFileWriter(
                working_directory=self.WORKING_DIRECTORY,
                output_filename=filename
        ) as writer:
            writer.markers(
                measure_result=self.measure_result
            )

        with open(os.path.join(self.WORKING_DIRECTORY, filename), mode='r') as f:
            lines = f.readlines()
            self.assertEquals(len(lines), 11)

    def test_image_markers(self):
        filename = 'image_only_markers.png'

        with ExportImageFileWriter(
                working_directory=self.WORKING_DIRECTORY,
                output_filename=filename,
                dpi=300,
                width=800,
                height=600
        ) as writer:
            writer.markers(
                measure_service=self.service,
                measure_result=self.measure_result
            )

    def test_image_meta(self):
        filename = 'image_only_meta.png'

        with ExportImageFileWriter(
                working_directory=self.WORKING_DIRECTORY,
                output_filename=filename,
                dpi=300,
                width=800,
                height=600
        ) as writer:
            writer.meta(
                measure_service=self.service,
                measure=self.measure,
                measure_result=self.measure_result
            )

    def test_image_graph(self):
        filename = 'image_only_graph.png'

        with ExportImageFileWriter(
                working_directory=self.WORKING_DIRECTORY,
                output_filename=filename,
                dpi=300,
                width=800,
                height=600
        ) as writer:
            writer.plot(
                measure_service=self.service,
                measure_result=self.measure_result
            )

if __name__ == '__main__':
    unittest.main()

import logging
import shutil
import tempfile
import unittest
import os

import sys

import app
from app import KernelRegistry
from app.kernel import Kernel, Server
import zipfile

from app.exporters.base_measurement import ExportCompressor

logger = logging.getLogger()
logger.level = logging.DEBUG
stream_handler = logging.StreamHandler(sys.stdout)
logger.addHandler(stream_handler)

class ExportCompressorTestCase(unittest.TestCase):
    # WORKING_DIRECTORY = 'test_working_directory'
    WORKING_DIRECTORY = '../export_tests/test_working_directory'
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



if __name__ == '__main__':
    unittest.main()

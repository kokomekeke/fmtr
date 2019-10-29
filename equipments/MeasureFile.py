import os
import sqlite3
from uuid import uuid4

FOLDER = '/home/kristofg/fmeter_measures'


def create_empty_measure_file(file_path: str):
    if not os.path.exists(FOLDER):
        os.makedirs(FOLDER)

    connection = sqlite3.connect(file_path)
    cursor = connection.cursor()
    cursor.executescript("""
        BEGIN TRANSACTION;
        CREATE TABLE IF NOT EXISTS `runs` (
            `id`	INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
            `timestamp`	TIMESTAMP NOT NULL,
            `used_parameters`	TEXT
        );
        CREATE TABLE IF NOT EXISTS `results` (
            `id`	INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
            `timestamp`	TIMESTAMP NOT NULL
        );
        CREATE TABLE IF NOT EXISTS `parameters` (
            `key`	TEXT NOT NULL UNIQUE,
            `value`	TEXT,
            PRIMARY KEY(`key`)
        );
        COMMIT;
    """)
    cursor.close()
    connection.close()


class MeasureFile:
    def __init__(self, uuid=None, existing=False):
        """
        Creates a new measure file
        :param uuid: Using the uuid if provided otherwise new will be generated
        :return: MeasureFile instance
        """
        if not existing:
            if uuid is None:
                uuid = uuid4()
            create_empty_measure_file(f"{FOLDER}/{uuid}.fmeter")

        self.uuid = uuid
        self.file_path = f"{FOLDER}/{uuid}.fmeter"

    @staticmethod
    def get(uuid=None):
        return MeasureFile(uuid=uuid, existing=True)

    def __str__(self) -> str:
        return f"<MeasureFile[{self.uuid}]>"

    @property
    def size(self):
        return os.path.getsize(self.file_path)

    def append_run(self):
        pass

    def append_result(self):
        pass

    def get_runs(self, begin=None, end=None):
        raise NotImplementedError

    def get_results(self, begin=None, end=None):
        raise NotImplementedError


if __name__ == '__main__':
    id = uuid4()

    file = MeasureFile(uuid=id)
    print(file.uuid)
    print(file.size)

    file2 = MeasureFile.get(id)

    print(file)
    print(file2)

print('IMPORT EQUIPMENTS.EQUIPMENT_BASE')

import datetime

from flask import current_app
from pyvisa.resources import Resource

import app
from app.exceptions import MeasureException

kernel = app.kernel()


# TODO áthelyezni a kernelhez.



class Equipment:
    resource_manager = None
    instance = None  # type: Resource
    logging_enabled = False

    def __init__(self):
        if Equipment.resource_manager is None:
            Equipment.resource_manager = kernel.service('rm')

    def config(self, parameters):

        pass

    def set_measure_schedule(self, sch_star, sch_typ):
        self.sch_star = sch_star
        self.sch_typ = sch_typ

    def measure(self, parameters):
        pass

    def write_instance(self, command):
        if self.logging_enabled:
            with open('logs/equipment_calls_' + datetime.date.today().strftime('%Y_%m_%d') + '.log', 'a') as log:
                log.write(str(dict(
                    equipment=self.__class__.__name__,
                    date=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    command=command,
                    environment=app.kernel().environment
                )) + "\n")
            log.close()
        self.instance.write(command)

    def read_instance(self):
        result = self.instance.read()
        if self.logging_enabled:
            with open('logs/equipment_calls_' + datetime.date.today().strftime('%Y_%m_%d') + '.log', 'a') as log:
                log.write(str(dict(
                    equipment=self.__class__.__name__,
                    date=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),

                    environment=app.kernel().environment,
                    result=str(result)
                )) + "\n")
            log.close()
        return result

    def query_instance(self, command):
        result = self.instance.query(command)
        if self.logging_enabled:
            with open('logs/equipment_calls_' + datetime.date.today().strftime('%Y_%m_%d') + '.log', 'a') as log:
                log.write(str(dict(
                    equipment=self.__class__.__name__,
                    date=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    command=command,
                    environment=app.kernel().environment,
                    result=str(result)
                )) + "\n")
            log.close()
        return result

    def enable_logging(self):
        self.logging_enabled = True

    def disable_logging(self):
        self.logging_enabled = False

    def check_parameters(self, required_keys, parameters):
        # Validation should be done on the given parameters
        # to make sure all the needed values are given
        missing_keys = []
        for key in required_keys:
            if key not in parameters:
                missing_keys.append(key)

        if len(missing_keys):
            raise MeasureException(message=('ERROR: Key(s) "%s" are missing in parameters list' % ', '.join(missing_keys)))

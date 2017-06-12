# import argparse
# import json
import sys
import visa
from pyvisa.resources import Resource
import datetime
import app

kernel = app.kernel()


class Equipment:
    resource_manager = visa.ResourceManager('@ni') if kernel.environment == 'production' else None
    instance = None  # type: Resource
    logging_enabled = False

    def config(self, parameters):
        pass

    def measure(self, parameters):
        pass

    def write_instance(self, command):
        if self.logging_enabled:
            with open('logs/equipment_calls_'+datetime.date.today().strftime('%Y_%m_%d')+'.log', 'a') as log:
                log.write(str(dict(
                    equipment=self.__class__.__name__,
                    date=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    command=command,
                    environment=app.kernel().environment
                )) + "\n")
            log.close()
        self.instance.write(command)

    def query_instance(self, command):
        result = self.instance.query(command)
        if self.logging_enabled:
            with open('logs/equipment_calls_'+datetime.date.today().strftime('%Y_%m_%d')+'.log', 'a') as log:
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
            print('ERROR: Key(s) "%s" are missing in parameters list' % ', '.join(missing_keys))
            sys.exit(1)

    """
    def get_parameters(required_keys):
        # Configuring possible arguments for the command
        # command: python json_parameters_example.py "{\"start_f\": 10000, \"stop_f\": 12000, \"rbw_f\": 500, \"vbw_f\": 10, \"det_f\": \"RMS\", \"avg_f\": 5, \"no_val_f\": 22, \"interval\": 1500, \"period\": 10, \"tracemode_f\": \"AVG\"}"
        parser = argparse.ArgumentParser()
        parser.add_argument('parameters', help='Input parameters in JSON format')
    
        # Parsing args
        args = parser.parse_args()
    
        # Extracting "parameters" argument from the given command
        # parametersAsString is a string that contains JSON value
        parametersAsString = args.parameters
    
        # Parsing parametersAsString which will result in a dictionary
        try:
            parameters = json.loads(parametersAsString)
        except ValueError:
            print("ERROR: Invalid JSON format!")
            sys.exit(1)
    
        # Validation should be done on the given parameters
        # to make sure all the needed values are given
        missing_keys = []
        for key in required_keys:
            if key not in parameters:
                missing_keys.append(key)
    
        if len(missing_keys):
            print('ERROR: Key(s) "%s" are missing in parameters list' % ', '.join(missing_keys))
            sys.exit(1)
    
        return parameters
    """
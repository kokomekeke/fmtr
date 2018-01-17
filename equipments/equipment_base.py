import visa
#import eth_gpib_thread
from pyvisa.resources import Resource
import datetime
import app
from app.exceptions import MeasureException
import eth_gpib
import logging
kernel = app.kernel()


class Equipment:
    logging.getLogger('app').info('now in eq')
    #resource_manager = visa.ResourceManager('@ni') if kernel.environment == 'production' else None #original

    #resource_manager = eth_gpib3.ResourceManager('@ni','10.0.2.4','1234') if kernel.environment == 'production' else None #own visa gpib
    #resource_manager = eth_gpib.ResourceManager('@py') if kernel.environment == 'production' else None #own visa gpib
    #eth_gpib.ResourceManager.gpib_virtual_pipe(self=1,ip_address='10.0.2.4',port='1234')
    #eth_gpib.ResourceManager.gpib_virtual_pipe(self=1, ip_address='10.0.2.4', port='1234') #provide for the gpib-eth adapter the pipe
<<<<<<< HEAD

    resource_manager = visa.ResourceManager('@sim') if kernel.environment == 'production' else None  # own visa gpib

=======
    resource_manager = visa.ResourceManager('@sim') if kernel.environment == 'production' else None  # own visa gpib
>>>>>>> develop_gabor
    #resource_manager = visa.ResourceManager('@sim') if kernel.environment == 'production' else None  # own visa gpib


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
    def read_instance(self):
        result = self.instance.read()
        if self.logging_enabled:
            with open('logs/equipment_calls_'+datetime.date.today().strftime('%Y_%m_%d')+'.log', 'a') as log:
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
            raise MeasureException('ERROR: Key(s) "%s" are missing in parameters list' % ', '.join(missing_keys))

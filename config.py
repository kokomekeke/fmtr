print('IMPORT CONFIG')


import logging
import os

class Config(object):
    # TODO: csak szemeteli a logot, milyen infromciótartalma van?
    # print('NORMAL CONFIG')
    SECRET_KEY = 'XMLZODSHE8N6NFOZDPZA2HULWSIYJU45K6N4ZO9M'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WORKSTATION_ID = 1
    WTF_CSRF_ENABLED = False
    MEASUREMENTS = [
        'narda',
        'occupancy_hp',
        'field_strength_hp',
        'field_strength_esmb',
        'field_strength_esmb_fft',
        'frequency_ek_fft',
        'field_strength_ek',
        'fft_frequency_corr',
        'esmb_fft_frequency_corr',
        'gps_request',
        'urh_band_measure_hp',
        'sat_tandberg',
        'duodem',
        'test_equipment',
        'narda_test'
    ]
    VISA_BACKEND = '@py'
    SOCKET_HOST = '0.0.0.0'
    LOGGING_LEVEL = logging.INFO
    ETH_GPIB_HOST = '10.0.2.4'
    ETH_GPIB_PORT = '1234'
    RESOURCE_MANAGER = 'eth_gpib.ResourceManager'

    NO_IPYTHON = True
    NO_BPYTHON = True
    NO_PTIPYTHON = True
    NO_PTPYTHON = True


class DevelopmentConfig(Config):
    SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter_dev'
    SQLALCHEMY_POOL_SIZE = 80
    SQLALCHEMY_POOL_TIMEOUT = 60
    SQLALCHEMY_MAX_OVERFLOW = 80
    DEBUG = True
    LOGGING_LEVEL = logging.DEBUG
    VISA_BACKEND = os.path.join('equipments','fmeter.yaml@sim')
    RESOURCE_MANAGER = 'visa.ResourceManager'

class StagingConfig(Config):
    SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter_dev'
    SQLALCHEMY_POOL_SIZE = 80
    SQLALCHEMY_POOL_TIMEOUT = 60
    SQLALCHEMY_MAX_OVERFLOW = 80
    DEBUG = False
    RESOURCE_MANAGER = 'visa.ResourceManager'
    VISA_BACKEND = os.path.join('equipments','fmeter.yaml@sim')

class DeploymentConfig(Config):
    SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter_dev'
    SQLALCHEMY_POOL_SIZE = 80
    SQLALCHEMY_POOL_TIMEOUT = 60
    SQLALCHEMY_MAX_OVERFLOW = 80
    DEBUG = False
    RESOURCE_MANAGER = 'visa.ResourceManager'
    VISA_BACKEND = os.path.join('equipments','@py')
	
class ProductionConfig(Config):
    SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter'
    SQLALCHEMY_POOL_SIZE = 80
    SQLALCHEMY_POOL_TIMEOUT = 60
    SQLALCHEMY_MAX_OVERFLOW = 80
    DEBUG = False
    RESOURCE_MANAGER = 'eth_gpib.ResourceManager'
    VISA_BACKEND = os.path.join('equipments','@py')

# Issue #224 teszt konfig
class DynamicDatabaseConfig(Config):
    SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter'
    SQLALCHEMY_POOL_SIZE = 80
    SQLALCHEMY_POOL_TIMEOUT = 60
    SQLALCHEMY_MAX_OVERFLOW = 80
    DEVELOPMENT = True
    DEBUG = True

    @staticmethod
    def apply(app, database_name):
        app.config.update(SQLALCHEMY_DATABASE_URI='postgresql://fmeter:qwe123@localhost/' + database_name)
        app.logger.warning('FMeter configuration changed to database %s' % database_name)
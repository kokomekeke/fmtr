print('IMPORT CONFIG')

import logging
import os


class Config(object):
    # TODO: csak szemeteli a logot, milyen infromciótartalma van?
    # print('NORMAL CONFIG')
    SECRET_KEY = 'XMLZODSHE8N6NFOZDPZA2HULWSIYJU45K6N4ZO9M'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_POOL_SIZE = 100
    SQLALCHEMY_POOL_TIMEOUT = 100
    SQLALCHEMY_MAX_OVERFLOW = 100

    WORKSTATION_ID = 1
    WTF_CSRF_ENABLED = False
    MEASUREMENTS = [
        'narda',
        'occupancy_hp',
        'field_strength_hp',
        'field_strength_esmb',
        'field_strength_esmb_fft',
        'esmb_fft_frequency_corr',
        'field_strength_ek',
        'frequency_ek_fft',
        'fft_frequency_corr',
        'gps_request',
        'urh_band_measure_hp',
        'urh_band_measure_hp_tandberg',
        'sat_tandberg',
        'duodem',
        'miki_selector',
        'adam_relay',
        'esmb_urh',
        'antenna_rotator',
        'urh_demodulation'
    ]
    VISA_BACKEND = '@py'
    SOCKET_HOST = '0.0.0.0'
    LOGGING_LEVEL = logging.INFO
    ETH_GPIB_HOST = '10.0.2.4'
    ETH_GPIB_PORT = '1234'
    RESOURCE_MANAGER = 'eth_gpib'

    NO_IPYTHON = True
    NO_BPYTHON = True
    NO_PTIPYTHON = True
    NO_PTPYTHON = True

    EXPORT_FOLDER = 'exports'
    LOG_FOLDER = 'logs'

    SHOW_ALL_MEASUREMENT = False
    SIMULATE_MODBUS = False


class DevelopmentConfig(Config):
    SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter_dev'
    # SQLALCHEMY_POOL_SIZE = 100
    # SQLALCHEMY_POOL_TIMEOUT = 100
    # SQLALCHEMY_MAX_OVERFLOW = 100
    DEBUG = True
    LOGGING_LEVEL = logging.DEBUG
    VISA_BACKEND = '%s@sim' % os.path.join('equipments', 'fmeter.yaml')
    RESOURCE_MANAGER = 'visa'
    SHOW_ALL_MEASUREMENT = True
    SIMULATE_MODBUS = False


class StagingConfig(Config):
    SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter_dev'
    # SQLALCHEMY_POOL_SIZE = 100
    # SQLALCHEMY_POOL_TIMEOUT = 100
    # SQLALCHEMY_MAX_OVERFLOW = 100
    DEBUG = False
    RESOURCE_MANAGER = 'visa'
    VISA_BACKEND = '%s@sim' % os.path.join('equipments', 'fmeter.yaml')
    SHOW_ALL_MEASUREMENT = True
    SIMULATE_MODBUS = True


class DeploymentConfig(Config):
    SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter_dev'
    # SQLALCHEMY_POOL_SIZE = 80
    # SQLALCHEMY_POOL_TIMEOUT = 60
    # SQLALCHEMY_MAX_OVERFLOW = 80
    DEBUG = False
    RESOURCE_MANAGER = 'visa'
    VISA_BACKEND = '@py'


class ProductionConfig(Config):
    SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter'
    # SQLALCHEMY_POOL_SIZE = 80
    # SQLALCHEMY_POOL_TIMEOUT = 60
    # SQLALCHEMY_MAX_OVERFLOW = 80
    DEBUG = False
    RESOURCE_MANAGER = 'eth_gpib'
    VISA_BACKEND = '@py'

# # Issue #224 teszt konfig
# class DynamicDatabaseConfig(Config):
#     SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter'
#     SQLALCHEMY_POOL_SIZE = 80
#     SQLALCHEMY_POOL_TIMEOUT = 60
#     SQLALCHEMY_MAX_OVERFLOW = 80
#     DEVELOPMENT = True
#     DEBUG = True
#
#     @staticmethod
#     def apply(app, database_name):
#         app.config.update(SQLALCHEMY_DATABASE_URI='postgresql://fmeter:qwe123@localhost/' + database_name)
#         app.logger.warning('FMeter configuration changed to database %s' % database_name)

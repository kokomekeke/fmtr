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
        'duodem'
    ]
    VISA_BACKEND = '@py'


class ProdConfig(Config):
    # TODO: csak szemeteli a logot, milyen infromciótartalma van?
    # print('PRODCONFIG')
    SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter_dev'
    SQLALCHEMY_POOL_SIZE = 80
    SQLALCHEMY_POOL_TIMEOUT = 60
    SQLALCHEMY_MAX_OVERFLOW = 80
    DEBUG = False


class DevConfig(Config):
    # TODO: csak szemeteli a logot, milyen infromciótartalma van?
    # print('DEVCONFIG')
    SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter_dev'
    SQLALCHEMY_POOL_SIZE = 80
    SQLALCHEMY_POOL_TIMEOUT = 60
    SQLALCHEMY_MAX_OVERFLOW = 80
    DEBUG = False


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
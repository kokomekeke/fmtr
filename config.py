class Config(object):
    print('NORMAL CONFIG')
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
        'gps_request'
    ]



class ProdConfig(Config):
    SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter'
    SQLALCHEMY_POOL_SIZE = 80
    SQLALCHEMY_POOL_TIMEOUT = 60
    SQLALCHEMY_MAX_OVERFLOW = 80
    DEBUG = False


class DevConfig(Config):
    print('DEVCONFIG')
    # SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://fmeter:qwe123@192.168.2.104/fmeter'
    SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter'
    # SQLALCHEMY_DATABASE_URI = 'sqlite:///../db/fmeter_dev.db'
    SQLALCHEMY_POOL_SIZE = 80
    SQLALCHEMY_POOL_TIMEOUT = 60
    SQLALCHEMY_MAX_OVERFLOW = 80
    DEBUG = False




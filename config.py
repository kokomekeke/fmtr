class Config(object):
    SECRET_KEY = 'XMLZODSHE8N6NFOZDPZA2HULWSIYJU45K6N4ZO9M'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WORKSTATION_ID = 1
    WTF_CSRF_ENABLED = False


class ProdConfig(Config):
    SQLALCHEMY_DATABASE_URI = 'sqlite:///../db/fmeter_prod.db'
    DEBUG = False


class DevConfig(Config):
    SQLALCHEMY_DATABASE_URI = 'sqlite:///../db/fmeter_dev.db'
    DEBUG = None

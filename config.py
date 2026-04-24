import logging
import os
import serial.tools.list_ports


class Config(object):
    NAME = "DEFAULT"

    SECRET_KEY = "XMLZODSHE8N6NFOZDPZA2HULWSIYJU45K6N4ZO9MA"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_POOL_SIZE = 800
    SQLALCHEMY_POOL_TIMEOUT = 5
    SQLALCHEMY_MAX_OVERFLOW = 10
    SQLALCHEMY_POOL_RECYCLE = 10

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
        # 'urh_band_measure_hp_tandberg',
        'sat_tandberg',
        'duodem',
        # 'miki_selector',
        'agilent_selector',
        'adam_relay',
        'esmb_urh',
        'antenna_rotator',
        # 'urh_demodulation',
    ]

    LOGGING_LEVEL = logging.WARNING

    VISA_BACKEND = '@py'
    SOCKET_HOST = '0.0.0.0'
    PORT = 5000
    STORAGE_HOST = ['10.0.2.3', '10.0.2.3', '172.17.11.18']  # first elem not used due our id ordering
    ETH_GPIB2_HOST = '10.0.1.5'  # sarga eth-gpib interfesz, ezen van a HP a fahazban
    ETH_GPIB2_RESOURCES = [2, 3]  # from the point of status request, put here the eq id
    ETH_GPIB1_HOST = '10.0.1.8'  # sarga eth-gpib interfesz, ezen van az FFT a fahazban
    ETH_GPIB2_PORT = '1234'
    ETH_GPIB1_PORT = '1234'
    ETH_GPIB1_RESOURCES = [6, 8]  # from the point of status request, put here the eq id
    com_ports = serial.tools.list_ports.comports()

    usb_i = 0
    USB_ADAPTERS = []
    USB_GPIB_PORT1 = 'ASRL/dev/ttyUSB0'  # set by default
    USB_GPIB_PORT2 = 'ASRL/dev/ttyUSB1'  # set by default

    # FIXME: Ez most mi egy konfig fájlba, de tényleg....
    for port, desc, hwid in sorted(com_ports):

        if ('USB' in str(port)) :
            port_usb1=port
            USB_GPIB_PORT = ('ASRL'+str(port))  # get usb-gpib port from os
            print('CURR USB1 available:'+str(port)+str(usb_i))
            USB_ADAPTERS.append(USB_GPIB_PORT)
            usb_i+=1

    try:
        USB_GPIB_PORT1 = USB_ADAPTERS[0]
        USB_GPIB_PORT2 = USB_ADAPTERS[1]
    except:
        USB_GPIB_PORT1 = 'ASRL/dev/ttyUSB0'  # set by default
        USB_GPIB_PORT2 = 'ASRL/dev/ttyUSB1'  # set by default

    print('CURR avail com ports:'+str(len(com_ports)))


    RESOURCE_MANAGER = 'eth_gpib'

    NO_IPYTHON = True
    NO_BPYTHON = True
    NO_PTIPYTHON = True
    NO_PTPYTHON = True

    # Lokális konyvtár ahová az exportok kerülnek.
    EXPORT_FOLDER = 'exports'
    # Lokális könyvtár ahova a logok kerülnek.
    LOG_FOLDER = 'logs'

    # Minden indítás előtt törli a logs könyvtárat, ha igaz
    LOGGING_SINGLE_SHOT = False

    SHOW_ALL_MEASUREMENT = False
    SIMULATE_MODBUS = False
    SIMULATE_TIBBO = False

    # Hangjelzések kiadása, ha igaz
    ALERTS = True

    # Export fajl DPI
    EXPORT_IMAGE_DPI = 100
    # Export kepeinek felbontasa
    EXPORT_RESOUTION_WIDTH = 1600
    EXPORT_RESOUTION_HEIGHT = 1200

    # Ha igaz, akkor az export letoltese utan toroljuk a letrehozott fajlokat a szerveren
    CLEANUP_AFTER_EXPORT = True

    # Megmondja az export soran az adatbzais olvasasra hasznalt pool maximalis meretet
    EXPORT_POOL_SIZE = 3

    # Debug mod
    DEBUG = False

    # Flag az utemezo ki/bekapcsolasara
    DISABLE_SCHEDULER = False

    # Flag az meres ki/bekapcsolasara
    DISABLE_MEASURE = False

    # Flag a ui ki/bekapcsolasara
    DISABLE_UI_EDIT = False

    DISABLE_DB_REPLICATION = False
    DISABLE_DB_CLEANUP = False

    DISABLE_IS_WORKING = False

    # <DbCleanupService>
    FMETER_CLEANUP_SERVICE_POOL_SIZE = 1
    FMETER_CLEANUP_SERVICE_CHECK_INTERVAL = 45

    # <SystemClock>
    FMETER_SYSTEM_CLOCK_REFRESH_INTERVAL = 30

    # Meresi sor torlodast meghatarozo kuszobe
    MEASURE_QUEUE_OVERFLOW = 20

    # FIXME: Egyes funkciók duplikálva indulnak el
    USE_RELOADER = False

    BABEL_DEFAULT_LOCALE = 'hu'


class DevelopmentConfig(Config):
    NAME = "DEVELOPMENT"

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

    # Hangjelzések kiadása, ha igaz
    ALERTS = False

    # Debug mod
    DEBUG = True

    BABEL_DEFAULT_LOCALE = 'en'


class StagingConfig(Config):
    NAME = "STAGING"

    SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter_dev'
    # SQLALCHEMY_POOL_SIZE = 100
    # SQLALCHEMY_POOL_TIMEOUT = 100
    # SQLALCHEMY_MAX_OVERFLOW = 100
    LOGGING_LEVEL = logging.DEBUG
    RESOURCE_MANAGER = 'visa'
    VISA_BACKEND = '%s@sim' % os.path.join('equipments', 'fmeter.yaml')
    SHOW_ALL_MEASUREMENT = True
    SIMULATE_MODBUS = True
    SIMULATE_TIBBO = True

    # Hangjelzések kiadása, ha igaz
    ALERTS = False

    # Debug mod
    DEBUG = True


class DeploymentConfig(Config):
    NAME = "DEPLOYMENT"

    SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter_dev'
    # SQLALCHEMY_POOL_SIZE = 80
    # SQLALCHEMY_POOL_TIMEOUT = 60
    # SQLALCHEMY_MAX_OVERFLOW = 80
    DEBUG = False
    RESOURCE_MANAGER = 'eth_gpib'
    VISA_BACKEND = '@py'

    # RAID HDD mnt konyvtár ahová az exportok kerülnek.
    EXPORT_FOLDER = '/mnt/Data/fmeter_exports'
    # RAID HDD mnt könyvtár ahova a logok kerülnek.
    LOG_FOLDER = '/mnt/Data/fmeter_logs'
    LOGGING_LEVEL = logging.WARNING

    # Hangjelzések kiadása, ha igaz
    ALERTS = True


class ProductionConfig(Config):
    NAME = "PRODUCTION"

    SQLALCHEMY_DATABASE_URI = 'postgresql://fmeter:qwe123@localhost/fmeter'
    # SQLALCHEMY_POOL_SIZE = 80
    # SQLALCHEMY_POOL_TIMEOUT = 60
    # SQLALCHEMY_MAX_OVERFLOW = 80
    DEBUG = False
    RESOURCE_MANAGER = 'eth_gpib'
    VISA_BACKEND = '@py'

    # RAID HDD mnt konyvtár ahová az exportok kerülnek.
    EXPORT_FOLDER = '/mnt/Data/fmeter_exports'
    # RAID HDD mnt könyvtár ahova a logok kerülnek.
    LOG_FOLDER = '/mnt/Data/fmeter_logs'
    LOGGING_LEVEL = logging.WARNING

    # Hangjelzések kiadása, ha igaz
    ALERTS = True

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
    import serial.tools.list_ports
    import os

    # =========================
    # ETH GPIB KONFIG
    # =========================

    ETH_GPIB2_HOST = '10.0.1.5'  # HP / switch / antenna rendszer (faház)
    ETH_GPIB1_HOST = '10.0.1.8'  # FFT / mérőrendszer (faház)

    ETH_GPIB1_PORT = '1234'
    ETH_GPIB2_PORT = '1234'

    ETH_GPIB2_RESOURCES = [2, 3]
    ETH_GPIB1_RESOURCES = [6, 8]

    # =========================
    # USB GPIB / SERIAL DETECTION
    # =========================

    PROLOGIX_PORT = None
    SERIAL_PORTS = []

    PROLOGIX_VID_PID = "0403:6001"  # FTDI -> Prologix GPIB-USB
    PROLIFIC_VID_PID = "0557:2008"  # PL2303 -> RS232 (nem GPIB)

    com_ports = list(serial.tools.list_ports.comports())

    # =========================
    # DEVICE CLASSIFICATION
    # =========================

    for port, desc, hwid in com_ports:
        hwid_str = str(hwid)

        # --- PROLOGIX (GPIB BRIDGE) ---
        if PROLOGIX_VID_PID in hwid_str or "Prologix" in hwid_str:
            PROLOGIX_PORT = port
            print(f"[GPIB] Prologix found: {port}")

        # --- GENERIC SERIAL (RS232 / OTHER) ---
        else:
            SERIAL_PORTS.append(port)
            print(f"[SERIAL] device found: {port}")

    # =========================
    # BUILD VISA RESOURCE NAMES
    # =========================

    def to_visa(port: str) -> str:
        return f"ASRL{port}::INSTR"

    # Prologix MUST exist for GPIB system
    if PROLOGIX_PORT is None:
        raise RuntimeError("No Prologix GPIB-USB controller found!")

    USB_GPIB_PORT1 = to_visa(PROLOGIX_PORT)

    # =========================
    # OPTIONAL SECOND DEVICE LOGIC
    # =========================
    # NINCS implicit USB_GPIB_PORT2!!!
    # csak akkor definiáljuk, ha ténylegesen kell

    USB_GPIB_PORT2 = None
    if len(SERIAL_PORTS) > 0:
        USB_GPIB_PORT2 = to_visa(SERIAL_PORTS[0])

    # =========================
    # FALLBACK DEBUG INFO
    # =========================

    print("==== USB SUMMARY ====")
    print(f"Prologix (GPIB bridge): {USB_GPIB_PORT1}")
    print(f"Other serial devices: {len(SERIAL_PORTS)}")
    print(f"Total com ports: {len(com_ports)}")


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

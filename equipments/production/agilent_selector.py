from equipments.equipment_base import *
import time
import serial
from threading import BoundedSemaphore
from fmeter.label_map import TypeLabelMap
lock_agilent = BoundedSemaphore()

# MEASUREMENT_SLUG = 'agilent_selector'
# MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'
#
# kernel = fmeter.get_kernel()
# measure = kernel.service(MEASUREMENT_SLUG)  # type: MeasureServiceAgilent
# labels = TypeLabelMap(MEASUREMENT_SLUG)


@kernel.service_decorator('agilent_selector_eq')
class EquipmentAgilentSELECTOR(Equipment):

    def __init__(self) -> None:
        super().__init__()
        self.serial_instance = None

    def _open_serial(self, port):
        if self.serial_instance is None or not self.serial_instance.is_open:
            self.serial_instance = serial.Serial(
                port=port,
                baudrate=9600,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=2
            )

    def _close_serial(self):
        if self.serial_instance and self.serial_instance.is_open:
            self.serial_instance.close()

    def _write(self, command):
        self.serial_instance.write((command + '\n').encode('ascii'))
        time.sleep(0.1)

    def _read(self):
        return self.serial_instance.readline().decode('ascii').strip()

    def _query(self, command):
        self._write(command)
        return self._read()

    def config(self, parameters):
        lock_agilent.acquire()

        port = self.resolve_serial_address_platform_independent(
            parameters['serial_addr_f']
        )

        self._open_serial(port)

        # Reset
        self._write('*RST')
        time.sleep(1)
        self._write('*CLS')
        time.sleep(0.5)

        self._write('ROUT:OPEN:ALL')
        time.sleep(0.5)

        ant = parameters['ant_addr_first_f']
        mid = parameters['mid_addr_first_f']
        recv = parameters['inst_addr_first_f']

        # lánc: ANT → MID → RECV
        self._write(f'ROUT:CLOS (@{ant})')
        time.sleep(0.3)
        self._write(f'ROUT:CLOS (@{mid})')
        time.sleep(0.3)
        self._write(f'ROUT:CLOS (@{recv})')
        time.sleep(0.3)

        status = self._query(f'ROUT:CLOS? (@{ant})')

        self.logger.info(f'ANT {ant} MID {mid} RECV {recv} STATUS {status}')

    def measure(self, parameters):

        self.check_parameters([
            'interval',
            'period',
            'ant_addr_first_f',
            'mid_addr_first_f',
            'inst_addr_first_f',
            'serial_addr_f'
        ], parameters)

        port = self.resolve_serial_address_platform_independent(
            parameters['serial_addr_f']
        )

        ant = str(parameters['ant_addr_first_f'])
        mid = str(parameters['mid_addr_first_f'])
        recv = str(parameters['inst_addr_first_f'])

        interval = int(parameters['interval'])
        period = int(parameters['period'])

        self._open_serial(port)

        for _ in range(int(interval / period)):
            start_time = time.time()

            try:
                ant_status = self._query(f'ROUT:CLOS? (@{ant})')
                mid_status = self._query(f'ROUT:CLOS? (@{mid})')
                recv_status = self._query(f'ROUT:CLOS? (@{recv})')

                result = ant  # fő mérési dimenzió

            except Exception as e:
                self.logger.error(str(e))
                result = '0'

            yield dict(
                time=start_time,
                result=result,
                ant_channel=ant,
                mid_channel=mid,
                inst_channel=recv
            )

            time.sleep(max(0, period))

        self._write('ROUT:OPEN:ALL')
        self._close_serial()
        lock_agilent.release()

    def release_agilent(self):
        try:
            self._write('ROUT:OPEN:ALL')
            self._close_serial()
        finally:
            lock_agilent.release()
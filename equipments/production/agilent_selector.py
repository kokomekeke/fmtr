from equipments.equipment_base import *
import time
import serial
from threading import BoundedSemaphore

lock_agilent = BoundedSemaphore()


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
            self.logger.info('[%s] Serial port opened: %s' % (fmeter.get_kernel().environment, port))

    def _close_serial(self):
        if self.serial_instance and self.serial_instance.is_open:
            self.serial_instance.close()
            self.logger.info('[%s] Serial port closed' % fmeter.get_kernel().environment)

    def _write(self, command):
        cmd = (command + '\n').encode('ascii')
        self.serial_instance.write(cmd)
        self.logger.debug('[%s] Serial write: %s' % (fmeter.get_kernel().environment, command))

    def _read(self):
        response = self.serial_instance.readline().decode('ascii').strip()
        self.logger.debug('[%s] Serial read: %s' % (fmeter.get_kernel().environment, response))
        return response

    def _query(self, command):
        self._write(command)
        return self._read()

    def config(self, parameters):
        lock_agilent.acquire()
        self.logger.info('[%s] Agilent config: %s' % (fmeter.get_kernel().environment, parameters))

        port = self.resolve_serial_address_platform_independent(
            parameters['serial_addr_f']
        )

        self._open_serial(port)

        # Reset műszer
        self._write('*RST')
        time.sleep(1)
        self._write('*CLS')
        time.sleep(0.5)

        # Csatorna konfiguráció
        channel = str(parameters['channel_f'])
        self._write('CONF:VOLT:DC (@%s)' % channel)
        time.sleep(0.5)

        self.logger.info('[%s] Agilent configured on channel %s' % (
            fmeter.get_kernel().environment, channel))

    def measure(self, parameters):
        self.check_parameters([
            'interval',
            'period',
            'channel_f',
            'serial_addr_f'
        ], parameters)

        port = self.resolve_serial_address_platform_independent(
            parameters['serial_addr_f']
        )
        channel = str(parameters['channel_f'])
        interval = int(parameters['interval'])
        period = int(parameters['period'])

        self._open_serial(port)

        for x in range(0, int(interval / period)):
            start_time = time.time()

            try:
                result = self._query('MEAS:VOLT:DC? (@%s)' % channel)
                self.logger.debug('[%s] Agilent measurement: %s' % (
                    fmeter.get_kernel().environment, result))
            except Exception as e:
                self.logger.error('[%s] Agilent read error: %s' % (
                    fmeter.get_kernel().environment, str(e)))
                result = '0'

            yield dict(time=start_time, result=result)

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

        self._close_serial()
        lock_agilent.release()
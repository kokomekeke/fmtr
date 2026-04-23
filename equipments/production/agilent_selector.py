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
            self.logger.info('[%s] Serial port opened: %s' % (
                fmeter.get_kernel().environment, port))

    def _close_serial(self):
        if self.serial_instance and self.serial_instance.is_open:
            self.serial_instance.close()
            self.logger.info('[%s] Serial port closed' % (
                fmeter.get_kernel().environment))

    def _write(self, command):
        cmd = (command + '\n').encode('ascii')
        self.serial_instance.write(cmd)
        self.logger.debug('[%s] Serial write: %s' % (
            fmeter.get_kernel().environment, command))
        time.sleep(0.1)

    def _read(self):
        response = self.serial_instance.readline().decode('ascii').strip()
        self.logger.debug('[%s] Serial read: %s' % (
            fmeter.get_kernel().environment, response))
        return response

    def _query(self, command):
        self._write(command)
        return self._read()

    def config(self, parameters):
        lock_agilent.acquire()
        self.logger.info('[%s] Agilent config started: %s' % (
            fmeter.get_kernel().environment, parameters))

        port = self.resolve_serial_address_platform_independent(
            parameters['serial_addr_f']
        )

        self._open_serial(port)

        # Reset és clear
        self._write('*RST')
        time.sleep(1)
        self._write('*CLS')
        time.sleep(0.5)

        # Összes kapcsoló nyitása
        self._write('ROUT:OPEN:ALL')
        time.sleep(0.5)

        # Első szint - antenna kiválasztás
        ant_channel = str(parameters['ant_addr_first_f'])  # pl. '111'
        self._write('ROUT:CLOS (@%s)' % ant_channel)
        time.sleep(0.5)

        # Második szint - műszer kiválasztás
        inst_channel = str(parameters['inst_addr_first_f'])  # pl. '311'
        self._write('ROUT:CLOS (@%s)' % inst_channel)
        time.sleep(0.5)

        # Ellenőrzés
        status = self._query('ROUT:CLOS? (@%s)' % ant_channel)
        self.logger.info('[%s] Agilent channel[%s] status: %s' % (
            fmeter.get_kernel().environment, ant_channel, status))

        self.logger.info('[%s] Agilent connected antenna[%s] to instrument[%s]' % (
            fmeter.get_kernel().environment, ant_channel, inst_channel))

    def measure(self, parameters):
        self.check_parameters([
            'interval',
            'period',
            'ant_addr_first_f',
            'inst_addr_first_f',
            'serial_addr_f'
        ], parameters)

        port = self.resolve_serial_address_platform_independent(
            parameters['serial_addr_f']
        )
        ant_channel = str(parameters['ant_addr_first_f'])
        inst_channel = str(parameters['inst_addr_first_f'])
        interval = int(parameters['interval'])
        period = int(parameters['period'])

        self._open_serial(port)

        for x in range(0, int(interval / period)):
            start_time = time.time()

            try:
                # Kapcsoló állapot lekérdezése
                ant_status = self._query('ROUT:CLOS? (@%s)' % ant_channel)
                inst_status = self._query('ROUT:CLOS? (@%s)' % inst_channel)

                self.logger.debug('[%s] Agilent status ant[%s]=%s inst[%s]=%s' % (
                    fmeter.get_kernel().environment,
                    ant_channel, ant_status,
                    inst_channel, inst_status
                ))

                result = ant_channel

            except Exception as e:
                self.logger.error('[%s] Agilent read error: %s' % (
                    fmeter.get_kernel().environment, str(e)))
                result = '0'

            yield dict(
                time=start_time,
                result=result,
                ant_channel=ant_channel,
                inst_channel=inst_channel
            )

            end_time = time.time()
            sl = period - (end_time - start_time)
            if sl > 0:
                time.sleep(sl)

        # Mérés végén kapcsolók nyitása
        self._write('ROUT:OPEN:ALL')
        self._close_serial()
        lock_agilent.release()

    def release_agilent(self):
        try:
            self._write('ROUT:OPEN:ALL')
            self._close_serial()
        except Exception as e:
            self.logger.error('[%s] Agilent release error: %s' % (
                fmeter.get_kernel().environment, str(e)))
        finally:
            lock_agilent.release()
            self.logger.info('[%s] Agilent lock released' % (
                fmeter.get_kernel().environment))
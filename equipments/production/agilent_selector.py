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

ANT_TO_MID_MAP = {
    '111': '311', '112': '311', '113': '311', '114': '311',
    '121': '312', '122': '312', '123': '312', '124': '312',
    '211': '313', '212': '313', '213': '313', '214': '313',
    '221': '314', '222': '314', '223': '314', '224': '314'
}

@kernel.service_decorator('agilent_selector_eq')
class EquipmentAgilentSELECTOR(Equipment):

    def __init__(self) -> None:
        super().__init__()
        self.serial_instance = None
        self.lock_acquired = False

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
        # print('ANTENNASELECTOR')
        # lock_agilent.acquire()
        # self.lock_acquired = True

        try:

            visa_addr = parameters['serial_addr_f']

            port = visa_addr.replace('ASRL', '').replace('::INSTR', '')
            # print('port', port)

                # port = self.resolve_serial_address_platform_independent(
                #     parameters['serial_addr_f']
                # )
            self._open_serial(port)

                # TODO: ezek biztos kellenek?
                # self._write('*RST')
                # time.sleep(1)
                # self._write('*CLS')
                # time.sleep(0.5)

                # TODO: ez szükséges?
                # self._write('ROUT:OPEN:ALL')
                # time.sleep(0.5)

            ant = str(parameters['ant_addr_first_f'])
            mid = ANT_TO_MID_MAP.get(ant, '311')  # ← automatikusan számítva
            recv = str(parameters['inst_addr_first_f'])

                # 2. Csak a szükséges út zárása - egy csatorna MUX-onként
            self._write(f'ROUT:CLOS (@{ant})')  # ← első szint: 1 antenna
            time.sleep(0.4)
            self._write(f'ROUT:CLOS (@{mid})')  # ← köztes szint: 1 összekötés
            time.sleep(0.4)
            self._write(f'ROUT:CLOS (@{recv})')  # ← második szint: 1 vevő
            time.sleep(0.4)


                # 3. Ellenőrzés
            ant_status = self._query(f'ROUT:CLOS? (@{ant})')
            mid_status = self._query(f'ROUT:CLOS? (@{mid})')
            recv_status = self._query(f'ROUT:CLOS? (@{recv})')

            # print('antenna statuszok: ', ant_status, mid_status, recv_status)

            self.logger.info(
                f'ANT {ant}={ant_status} '
                f'MID {mid}={mid_status} '
                f'RECV {recv}={recv_status}'
            )

                # Ha bármelyik nem zárult be → hiba
            if ant_status != '1' or mid_status != '1' or recv_status != '1':
                raise Exception(
                    f'Kapcsoló hiba! '
                    f'ANT={ant_status} '
                       f'MID={mid_status} '
                    f'RECV={recv_status}'
                )
        finally:
            # lock_agilent.release()
            print('alock1feloldva')


    def measure(self, parameters):
        lock_agilent.acquire()
        self.lock_acquired = True
        try:

            # print('ANTENNA SZELEKTOR: ', parameters)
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
                    result = ant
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

                # Pontosabb időzítés
                end_time = time.time()
                sl = period - (end_time - start_time)
                if sl > 0:
                    time.sleep(sl)

            # self._write('ROUT:OPEN:ALL')
            self._close_serial()
        finally:
            # lock_agilent.release()
            print('agilent lock released')

    def release_agilent(self):
        if self.lock_acquired:
            try:
                self._close_serial()
            finally:
                lock_agilent.release()
                self.lock_acquired = False
                print("agilent lock released")
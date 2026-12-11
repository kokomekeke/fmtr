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

    def _resolve_port(self, visa_addr):
        """
        Egyszerű string-alapú port feloldás.
        Pl.: 'ASRL/dev/ttyUSB0::INSTR' -> '/dev/ttyUSB0'
             'ASRL1::INSTR'            -> '1'
        """
        return visa_addr.replace('ASRL', '').replace('::INSTR', '')

    def _open_serial(self, port):
        if self.serial_instance is not None and self.serial_instance.is_open:
            if self.serial_instance.port != port:
                self.serial_instance.close()
                self.serial_instance = None
        if self.serial_instance is None:
            self.serial_instance = serial.Serial(
                port=port,
                baudrate=9600,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=2,
                xonxoff=False,
                rtscts=True,
                dsrdtr=False
            )

    def _close_serial(self):
        if self.serial_instance and self.serial_instance.is_open:
            self.serial_instance.close()

    def _write(self, command):
        self.logger.warning(f"SERIAL TX: {command!r}")
        self.serial_instance.write((command + '\n').encode('ascii'))
        self.serial_instance.flush()
        time.sleep(0.1)

    def _read(self):
        raw = self.serial_instance.readline()
        self.logger.warning(f"SERIAL RX RAW: {raw!r}")
        return raw.decode('ascii', errors='replace').strip()

    def _query(self, command):
        self.logger.warning(f"SERIAL QUERY: {command!r}")
        self._write(command)
        response = self._read()
        self.logger.warning(f"SERIAL RESPONSE: {response!r}")
        return response

    def config(self, parameters):
        try:
            visa_addr = parameters['serial_addr_f']
            port = self._resolve_port(visa_addr)

            self._open_serial(port)
            self.logger.warning(
                f"SERIAL OPEN: port={port}, "
                f"baud={self.serial_instance.baudrate}, "
                f"xonxoff={self.serial_instance.xonxoff}, "
                f"rtscts={self.serial_instance.rtscts}, "
                f"dsrdtr={self.serial_instance.dsrdtr}"
            )

            idn = self._query('*IDN?')
            self.logger.warning(f'*** IDN RESULT: {idn!r} ***')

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
            # The 34970A latches its relay state, so closing the serial link
            # after switching is safe. Close it here so the port handle is not
            # leaked: dependent measurements (duodem, esmb_urh, urh_band_*) build
            # a fresh EquipmentAgilentSELECTOR per run and call config() without
            # ever reaching a real release, which would otherwise keep the serial
            # port open and cause "port busy" on the next open.
            self._close_serial()

    def measure(self, parameters):
        lock_agilent.acquire()
        self.lock_acquired = True
        try:
            self.check_parameters([
                'interval',
                'period',
                'ant_addr_first_f',
                'mid_addr_first_f',
                'inst_addr_first_f',
                'serial_addr_f'
            ], parameters)

            port = self._resolve_port(parameters['serial_addr_f'])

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
            # Release the semaphore acquired at the top of measure(). Previously
            # this release was commented out and, for the standalone
            # agilent_selector measurement, release_agilent() was never called
            # from anywhere -- so the BoundedSemaphore stayed at 0 and the next
            # measurement blocked forever on lock_agilent.acquire().
            self.release_agilent()

    def release_agilent(self):
        if self.lock_acquired:
            try:
                self._close_serial()
            finally:
                lock_agilent.release()
                self.lock_acquired = False

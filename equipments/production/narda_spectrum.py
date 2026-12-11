"""
Reusable Narda spectrum-analyzer acquisition module.

This replaces the Agilent/HP GPIB spectrum analyzer that the ``*_hp`` equipment
drivers used to drive directly. Those drivers now delegate their spectrum
sweeps to this module instead of talking to the Agilent. The Agilent SCPI code
is kept in each driver but is no longer executed (guarded by their
``USE_NARDA`` flag), per request.

Protocol: identical to the existing ``EquipmentNarda`` (``narda_eq``) driver,
i.e. VISA with the Narda remote command set (``SPECTRUM_CONFIG``,
``SPECTRUM_AVG_CONFIG``, ``SPECTRUM?`` / ``SPECTRUM_DETECTOR?``,
``SWEEP_STATE?``).

------------------------------------------------------------------------------
UNIT / LEVEL MAPPING  --  VERIFY AND CALIBRATE ON REAL HARDWARE
------------------------------------------------------------------------------
The legacy OBW maths in the urh_band_measure_hp(_tandberg) drivers are tuned to
the Agilent's raw trace scale, where (see their calculate_obw):

    dBuV = raw + 120      dBm = raw + 13      (so dBuV = dBm + 107, 50 Ohm)

The field_strength_hp / occupancy_hp drivers consume plain dBm traces
(``AUNITS DBM``).

The Narda returns its spectrum values in its configured unit (assumed dBuV,
matching how the standalone Narda measurement adds +107 to the reference
level). The offsets below convert the Narda native value to the scale each
consumer expects. If the Narda is configured to report a different unit, adjust
these two constants in ONE place rather than touching every driver.
"""

from equipments.equipment_base import Equipment

try:
    import visa
    _VISA_ERROR = visa.VisaIOError
except Exception:  # pragma: no cover - visa backend may be absent in some envs
    visa = None

    class _VISA_ERROR(Exception):
        pass


class NardaSpectrumAnalyzer(Equipment):
    """Single-sweep Narda spectrum acquisition used by the *_hp drivers."""

    # Narda native unit (assumed dBuV) -> consumer scales. CALIBRATE ON HW.
    NATIVE_TO_DBM_OFFSET = -107.0        # dBuV -> dBm (50 Ohm)
    NATIVE_TO_OBW_RAW_OFFSET = -120.0    # dBuV -> Agilent raw OBW scale (raw+120=dBuV)

    FILL_VALUE_DBM = -120.0              # used to pad a short/failed trace

    def __init__(self, address=None, **kwargs):
        kwargs.setdefault('name', 'narda_spectrum')
        super().__init__(**kwargs)
        self.address = address
        self.last_sweep_time = 1.0

    # -- connection ---------------------------------------------------------

    @staticmethod
    def resolve_address(parameters):
        """
        Figure out how to reach the Narda. The *_hp measurement forms were made
        for the Agilent (gpib_addr_f), so the Narda address must be provided as
        'narda_addr_f' or 'ip_addr_f'. Raising here (instead of silently using
        the GPIB address) makes a missing Narda address obvious.
        """
        for key in ('narda_addr_f', 'ip_addr_f', 'narda_visa_addr_f'):
            value = parameters.get(key)
            if value:
                return str(value)
        # Fall back to the configured 'narda' equipment's stored VISA address,
        # so the *_hp measurement forms (which only carry the Agilent
        # gpib_addr_f) do not need a new Narda-address field.
        try:
            from fmeter.models import db_session, Equipment
            narda_eq = db_session.query(Equipment).filter_by(slug='narda').one_or_none()
            if narda_eq is not None and narda_eq.visa_addr:
                return str(narda_eq.visa_addr)
        except Exception:
            pass
        return None

    def _open(self, parameters):
        if self.address is None:
            self.address = self.resolve_address(parameters)
        if not self.address:
            from fmeter.exceptions import MeasureException
            raise MeasureException(
                message="Narda address missing: add 'narda_addr_f' (or "
                        "'ip_addr_f') to the measurement parameters so the "
                        "Narda spectrum analyzer can be reached."
            )
        if self.instance is None:
            self.instance = self.resource_manager.open_resource(
                self.address,
                write_termination=';',
                read_termination=';'
            )
        return self.instance

    def close(self):
        try:
            if self.instance is not None:
                self.instance.close()
        except Exception as ex:  # closing must never break the measurement
            self.logger.warning(f"Narda spectrum close failed: {ex}")
        finally:
            self.instance = None

    # -- configuration ------------------------------------------------------

    def configure(self, parameters):
        """
        Map the *_hp band parameters onto the Narda SPECTRUM_CONFIG command and
        block until the sweep engine is ready (mirrors EquipmentNarda.config).
        """
        self.check_parameters(['start_f', 'stop_f', 'rbw_f', 'ref_level_f'], parameters)

        start_freq = float(parameters['start_f'])
        stop_freq = float(parameters['stop_f'])
        span = stop_freq - start_freq
        center = start_freq + (span / 2.0)

        rbw = str(parameters['rbw_f'])
        reference_level = str(parameters['ref_level_f'])

        # The *_hp forms express VBW as a VBW/RBW ratio (rbw_vbw_f); -1 == auto.
        vbw_ratio = float(parameters.get('rbw_vbw_f', -1))
        if vbw_ratio == -1:
            vbw_mode = 'OFF'
            vbw = rbw
        else:
            vbw_mode = 'ON'
            vbw = str(float(parameters['rbw_f']) * vbw_ratio)

        self._open(parameters)

        try:
            sc_parameters = f"{center},{span},{rbw},{vbw_mode},{vbw},{reference_level}"
            sc_response = self.query_instance(f"SPECTRUM_CONFIG {sc_parameters}")
            self.logger.info(f"Narda 'SPECTRUM_CONFIG' response: {sc_response}")
        except _VISA_ERROR:
            self.logger.error("Narda timeout during 'SPECTRUM_CONFIG', aborting config!")
            return

        # Averaging: the *_hp forms carry an averaging count (avg_number_f).
        avg_number = parameters.get('avg_number_f')
        if avg_number is not None:
            try:
                avg_mode = 'ON' if int(avg_number) > 0 else 'OFF'
                avg_count = str(max(int(avg_number), 1))
                sac = self.query_instance(f"SPECTRUM_AVG_CONFIG {avg_mode},{avg_count},0")
                self.logger.info(f"Narda 'SPECTRUM_AVG_CONFIG' response: {sac}")
            except _VISA_ERROR:
                self.logger.error("Narda timeout during 'SPECTRUM_AVG_CONFIG'.")

        # Block until the sweep engine reports ready (bounded).
        swe_stat = 0
        max_query = 1000
        while swe_stat == 0 and max_query > 0:
            try:
                stat = self.query_instance('SWEEP_STATE?')
                swe_stat = int(stat.strip('\r\n\t')[0])
            except (_VISA_ERROR, ValueError, IndexError):
                break
            max_query -= 1

    # -- acquisition --------------------------------------------------------

    def _read_native_trace(self, parameters, points):
        """Request one sweep and return the Narda native (dBuV) float values."""
        self._open(parameters)

        detector = str(parameters.get('det_f', 'OFF'))
        tracemode = str(parameters.get('tracemode_f', 'CLRW'))

        if detector == 'OFF':
            query_command = f"SPECTRUM? {tracemode}"
        else:
            query_command = f"SPECTRUM_DETECTOR? 1,{tracemode},1,{detector},{points}"

        results = self.query_instance(query_command)
        chunks = results.split("\r")
        if len(chunks) < 4:
            from fmeter.exceptions import MeasureException
            raise MeasureException(message="No result from Narda")

        # Keep the sweep time for the caller's yield payload.
        try:
            sweep = self.query_instance("SWEEP_STATE?").split(',')
            self.last_sweep_time = float(sweep[1])
        except (_VISA_ERROR, IndexError, ValueError):
            self.last_sweep_time = 1.0

        raw_values = chunks[3].rstrip(',').strip("\r\n\t").split(',')
        native = []
        for raw in raw_values:
            try:
                native.append(float(raw))
            except ValueError:
                continue
        return native

    def _to_csv(self, values, points):
        """Pad/truncate to exactly `points` and join as a CSV string."""
        if points is not None:
            if len(values) < points:
                values = values + [self.FILL_VALUE_DBM] * (points - len(values))
            else:
                values = values[:points]
        return ",".join(str(v) for v in values)

    def read_trace_dbm_csv(self, parameters, points=None):
        """Spectrum trace as a CSV string in dBm (field_strength_hp/occupancy_hp)."""
        native = self._read_native_trace(parameters, points)
        dbm = [v + self.NATIVE_TO_DBM_OFFSET for v in native]
        return self._to_csv(dbm, points)

    def read_trace_obw_csv(self, parameters, points=None):
        """
        Spectrum trace as a CSV string on the Agilent raw OBW scale expected by
        urh_band_measure_hp(_tandberg).calculate_obw (raw+120 == dBuV).
        """
        native = self._read_native_trace(parameters, points)
        raw = [v + self.NATIVE_TO_OBW_RAW_OFFSET for v in native]
        return self._to_csv(raw, points)

from .narda import MeasureServiceNarda
from .gps_request import MeasureServiceGPSRequest
from .adam_relay import MeasureServiceAdamRELAY
from .antenna_rotator import MeasureServiceAntennaROTATOR
from .duodem import MeasureServiceDuodem
from .sat_tandberg import MeasureServiceSATTandberg
from .esmb_urh import MeasureServiceEsmbURH
from .field_strength_esmb import MeasureServiceFieldStrengthESMB
from .esmb_fft_frequency_corr import MeasureServiceESMBFFTfrequencycorrection
from .field_strength_esmb_fft import MeasureServiceFieldStrengthESMBFFT
from .field_strength_esmb import MeasureServiceFieldStrengthESMB
from .field_strength_ek import MeasureServiceFieldStrengthEK
from .field_strength_ek import MeasureServiceFieldStrengthEK
from .frequency_ek_fft import MeasureServiceFrequencyEKFFT
from .fft_frequency_corr import MeasureServiceFFTfrequencycorrection
from .esmb_urh import MeasureServiceEsmbURH
from .urh_demoduation import MeasureServiceURHDemodulation
from .adam_relay import MeasureServiceAdamRELAY
from .miki_selector import MeasureServiceMikiSELECTOR
from .urh_band_measure_hp import MeasureURHBandMeasureServiceHP
from .occupancy_hp import MeasureServiceOccupancyHP
from .sat_tandberg import MeasureServiceSATTandberg
from .urh_band_measure_hp_tandberg import MeasureURHBandMeasureServiceHPTandberg
from .field_strength_ek import MeasureServiceFieldStrengthEK
from .frequency_ek_fft import MeasureServiceFrequencyEKFFT
from .field_strength_hp import MeasureServiceFieldStrengthHP
from .field_strength_esmb import MeasureServiceFieldStrengthESMB
from .field_strength_esmb_fft import MeasureServiceFieldStrengthESMBFFT

measurement_class_list = [
    MeasureServiceNarda,
    MeasureServiceGPSRequest,
    MeasureServiceAdamRELAY,
    MeasureServiceAntennaROTATOR,
    MeasureServiceDuodem,
    MeasureServiceSATTandberg,
    MeasureServiceEsmbURH,
    MeasureServiceFieldStrengthESMB,
    MeasureServiceESMBFFTfrequencycorrection,
    MeasureServiceFieldStrengthESMBFFT,
    MeasureServiceFieldStrengthESMB,
    MeasureServiceFieldStrengthEK,
    MeasureServiceFieldStrengthEK,
    MeasureServiceFrequencyEKFFT,
    MeasureServiceFFTfrequencycorrection,
    MeasureServiceEsmbURH,
    MeasureServiceURHDemodulation,
    MeasureServiceAdamRELAY,
    MeasureServiceMikiSELECTOR,
    MeasureURHBandMeasureServiceHP,
    MeasureServiceOccupancyHP,
    MeasureServiceSATTandberg,
    MeasureURHBandMeasureServiceHPTandberg,
    MeasureServiceFieldStrengthEK,
    MeasureServiceFrequencyEKFFT,
    MeasureServiceFieldStrengthHP,
    MeasureServiceFieldStrengthESMB,
    MeasureServiceFieldStrengthESMBFFT
]

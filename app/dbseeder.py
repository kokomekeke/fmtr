from flask import current_app

from app.kernel import Kernel
from flask_sqlalchemy import SQLAlchemy
import logging
logging.basicConfig(format='%(asctime)s %(message)s', datefmt='%m/%d/%Y %I:%M:%S %p')

from sqlalchemy.schema import DropTable
from sqlalchemy.ext.compiler import compiles

@compiles(DropTable, "postgresql")
def _compile_drop_table(element, compiler, **kwargs):
    print("compile droptable")
    return compiler.visit_drop_table(element) + " CASCADE"

class DbSeeder(Kernel):
    # TODO: csak szemeteli a logot, milyen infromciótartalma van?
    # print("dbseeder class")
    def run(self, environment, workstation):
        current_app.logger.info("dbseeder running")
        self.kernel_registry.set_current_kernel(self)
        super().run(environment)
        self.seed()

    def seed(self):
        print("seeding the dabase,why not migrating")
        from app.models import Workstation, Equipment, Antenna, GlobalVar, User, Mixer
        db = self.service('db')  # type: SQLAlchemy

        db.drop_all()

        db.create_all()

        ws_tarnok = Workstation()
        ws_tarnok.name = 'TARNOK'
        ws_tarnok.slug = 'tarnok'
        ws_tarnok.latitude = '49.4234234'
        ws_tarnok.longitude = '37.3423'
        db.session.add(ws_tarnok)
        db.session.commit()

        user_sagax = User()
        user_sagax.name = 'Sagax'
        user_sagax.id=1
        db.session.add(user_sagax)
        db.session.commit()

        ant_rohde = Antenna()
        ant_rohde.name = 'Rohde & Schwarz HFH2-Z1'
        ant_rohde.k_factor = 20.9
        ant_rohde.workstation = ws_tarnok
        db.session.add(ant_rohde)
        db.session.commit()

        ant_noant = Antenna()
        ant_noant.name = 'No antenna at input'
        ant_noant.k_factor = 0
        ant_noant.workstation = ws_tarnok
        db.session.add(ant_noant)
        db.session.commit()

        esmb_fft_mixer = GlobalVar()
        esmb_fft_mixer.name = 'GENERAL MIXER'
        esmb_fft_mixer.k_factor = 0
        esmb_fft_mixer.workstation = ws_tarnok
        db.session.add(esmb_fft_mixer)
        db.session.commit()

        glob_freq_error = GlobalVar()
        glob_freq_error.name = 'Frekvencia error'
        glob_freq_error.k_factor = 20
        glob_freq_error.workstation = ws_tarnok
        db.session.add(glob_freq_error)
        db.session.commit()

        db.create_all() #TODO ez minek ide? van ilyen a 32 sorban is...

        eq_narda = Equipment()
        eq_narda.workstation_id = ws_tarnok.id
        eq_narda.slug = 'narda'
        eq_narda.name = 'NRA-3000 Sávfoglaltság vizsgálat'
        eq_narda.ip_addr = '10.0.1.7'
        eq_narda.port = '55555'
        eq_narda.antennas.append(ant_rohde)
        eq_narda.antennas.append(ant_noant)
        db.session.add(eq_narda)
        db.session.commit()

        eq_occu_hp = Equipment()
        eq_occu_hp.workstation_id = ws_tarnok.id
        eq_occu_hp.slug = 'occupancy_hp'
        eq_occu_hp.name = 'HP-8591E Sávfoglaltság vizsgálat'
        eq_occu_hp.ip_addr = '18'
        eq_occu_hp.port = None
        eq_occu_hp.antennas.append(ant_rohde)
        eq_occu_hp.antennas.append(ant_noant)
        db.session.add(eq_occu_hp)
        db.session.commit()

        eq_field_strength_hp = Equipment()
        eq_field_strength_hp.workstation_id = ws_tarnok.id
        eq_field_strength_hp.slug = 'field_strength_hp'
        eq_field_strength_hp.name = 'HP-8591E Térerősség mérés'
        eq_field_strength_hp.ip_addr = '18'
        eq_field_strength_hp.port = None
        eq_field_strength_hp.antennas.append(ant_rohde)
        eq_field_strength_hp.antennas.append(ant_noant)
        db.session.add(eq_field_strength_hp)
        db.session.commit()

        eq_field_strength_esmb = Equipment()
        eq_field_strength_esmb.workstation_id = ws_tarnok.id
        eq_field_strength_esmb.slug = 'field_strength_esmb'
        eq_field_strength_esmb.name = 'ESMB Térerősség mérés'
        eq_field_strength_esmb.ip_addr = '10.0.1.6'
        eq_field_strength_esmb.port = 5555
        eq_field_strength_esmb.antennas.append(ant_rohde)
        eq_field_strength_esmb.antennas.append(ant_noant)
        db.session.add(eq_field_strength_esmb)
        db.session.commit()


        eq_field_strength_ek = Equipment()
        eq_field_strength_ek.workstation_id = ws_tarnok.id
        eq_field_strength_ek.slug = 'field_strength_ek'
        eq_field_strength_ek.name = 'EK895 Térerősség mérés'
        eq_field_strength_ek.ip_addr = None
        eq_field_strength_ek.port = 'ASRL/dev/ttyS1'
        eq_field_strength_ek.antennas.append(ant_rohde)
        eq_field_strength_ek.antennas.append(ant_noant)
        db.session.add(eq_field_strength_ek)
        db.session.commit()


        eq_field_strength_esmb_fft = Equipment()
        eq_field_strength_esmb_fft.workstation_id = ws_tarnok.id
        eq_field_strength_esmb_fft.slug = 'field_strength_esmb_fft'
        eq_field_strength_esmb_fft.name = 'ESMB-FFT Térerősség mérés'
        eq_field_strength_esmb_fft.ip_addr = '8'
        eq_field_strength_esmb_fft.port = None
        eq_field_strength_esmb_fft.antennas.append(ant_rohde)
        eq_field_strength_esmb_fft.antennas.append(ant_noant)
        db.session.add(eq_field_strength_esmb_fft)
        db.session.commit()


        eq_frequency_ek_fft = Equipment()
        eq_frequency_ek_fft.workstation_id = ws_tarnok.id
        eq_frequency_ek_fft.slug = 'frequency_ek_fft'
        eq_frequency_ek_fft.name = 'EK895-FFT Frekvencia mérés'
        eq_frequency_ek_fft.ip_addr = '8'
        eq_frequency_ek_fft.port = None
        eq_frequency_ek_fft.antennas.append(ant_rohde)
        eq_frequency_ek_fft.antennas.append(ant_noant)
        db.session.add(eq_frequency_ek_fft)
        db.session.commit()

        eq_esmb_fft_frequency_corr = Equipment()
        eq_esmb_fft_frequency_corr.workstation_id = ws_tarnok.id
        eq_esmb_fft_frequency_corr.slug = 'esmb_fft_frequency_corr'
        eq_esmb_fft_frequency_corr.name = 'ESMB-FFT Frekvencia kalibrálás'
        eq_esmb_fft_frequency_corr.ip_addr = '8'
        eq_esmb_fft_frequency_corr.port = None
        eq_esmb_fft_frequency_corr.antennas.append(ant_rohde)
        eq_esmb_fft_frequency_corr.antennas.append(ant_noant)
        db.session.add(eq_esmb_fft_frequency_corr)
        db.session.commit()

        eq_fft_frequency_corr = Equipment()
        eq_fft_frequency_corr.workstation_id = ws_tarnok.id
        eq_fft_frequency_corr.slug = 'fft_frequency_corr'
        eq_fft_frequency_corr.name = 'EK895-FFT Frekvencia kalibrálás'
        eq_fft_frequency_corr.ip_addr = '8'
        eq_fft_frequency_corr.port = None
        eq_fft_frequency_corr.antennas.append(ant_rohde)
        eq_fft_frequency_corr.antennas.append(ant_noant)
        db.session.add(eq_fft_frequency_corr)
        db.session.commit()

        eq_field_strength_esmb = Equipment()
        eq_field_strength_esmb.workstation_id = ws_tarnok.id
        eq_field_strength_esmb.slug = 'gps_request'
        eq_field_strength_esmb.name = 'GPS státusz lekérdezés'
        eq_field_strength_esmb.ip_addr = '10.0.2.18'
        eq_field_strength_esmb.port = 1234
        eq_field_strength_esmb.antennas.append(ant_rohde)
        eq_field_strength_esmb.antennas.append(ant_noant)
        db.session.add(eq_field_strength_esmb)
        db.session.commit()

        '''
        eq_urh_hp = Equipment()
        eq_urh_hp.workstation_id = ws_tarnok.id
        eq_urh_hp.slug = 'urh_band_measure_hp'
        eq_urh_hp.name = 'HP-4402B URH sáv vizsgálat'
        eq_urh_hp.ip_addr = '20'
        eq_urh_hp.port = None
        eq_urh_hp.antennas.append(ant_rohde)
        eq_urh_hp.antennas.append(ant_noant)
        db.session.add(eq_urh_hp)
        db.session.commit()

        eq_sat_tand = Equipment()
        eq_sat_tand.workstation_id = ws_tarnok.id
        eq_sat_tand.slug = 'sat_tandberg'
        eq_sat_tand.name = 'SAT-Tandberg vizsgálat'
        eq_sat_tand.ip_addr = '10.10.10.7'
        eq_sat_tand.port = 12345
        eq_sat_tand.antennas.append(ant_rohde)
        eq_sat_tand.antennas.append(ant_noant)
        db.session.add(eq_sat_tand)
        db.session.commit()

        eq_duodem = Equipment()
        eq_duodem.workstation_id = ws_tarnok.id
        eq_duodem.slug = 'duodem'
        eq_duodem.name = 'DUODEM Moduláció mérés'
        eq_duodem.ip_addr = None
        eq_duodem.port = 'ASRL2'
        eq_duodem.antennas.append(ant_rohde)
        eq_duodem.antennas.append(ant_noant)
        db.session.add(eq_duodem)
        db.session.commit()
        '''

		
        """
        Correction for 
        """

        db.session.close()

from flask import current_app
from flask_script import Option
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.schema import DropTable

from app.exceptions import ApplicationException
from app.kernel import Kernel


@compiles(DropTable, "postgresql")
def _compile_drop_table(element, compiler, **kwargs):
    print("compile droptable")
    return compiler.visit_drop_table(element) + " CASCADE"


class DbSeeder(Kernel):
    option_list = (
        Option('--env', '-e', dest='environment', default='development',
               help="Set the environment, could be 'development' or 'staging' or 'deployment' or 'production', default=development"),
        Option('--db-name', '-d', dest='db_name', default='fmeter_dev',
               help="Set the used database, default=fmeter_dev"),
        Option('--logging-level', '-l', dest='logging_level', default='INFO',
               help="Set logging level, default=INFO"),
    )

    help = description = 'Seed initial FMeter database.'

    def run(self, **kwargs):
        current_app.logger.warning("Run dbseeder...")
        self.kernel_registry.set_current_kernel(self)
        super().run(**kwargs)
        self.seed()

    def init_workstation(self, startup_args):
        """
        Állomásvezérlő felállítása, és kapcsolása az adatbázishoz
        :param workstation: Állomásvezérlő neve (slug)
        :return:
        """
        pass

    def startup_parameter_validation(self, kwargs):
        if 'environment' not in kwargs.keys():
            raise ApplicationException(message='Parameter "env" is missing')
        else:
            current_app.logger.warning("Run %s[env=%s]" % (
                str(self.__class__.__name__), kwargs['environment']))
            self.is_prod = kwargs['environment'] != 'development' and kwargs['environment'] != 'staging'

    def seed(self):
        print("seeding the dabase,why not migrating")
        from app.models import Workstation
        from app.models import Equipment
        from app.models import Antenna
        from app.models import Instrument
        from app.models import GlobalVar
        from app.models import User
        from app.models import Role
        from app.models import EquipmentRoles
        from app.models import UserRoles
        from app.models import EventLogCategory
        from app.models import EventLogType
        db = self.service('db')  # type: SQLAlchemy

        db.drop_all()

        db.create_all()

        # --------------------------------------------------------------------------------------------------------------
        #                                             Workstation Model seeds
        # --------------------------------------------------------------------------------------------------------------

        """
        Antenna Hungária - Tárnok KHRH állomás
        """
        ws_tarnok_khrh = Workstation(
            name='Tárnok KHRH',
            slug='hun_tarnok_khrh',
            latitude='47.22.50',
            longitude='18.52.38',
            location_name = 'TARNOK',
            error_reporting_email='tarnok@ahrt.hu',
            error_reporting_tel='06 23 365 405'
        )
        db.session.add(ws_tarnok_khrh)
        self.app.logger.info('Created workstation "%s"' % ws_tarnok_khrh.name)
        db.session.commit()

        """
        Antenna Hungária - Tárnok URH állomás
        """
        ws_tarnok_urh = Workstation(
            name='Tárnok URH',
            slug='hun_tarnok_urh',
            latitude='47.2284',
            longitude='18.5264',
            location_name = 'TARNOK',
            error_reporting_email='tarnok@ahrt.hu',
            error_reporting_tel='06 23 365 405'
        )
        db.session.add(ws_tarnok_urh)
        self.app.logger.info('Created workstation "%s"' % ws_tarnok_urh.name)
        db.session.commit()

        """
        Antenna Hungária - Tárnok adagyűjtő ( STORAGE ) állomás
        """
        ws_tarnok_data = Workstation(
            name='Tárnok STORAGE',
            slug='hun_tarnok_data',
            latitude='47.2284',
            longitude='18.5264',
            location_name = 'TARNOK',
            error_reporting_email='tarnok@ahrt.hu',
            error_reporting_tel='06 23 365 405'
        )
        db.session.add(ws_tarnok_data)
        self.app.logger.info('Created workstation "%s"' % ws_tarnok_data.name)
        db.session.commit()

        hun_test_sc1 = Workstation()
        hun_test_sc1.name = 'nalunk levo allomas #1'
        hun_test_sc1.slug = 'hun_bud01_test01'
        hun_test_sc1.latitude = '49.4234234'
        hun_test_sc1.longitude = '37.3423'
        hun_test_sc1.location_name = 'BUDAPEST'
        db.session.add(hun_test_sc1)
        self.app.logger.info('Create workstation "%s"' % hun_test_sc1.name)
        db.session.commit()

        hun_test_sc2 = Workstation()
        hun_test_sc2.name = 'nalunk levo allomas #2'
        hun_test_sc2.slug = 'hun_bud01_test02'
        hun_test_sc2.latitude = '47.2284'
        hun_test_sc2.longitude = '18.5264'
        hun_test_sc2.location_name = 'BUDAPEST'
        db.session.add(hun_test_sc2)
        self.app.logger.info('Create workstation "%s"' % hun_test_sc2.name)
        db.session.commit()

        # antennas

        ant_rohde = Antenna()
        ant_rohde.name = 'Rohde & Schwarz HFH2-Z1'
        ant_rohde.k_factor = 20.9
        ant_rohde.workstation = ws_tarnok_khrh
        db.session.add(ant_rohde)
        db.session.commit()

        ant_rohde_at_tarnok_urh = Antenna()
        ant_rohde_at_tarnok_urh.name = 'Rohde & Schwarz HFH2-Z1 #1'
        ant_rohde_at_tarnok_urh.k_factor = 20.9
        ant_rohde_at_tarnok_urh.workstation = ws_tarnok_urh
        db.session.add(ant_rohde_at_tarnok_urh)
        db.session.commit()

        # ant2_rohde_at_tarnok_urh = Antenna()
        # ant2_rohde_at_tarnok_urh.name = 'Rohde & Schwarz HFH2-Z1 #2'
        # ant2_rohde_at_tarnok_urh.k_factor = 20.9
        # ant2_rohde_at_tarnok_urh.workstation = ws_tarnok_urh
        # db.session.add(ant_rohde_at_tarnok_urh)
        # db.session.commit()

        ant_noant = Antenna()
        ant_noant.name = 'No antenna at input'
        ant_noant.k_factor = 0
        ant_noant.workstation = ws_tarnok_khrh
        db.session.add(ant_noant)
        db.session.commit()

        ant_noant_at_tarnok_urh = Antenna()
        ant_noant_at_tarnok_urh.name = 'No antenna at input'
        ant_noant_at_tarnok_urh.k_factor = 0
        ant_noant_at_tarnok_urh.workstation = ws_tarnok_urh
        db.session.add(ant_noant_at_tarnok_urh)
        db.session.commit()

        # EventLogCategories
        system_event = EventLogCategory(
            slug="system_event"
        )
        db.session.add(system_event)
        db.session.commit()

        measure_event = EventLogCategory(
            slug="measure_event"
        )
        db.session.add(measure_event)
        db.session.commit()

        # EventLogTypes
        db.session.add(EventLogType(
            slug="limit_over",
            category_id=measure_event.id
        ))
        db.session.commit()

        db.session.add(EventLogType(
            slug="limit_under",
            category_id=measure_event.id
        ))
        db.session.commit()

        db.session.add(EventLogType(
            slug="measure_error",
            category_id=measure_event.id
        ))
        db.session.commit()

        db.session.add(EventLogType(
            slug="open_resource_error",
            category_id=measure_event.id
        ))
        db.session.commit()

        db.session.add(EventLogType(
            slug="communication_error",
            category_id=measure_event.id
        ))
        db.session.commit()

        db.session.add(EventLogType(
            slug="application_started",
            category_id=system_event.id
        ))
        db.session.commit()

        db.session.add(EventLogType(
            slug="application_stopped",
            category_id=system_event.id
        ))
        db.session.commit()

        db.session.add(EventLogType(
            slug="user_logged_in",
            category_id=system_event.id
        ))
        db.session.commit()

        db.session.add(EventLogType(
            slug="user_logged_out",
            category_id=system_event.id
        ))
        db.session.commit()

        # variables
        esmb_fft_mixer = GlobalVar()
        esmb_fft_mixer.name = 'ESMB-FFT Mixer veszteség'
        esmb_fft_mixer.k_factor = 5
        esmb_fft_mixer.slug = 'esmb_fft_mixer'
        esmb_fft_mixer.value = 5
        esmb_fft_mixer.workstation = ws_tarnok_khrh
        db.session.add(esmb_fft_mixer)
        db.session.commit()

        ek895_fft_mixer = GlobalVar()
        ek895_fft_mixer.name = 'EK895-FFT Mixer veszteség'
        ek895_fft_mixer.k_factor = 0
        ek895_fft_mixer.slug = 'ek895_fft_mixer'
        ek895_fft_mixer.value = 0
        ek895_fft_mixer.workstation = ws_tarnok_khrh
        db.session.add(ek895_fft_mixer)
        db.session.commit()

        esmb_fft_freq_error = GlobalVar()
        esmb_fft_freq_error.name = 'ESMB-FFT Frekvencia hiba'
        esmb_fft_freq_error.k_factor = 20
        esmb_fft_freq_error.slug = 'esmb_fft_freq_error'
        esmb_fft_freq_error.value = 0.27
        esmb_fft_freq_error.workstation = ws_tarnok_khrh
        db.session.add(esmb_fft_freq_error)
        db.session.commit()

        ek895_fft_freq_error = GlobalVar()
        ek895_fft_freq_error.name = 'EK895-FFT Frekvencia hiba'
        ek895_fft_freq_error.k_factor = 18
        ek895_fft_freq_error.slug = 'ek895_fft_freq_error'
        ek895_fft_freq_error.value = 0.33
        ek895_fft_freq_error.workstation = ws_tarnok_khrh
        db.session.add(ek895_fft_freq_error)
        db.session.commit()

        rotator_coeff = GlobalVar()
        rotator_coeff.name = 'Forgató korr. együttható'
        rotator_coeff.k_factor = 18
        rotator_coeff.slug = 'rotator_coeff'
        rotator_coeff.value = 1.208
        rotator_coeff.workstation = ws_tarnok_khrh
        db.session.add(rotator_coeff)
        db.session.commit()

        rotator_start = GlobalVar()
        rotator_start.name = 'Forgató offset'
        rotator_start.k_factor = 18
        rotator_start.slug = 'rotator_start'
        rotator_start.value = 30
        rotator_start.workstation = ws_tarnok_khrh
        db.session.add(rotator_start)
        db.session.commit()

        # Instruments - KHRH:
        inst_fft_i = Instrument(
            workstation=ws_tarnok_khrh,
            name="ADVANTEST R9211C FFT INSIDE",
            slug="r9211c_fft_inside",
            visa_addr="GPIB0::8::INSTR"
        )
        db.session.add(inst_fft_i)
        db.session.commit()

        inst_fft_o = Instrument(
            workstation=ws_tarnok_khrh,
            name="ADVANTEST R9211C FFT OUTSIDE",
            slug="r9211c_fft_outside",
            visa_addr="GPIB11::8::INSTR"
        )
        db.session.add(inst_fft_o)
        db.session.commit()

        
        inst_esmb = Instrument(
            workstation=ws_tarnok_khrh,
            name="R&S ESMB-3000",
            slug="esmb",
            visa_addr="TCPIP0::10.0.1.6::5555::SOCKET"
        )
        db.session.add(inst_esmb)
        db.session.commit()

        inst_ek = Instrument(
            workstation=ws_tarnok_khrh,
            name="R&S EK-895",
            slug="ek",
            visa_addr="ASRL/dev/ttyS1::INSTR"
        )
        db.session.add(inst_ek)
        db.session.commit()

        inst_narda = Instrument(
            workstation=ws_tarnok_khrh,
            name="NRA 3000",
            slug="narda",
            visa_addr="TCPIP0::10.0.1.7::55555::SOCKET"
        )
        db.session.add(inst_narda)
        db.session.commit()

        inst_hp = Instrument(
            workstation=ws_tarnok_khrh,
            name="HP 8591E",
            slug="hp",
            visa_addr="GPIB10::18::INSTR"
        )
        db.session.add(inst_hp)
        db.session.commit()

        inst_gps = Instrument(
            workstation=ws_tarnok_khrh,
            name="Meinberg GPSNMEA",
            slug="gps",
            visa_addr="TCPIP0::10.0.2.18::1001::SOCKET"
        )
        db.session.add(inst_gps)
        db.session.commit()


        #INSTRUMENTS for URH
        inst_esmb_urh = Instrument(
            workstation=ws_tarnok_urh,
            name="ESMB URH",
            slug="esmb_urh_int",
            visa_addr="TCPIP0::10.0.1.6::5555::SOCKET"
        )
        db.session.add(inst_esmb_urh)
        db.session.commit()

        inst_rotator_inst = Instrument(
            workstation=ws_tarnok_urh,
            name="YAESU ROTATOR",
            slug="rotator_inst",
            visa_addr="ASRL/dev/ttyS0::INSTR"
        )
        db.session.add(inst_rotator_inst)
        db.session.commit()

        inst_pilsch_inst = Instrument(
            workstation=ws_tarnok_urh,
            name="PILSCH SELECTOR",
            slug="pilsch_inst",
            visa_addr="TCPIP0::10.0.1.8::5555::SOCKET"
        )
        db.session.add(inst_pilsch_inst)
        db.session.commit()

        inst_miki_inst = Instrument(
            workstation=ws_tarnok_urh,
            name="MIKI SELECTOR",
            slug="miki_inst",
            visa_addr="GPIB20::15::INSTR"
        )
        db.session.add(inst_miki_inst)
        db.session.commit()

        inst_urh_hp_inst = Instrument(
            workstation=ws_tarnok_urh,
            name="HP URH",
            slug="hp_urh_inst",
            visa_addr="GPIB20::20::INSTR"
        )
        db.session.add(inst_urh_hp_inst)
        db.session.commit()

        inst_duodem_inst = Instrument(
            workstation=ws_tarnok_urh,
            name="DUODEM",
            slug="duodem_inst",
            visa_addr="ASRL/dev/ttyS7::INSTR"
        )
        db.session.add(inst_duodem_inst)
        db.session.commit()



        # equipments KHRH

        eq_narda = Equipment()
        eq_narda.workstation_id = ws_tarnok_khrh.id
        eq_narda.slug = 'narda'
        eq_narda.que_id=1
        eq_narda.name = 'NRA-3000 Sávfoglaltság vizsgálat'
        eq_narda.visa_addr = 'TCPIP0::10.0.1.7::55555::SOCKET'
        eq_narda.port = None
        eq_narda.antennas.extend([ant_rohde, ant_noant])
        eq_narda.instruments.extend([inst_narda])
        db.session.add(eq_narda)
        db.session.commit()

        eq_occu_hp = Equipment()
        eq_occu_hp.workstation_id = ws_tarnok_khrh.id
        eq_occu_hp.slug = 'occupancy_hp'
        eq_occu_hp.que_id=2
        eq_occu_hp.name = 'HP-8591E Sávfoglaltság vizsgálat'
        eq_occu_hp.visa_addr = 'GPIB10::18::INSTR'
        eq_occu_hp.port = None
        eq_occu_hp.antennas.append(ant_rohde)
        eq_occu_hp.antennas.append(ant_noant)
        eq_occu_hp.instruments.extend([inst_hp])
        db.session.add(eq_occu_hp)
        db.session.commit()

        eq_field_strength_hp = Equipment()
        eq_field_strength_hp.workstation_id = ws_tarnok_khrh.id
        eq_field_strength_hp.slug = 'field_strength_hp'
        eq_field_strength_hp.que_id=2
        eq_field_strength_hp.name = 'HP-8591E Térerősség mérés'
        eq_field_strength_hp.visa_addr = 'GPIB10::18::INSTR'
        eq_field_strength_hp.port = None
        eq_field_strength_hp.antennas.append(ant_rohde)
        eq_field_strength_hp.antennas.append(ant_noant)
        eq_field_strength_hp.instruments.extend([inst_hp])
        db.session.add(eq_field_strength_hp)
        db.session.commit()

        eq_field_strength_esmb = Equipment()
        eq_field_strength_esmb.workstation_id = ws_tarnok_khrh.id
        eq_field_strength_esmb.slug = 'field_strength_esmb'
        eq_field_strength_esmb.que_id=3
        eq_field_strength_esmb.name = 'ESMB Térerősség mérés'
        eq_field_strength_esmb.visa_addr = 'TCPIP0::10.0.1.6::5555::SOCKET'
        eq_field_strength_esmb.port = None
        eq_field_strength_esmb.antennas.append(ant_rohde)
        eq_field_strength_esmb.antennas.append(ant_noant)
        eq_field_strength_esmb.instruments.extend([inst_esmb])
        db.session.add(eq_field_strength_esmb)
        db.session.commit()

        eq_field_strength_ek = Equipment()
        eq_field_strength_ek.workstation_id = ws_tarnok_khrh.id
        eq_field_strength_ek.slug = 'field_strength_ek'
        eq_field_strength_ek.que_id=4
        eq_field_strength_ek.name = 'EK895 Jelszint mérés'
        eq_field_strength_ek.visa_addr = 'ASRL/dev/ttyS1::INSTR'
        eq_field_strength_ek.port = None
        eq_field_strength_ek.antennas.append(ant_rohde)
        eq_field_strength_ek.antennas.append(ant_noant)
        eq_field_strength_ek.instruments.extend([inst_ek])
        db.session.add(eq_field_strength_ek)
        db.session.commit()

        eq_field_strength_esmb_fft = Equipment()
        eq_field_strength_esmb_fft.workstation_id = ws_tarnok_khrh.id
        eq_field_strength_esmb_fft.slug = 'field_strength_esmb_fft'
        eq_field_strength_esmb_fft.que_id=3
        eq_field_strength_esmb_fft.name = 'ESMB-FFT Térerősség mérés'
        eq_field_strength_esmb_fft.visa_addr = 'GPIB10::8::INSTR'
        eq_field_strength_esmb_fft.port = None
        eq_field_strength_esmb_fft.antennas.append(ant_rohde)
        eq_field_strength_esmb_fft.antennas.append(ant_noant)
        eq_field_strength_esmb_fft.instruments.extend([inst_fft_i, inst_esmb])
        db.session.add(eq_field_strength_esmb_fft)
        db.session.commit()

        eq_frequency_ek_fft = Equipment()
        eq_frequency_ek_fft.workstation_id = ws_tarnok_khrh.id
        eq_frequency_ek_fft.slug = 'frequency_ek_fft'
        eq_frequency_ek_fft.que_id=4
        eq_frequency_ek_fft.name = 'EK895-FFT Frekvencia mérés'
        eq_frequency_ek_fft.visa_addr = 'GPIB0::8::INSTR'
        eq_frequency_ek_fft.port = None
        eq_frequency_ek_fft.antennas.append(ant_rohde)
        eq_frequency_ek_fft.antennas.append(ant_noant)
        eq_frequency_ek_fft.instruments.extend([inst_ek, inst_fft_i])
        db.session.add(eq_frequency_ek_fft)
        db.session.commit()

        eq_esmb_fft_frequency_corr = Equipment()
        eq_esmb_fft_frequency_corr.workstation_id = ws_tarnok_khrh.id
        eq_esmb_fft_frequency_corr.slug = 'esmb_fft_frequency_corr'
        eq_esmb_fft_frequency_corr.que_id=3
        eq_esmb_fft_frequency_corr.name = 'ESMB-FFT Frekvencia kalibrálás'
        eq_esmb_fft_frequency_corr.visa_addr = 'GPIB10::8::INSTR'
        eq_esmb_fft_frequency_corr.port = None
        eq_esmb_fft_frequency_corr.antennas.append(ant_rohde)
        eq_esmb_fft_frequency_corr.antennas.append(ant_noant)
        eq_esmb_fft_frequency_corr.instruments.extend([inst_fft_i, inst_esmb])
        db.session.add(eq_esmb_fft_frequency_corr)
        db.session.commit()

        eq_fft_frequency_corr = Equipment()
        eq_fft_frequency_corr.workstation_id = ws_tarnok_khrh.id
        eq_fft_frequency_corr.slug = 'fft_frequency_corr'  # TODO: --> ek_
        eq_fft_frequency_corr.que_id=4
        eq_fft_frequency_corr.name = 'EK895-FFT Frekvencia kalibrálás'
        eq_fft_frequency_corr.visa_addr = 'GPIB0::8::INSTR'
        eq_fft_frequency_corr.port = None
        eq_fft_frequency_corr.antennas.append(ant_rohde)
        eq_fft_frequency_corr.antennas.append(ant_noant)
        eq_fft_frequency_corr.instruments.extend([inst_ek, inst_fft_i])
        db.session.add(eq_fft_frequency_corr)
        db.session.commit()

        eq_gpsnmea = Equipment()
        eq_gpsnmea.workstation_id = ws_tarnok_khrh.id
        eq_gpsnmea.slug = 'gps_request'
        eq_gpsnmea.que_id=5
        eq_gpsnmea.name = 'GPSNMEA állapot lekérdezés'
        eq_gpsnmea.visa_addr = 'TCPIP0::10.0.2.18::1234::SOCKET'
        eq_gpsnmea.port = None
        eq_gpsnmea.instruments.extend([inst_gps])
        db.session.add(eq_gpsnmea)
        db.session.commit()

        # equipemnts URH

        eq_antenna_rotator = Equipment()
        eq_antenna_rotator.workstation_id = ws_tarnok_urh.id
        eq_antenna_rotator.slug = 'antenna_rotator'
        eq_antenna_rotator.que_id = 1
        eq_antenna_rotator.name = 'YAESU antenna forgató'
        eq_antenna_rotator.visa_addr = 'ASRL/dev/ttyS0::INSTR'
        eq_antenna_rotator.port = None
        eq_antenna_rotator.antennas.append(ant_rohde_at_tarnok_urh)
        eq_antenna_rotator.antennas.append(ant_noant_at_tarnok_urh)
        db.session.add(eq_antenna_rotator)
        db.session.commit()

        eq_miki = Equipment()
        eq_miki.workstation_id = ws_tarnok_urh.id
        eq_miki.slug = 'miki_selector'
        eq_miki.que_id = 1
        eq_miki.name = 'MIKI 3/5 Antenna választó'
        eq_miki.visa_addr = 'GPIB20::15::INSTR'
        eq_miki.port = None
        eq_miki.visible = False
        db.session.add(eq_miki)
        db.session.commit()

        eq_adam_relay = Equipment()
        eq_adam_relay.workstation_id = ws_tarnok_urh.id
        eq_adam_relay.slug = 'adam_relay'
        eq_adam_relay.que_id = 1
        eq_adam_relay.name = 'PLISCH 6/1 Antenna választó'
        eq_adam_relay.visa_addr = 'TCPIP0::10.0.1.8::5555::SOCKET'
        eq_adam_relay.port = None
        eq_adam_relay.visible = False
        db.session.add(eq_adam_relay)
        db.session.commit()

        eq_esmb_urh = Equipment()
        eq_esmb_urh.workstation_id = ws_tarnok_urh.id
        eq_esmb_urh.slug = 'esmb_urh'
        eq_esmb_urh.que_id = 1
        eq_esmb_urh.name = 'ESMB szint és frekvencia mérés'

        eq_esmb_urh.visa_addr = 'TCPIP0::10.0.1.6::5555::SOCKET'
        eq_esmb_urh.port = None

        eq_esmb_urh.antennas.append(ant_rohde_at_tarnok_urh)
        eq_esmb_urh.antennas.append(ant_noant_at_tarnok_urh)
        db.session.add(eq_esmb_urh)
        db.session.commit()

        eq_urh_hp = Equipment()
        eq_urh_hp.workstation_id = ws_tarnok_urh.id
        eq_urh_hp.slug = 'urh_band_measure_hp'
        eq_urh_hp.que_id = 1
        eq_urh_hp.name = 'HP-4402B spektrum vizsgálat'
        eq_urh_hp.visa_addr = 'GPIB20::20::INSTR'
        eq_urh_hp.port = None
        eq_urh_hp.antennas.append(ant_rohde_at_tarnok_urh)
        eq_urh_hp.antennas.append(ant_noant_at_tarnok_urh)
        db.session.add(eq_urh_hp)
        db.session.commit()

        eq_urh_hp = Equipment()
        eq_urh_hp.workstation_id = ws_tarnok_urh.id
        eq_urh_hp.slug = 'urh_band_measure_hp_tandberg'
        eq_urh_hp.que_id = 2
        eq_urh_hp.visible = False
        eq_urh_hp.name = 'SAT csatorna vizsgálat'
        eq_urh_hp.visa_addr = 'GPIB20::20::INSTR'
        eq_urh_hp.port = None
        eq_urh_hp.antennas.append(ant_rohde_at_tarnok_urh)
        eq_urh_hp.antennas.append(ant_noant_at_tarnok_urh)
        db.session.add(eq_urh_hp)
        db.session.commit()

        eq_urh_dem = Equipment()
        eq_urh_dem.workstation_id = ws_tarnok_urh.id
        eq_urh_dem.slug = 'urh_demodulation'
        eq_urh_dem.que_id = 1
        eq_urh_dem.name = 'FM moduláció analizis'
        eq_urh_dem.visa_addr = 'GPIB20::20::INSTR'
        eq_urh_dem.port = None
        eq_urh_dem.antennas.append(ant_rohde_at_tarnok_urh)
        eq_urh_dem.antennas.append(ant_noant_at_tarnok_urh)
        db.session.add(eq_urh_dem)
        db.session.commit()

        eq_sat_tand = Equipment()
        eq_sat_tand.workstation_id = ws_tarnok_urh.id
        eq_sat_tand.slug = 'sat_tandberg'
        eq_sat_tand.que_id = 1
        eq_sat_tand.name = 'TT1290 SAT csatorna vizsgálat'
        eq_sat_tand.visa_addr = 'TCPIP0::10.0.1.10::161::SOCKET'
        eq_sat_tand.port = None
        eq_sat_tand.antennas.append(ant_rohde_at_tarnok_urh)
        eq_sat_tand.antennas.append(ant_noant_at_tarnok_urh)
        db.session.add(eq_sat_tand)
        db.session.commit()

        eq_duodem = Equipment()
        eq_duodem.workstation_id = ws_tarnok_urh.id
        eq_duodem.slug = 'duodem'
        eq_duodem.que_id = 1
        eq_duodem.name = 'DUODEM FM moduláció analizis'
        eq_duodem.visa_addr = 'ASRL/dev/ttyS7::INSTR'
        eq_duodem.port = None
        eq_duodem.antennas.append(ant_rohde_at_tarnok_urh)
        eq_duodem.antennas.append(ant_noant_at_tarnok_urh)
        db.session.add(eq_duodem)
        db.session.commit()

        '''
        eq_narda_at_tarnok_urh = Equipment()
        eq_narda_at_tarnok_urh.workstation_id = ws_tarnok_urh.id
        eq_narda_at_tarnok_urh.slug = 'narda2'
        eq_narda_at_tarnok_urh.name = 'NRA-3000 Sávfoglaltság vizsgálat #1'
        eq_narda_at_tarnok_urh.visa_addr = '10.0.1.7'
        eq_narda_at_tarnok_urh.port = '55555'
        eq_narda_at_tarnok_urh.antennas.append(ant2_rohde_at_tarnok_urh)
        db.session.add(eq_narda_at_tarnok_urh)
        db.session.commit()
        '''

        '''
        eq_occu_hp_at_tarnok_urh = Equipment()
        eq_occu_hp_at_tarnok_urh.workstation_id = ws_tarnok_urh.id
        eq_occu_hp_at_tarnok_urh.slug = 'occupancy_hp2'
        eq_occu_hp_at_tarnok_urh.name = 'HP-8594E Sávfoglaltság vizsgálat #1'
        eq_occu_hp_at_tarnok_urh.visa_addr = '18'
        eq_occu_hp_at_tarnok_urh.port = None
        eq_occu_hp_at_tarnok_urh.antennas.append(ant_rohde_at_tarnok_urh)
        db.session.add(eq_occu_hp)
        db.session.commit()
        '''

        """
        Define roles
        """

        admin_role = Role(name='administrator')
        db.session.add(admin_role)
        self.app.logger.info('Create role "%s"' % admin_role.name)

        operator_role = Role(name='operator')
        db.session.add(operator_role)
        self.app.logger.info('Create role "%s"' % operator_role.name)

        nmhh_role = Role(name='nmhh')
        db.session.add(nmhh_role)
        self.app.logger.info('Create role "%s"' % nmhh_role.name)
        db.session.commit()

        """
        Define permissions
        """

        nmhh_permissions = EquipmentRoles(
            equipment_id=eq_field_strength_esmb.id,
            role_id=nmhh_role.id,
            can_view=True,
            can_create=True,
            can_modify=True,
            can_delete=True,
            can_run=True,
            can_schedule=True,
            can_export=True,
        )
        db.session.add(nmhh_permissions)
        self.app.logger.info(
            'Create permission between role %s measurement "%s"' % (nmhh_role.name, eq_field_strength_esmb.name))
        db.session.commit()

        """
        Define default users
        """
        user_rendszergazda = User()
        user_rendszergazda.username = 'rendszergazda'
        user_rendszergazda.password = 'dimenzio'
        user_rendszergazda.active = True
        user_rendszergazda.roles = [
            admin_role,
        ]
        db.session.add(user_rendszergazda)
        self.app.logger.info('Create user "%s"' % user_rendszergazda.username)

        user_sagax = User()
        user_sagax.username = 'sagax'
        user_sagax.password = 'qwe123'
        user_sagax.active = True
        user_sagax.roles = [
            admin_role,
        ]
        db.session.add(user_sagax)
        self.app.logger.info('Create user "%s"' % user_sagax.username)

        user_monitor = User()
        user_monitor.username = 'monitor'
        user_monitor.password = 'qwe123'
        user_monitor.active = True
        user_monitor.roles = [
            operator_role,
        ]
        db.session.add(user_monitor)
        self.app.logger.info('Create user "%s"' % user_monitor.username)

        user_admin = User()
        user_admin.username = 'admin'
        user_admin.password = 'qwe123'
        user_admin.active = True
        user_admin.roles = [
            admin_role,
        ]
        db.session.add(user_admin)
        self.app.logger.info('Create user "%s"' % user_admin.username)

        user_operator = User()
        user_operator.username = 'operator'
        user_operator.password = 'qwe123'
        user_operator.active = True
        user_operator.roles = [
            operator_role,
        ]
        db.session.add(user_operator)
        self.app.logger.info('Create user "%s"' % user_operator.username)

        user_nmhh = User()
        user_nmhh.username = 'nmhh'
        user_nmhh.password = 'qwe123'
        user_nmhh.active = True
        user_nmhh.roles = [
            nmhh_role,
        ]
        db.session.add(user_nmhh)
        self.app.logger.info('Create user "%s"' % user_nmhh.username)
        db.session.commit()

        self.app.logger.info('Users created')

        """
        Correction for 
        """

        db.session.close()

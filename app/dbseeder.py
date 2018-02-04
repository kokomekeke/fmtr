from flask import current_app
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.schema import DropTable

from app.kernel import Kernel


@compiles(DropTable, "postgresql")
def _compile_drop_table(element, compiler, **kwargs):
    print("compile droptable")
    return compiler.visit_drop_table(element) + " CASCADE"


class DbSeeder(Kernel):
    # TODO: csak szemeteli a logot, milyen infromciótartalma van?
    # print("dbseeder class")
    def run(self, **kwargs):
        current_app.logger.warning("Run dbseeder...")
        self.kernel_registry.set_current_kernel(self)
        super().run(**kwargs)
        self.seed()


    def init_workstation(self, workstation):
        """
        Állomásvezérlő felállítása, és kapcsolása az adatbázishoz
        :param workstation: Állomásvezérlő neve (slug)
        :return:
        """
        self.app.logger.info('Initialize workstation: %s' % workstation)

    def seed(self):
        print("seeding the dabase,why not migrating")
        from app.models import Workstation, Equipment, Antenna, Global, User, Role, EquipmentRoles, UserRoles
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

        ws_tarnok_urh = Workstation()
        ws_tarnok_urh.name = 'Tárnok URH'
        ws_tarnok_urh.slug = 'tarnok_urh'
        ws_tarnok_urh.latitude = '49.4234234'
        ws_tarnok_urh.longitude = '37.3423'

        db.session.add(ws_tarnok_urh)
        db.session.commit()




        ant_rohde = Antenna()
        ant_rohde.name = 'Rohde & Schwarz HFH2-Z1'
        ant_rohde.k_factor = 20.9
        ant_rohde.workstation = ws_tarnok

        db.session.add(ant_rohde)
        db.session.commit()

        ant_rohde_at_tarnok_urh = Antenna()
        ant_rohde_at_tarnok_urh.name = 'Rohde & Schwarz HFH2-Z1 #1'
        ant_rohde_at_tarnok_urh.k_factor = 20.9
        ant_rohde_at_tarnok_urh.workstation = ws_tarnok_urh

        db.session.add(ant_rohde_at_tarnok_urh)
        db.session.commit()

        ant2_rohde_at_tarnok_urh = Antenna()
        ant2_rohde_at_tarnok_urh.name = 'Rohde & Schwarz HFH2-Z1 #2'
        ant2_rohde_at_tarnok_urh.k_factor = 20.9
        ant2_rohde_at_tarnok_urh.workstation = ws_tarnok_urh

        db.session.add(ant_rohde_at_tarnok_urh)
        db.session.commit()

        glob_freq_error = Global()
        glob_freq_error.name = 'Frekvencia error'
        glob_freq_error.k_factor = 20
        glob_freq_error.workstation = ws_tarnok

        db.session.add(glob_freq_error)
        db.session.commit()

        db.create_all()

        eq_narda = Equipment()
        eq_narda.workstation_id = ws_tarnok.id
        eq_narda.slug = 'narda'
        eq_narda.name = 'NRA-3000 Sávfoglaltság vizsgálat'
        eq_narda.ip_addr = '10.0.1.7'
        eq_narda.port = '55555'
        eq_narda.antennas.append(ant_rohde)

        db.session.add(eq_narda)
        db.session.commit()

        eq_occu_hp = Equipment()
        eq_occu_hp.workstation_id = ws_tarnok.id
        eq_occu_hp.slug = 'occupancy_hp'
        eq_occu_hp.name = 'HP-8594E Sávfoglaltság vizsgálat'
        eq_occu_hp.ip_addr = '18'
        eq_occu_hp.port = None
        eq_occu_hp.antennas.append(ant_rohde)

        db.session.add(eq_occu_hp)
        db.session.commit()

        eq_field_strength_hp = Equipment()
        eq_field_strength_hp.workstation_id = ws_tarnok.id
        eq_field_strength_hp.slug = 'field_strength_hp'
        eq_field_strength_hp.name = 'HP-8594E Térerősség mérés'
        eq_field_strength_hp.ip_addr = '18'
        eq_field_strength_hp.port = None
        eq_field_strength_hp.antennas.append(ant_rohde)

        db.session.add(eq_field_strength_hp)
        db.session.commit()

        eq_field_strength_esmb = Equipment()
        eq_field_strength_esmb.workstation_id = ws_tarnok.id
        eq_field_strength_esmb.slug = 'field_strength_esmb'
        eq_field_strength_esmb.name = 'ESMB3000 Térerősség mérés'
        eq_field_strength_esmb.ip_addr = '10.0.2.10'
        eq_field_strength_esmb.port = 5555
        eq_field_strength_esmb.antennas.append(ant_rohde)

        db.session.add(eq_field_strength_esmb)
        db.session.commit()

        eq_field_strength_ek = Equipment()
        eq_field_strength_ek.workstation_id = ws_tarnok.id
        eq_field_strength_ek.slug = 'field_strength_ek'
        eq_field_strength_ek.name = 'EK895REC Térerősség mérés'
        eq_field_strength_ek.ip_addr = None
        eq_field_strength_ek.port = 'ASRL1'
        eq_field_strength_ek.antennas.append(ant_rohde)

        db.session.add(eq_field_strength_ek)
        db.session.commit()

        eq_field_strength_esmb_fft = Equipment()
        eq_field_strength_esmb_fft.workstation_id = ws_tarnok.id
        eq_field_strength_esmb_fft.slug = 'field_strength_esmb_fft'
        eq_field_strength_esmb_fft.name = 'ESMBFFT Térerősség mérés'
        eq_field_strength_esmb_fft.ip_addr = '8'
        eq_field_strength_esmb_fft.port = None
        eq_field_strength_esmb_fft.antennas.append(ant_rohde)

        db.session.add(eq_field_strength_esmb_fft)
        db.session.commit()

        eq_frequency_ek_fft = Equipment()
        eq_frequency_ek_fft.workstation_id = ws_tarnok.id
        eq_frequency_ek_fft.slug = 'frequency_ek_fft'
        eq_frequency_ek_fft.name = 'EK895FFT Frekvencia mérés'
        eq_frequency_ek_fft.ip_addr = '8'
        eq_frequency_ek_fft.port = None
        eq_frequency_ek_fft.antennas.append(ant_rohde)

        db.session.add(eq_frequency_ek_fft)
        db.session.commit()

        eq_fft_frequency_corr = Equipment()
        eq_fft_frequency_corr.workstation_id = ws_tarnok.id
        eq_fft_frequency_corr.slug = 'fft_frequency_corr'
        eq_fft_frequency_corr.name = 'EK895FFT Frekvencia korrekció'
        eq_fft_frequency_corr.ip_addr = '8'
        eq_fft_frequency_corr.port = None
        eq_fft_frequency_corr.antennas.append(ant_rohde)

        db.session.add(eq_fft_frequency_corr)
        db.session.commit()

        eq_esmb_fft_frequency_corr = Equipment()
        eq_esmb_fft_frequency_corr.workstation_id = ws_tarnok.id
        eq_esmb_fft_frequency_corr.slug = 'esmb_fft_frequency_corr'
        eq_esmb_fft_frequency_corr.name = 'ESMBFFT Frekvencia korrekció'
        eq_esmb_fft_frequency_corr.ip_addr = '8'
        eq_esmb_fft_frequency_corr.port = None
        eq_esmb_fft_frequency_corr.antennas.append(ant_rohde)

        db.session.add(eq_esmb_fft_frequency_corr)
        db.session.commit()



        eq_field_strength_esmb = Equipment()
        eq_field_strength_esmb.workstation_id = ws_tarnok.id
        eq_field_strength_esmb.slug = 'gps_request'
        eq_field_strength_esmb.name = 'GPSNMEA Koordináta lekérdezés'
        eq_field_strength_esmb.ip_addr = '10.0.2.18'
        eq_field_strength_esmb.port = 1234
        eq_field_strength_esmb.antennas.append(ant_rohde)

        db.session.add(eq_field_strength_esmb)
        db.session.commit()

        eq_urh_hp = Equipment()
        eq_urh_hp.workstation_id = ws_tarnok.id
        eq_urh_hp.slug = 'urh_band_measure_hp'
        eq_urh_hp.name = 'HP-4402B URH sáv vizsgálat'
        eq_urh_hp.ip_addr = '20'
        eq_urh_hp.port = None
        eq_urh_hp.antennas.append(ant_rohde)

        db.session.add(eq_urh_hp)
        db.session.commit()

        eq_sat_tand = Equipment()
        eq_sat_tand.workstation_id = ws_tarnok.id
        eq_sat_tand.slug = 'sat_tandberg'
        eq_sat_tand.name = 'SAT-Tandberg vizsgálat'
        eq_sat_tand.ip_addr = '10.10.10.7'
        eq_sat_tand.port = 12345
        eq_sat_tand.antennas.append(ant_rohde)

        db.session.add(eq_sat_tand)
        db.session.commit()

        eq_duodem = Equipment()
        eq_duodem.workstation_id = ws_tarnok.id
        eq_duodem.slug = 'duodem'
        eq_duodem.name = 'DUODEM Moduláció mérés'
        eq_duodem.ip_addr = None
        eq_duodem.port = 'ASRL2'
        eq_duodem.antennas.append(ant_rohde)

        db.session.add(eq_field_strength_ek)
        db.session.commit()

        eq_narda_at_tarnok_urh = Equipment()
        eq_narda_at_tarnok_urh.workstation_id = ws_tarnok_urh.id
        eq_narda_at_tarnok_urh.slug = 'narda2'
        eq_narda_at_tarnok_urh.name = 'NRA-3000 Sávfoglaltság vizsgálat #1'
        eq_narda_at_tarnok_urh.ip_addr = '10.0.1.7'
        eq_narda_at_tarnok_urh.port = '55555'
        eq_narda_at_tarnok_urh.antennas.append(ant2_rohde_at_tarnok_urh)

        db.session.add(eq_narda_at_tarnok_urh)
        db.session.commit()

        eq_occu_hp_at_tarnok_urh = Equipment()
        eq_occu_hp_at_tarnok_urh.workstation_id = ws_tarnok_urh.id
        eq_occu_hp_at_tarnok_urh.slug = 'occupancy_hp2'
        eq_occu_hp_at_tarnok_urh.name = 'HP-8594E Sávfoglaltság vizsgálat #1'
        eq_occu_hp_at_tarnok_urh.ip_addr = '18'
        eq_occu_hp_at_tarnok_urh.port = None
        eq_occu_hp_at_tarnok_urh.antennas.append(ant_rohde_at_tarnok_urh)

        db.session.add(eq_occu_hp)
        db.session.commit()

        """
        Define roles
        """
        admin_role = Role(name='Admin')
        admin_role.equipments = [
            eq_narda,
            eq_esmb_fft_frequency_corr,
            eq_narda_at_tarnok_urh,
            eq_duodem,
            eq_fft_frequency_corr,
            eq_esmb_fft_frequency_corr,
            eq_field_strength_ek,
            eq_field_strength_esmb,
            eq_field_strength_esmb_fft,
            eq_frequency_ek_fft,
            eq_occu_hp,
            eq_occu_hp_at_tarnok_urh,
            eq_urh_hp
        ]
        db.session.add(admin_role)
        operator_role = Role(name='Operator')
        operator_role.equipments = [
            eq_narda,
            eq_esmb_fft_frequency_corr,
            eq_narda_at_tarnok_urh,
            eq_duodem,
            eq_fft_frequency_corr,
            eq_esmb_fft_frequency_corr
        ]
        db.session.add(operator_role)
        all_role = Role(name='All')
        all_role.equipments = [
            eq_narda,
            eq_esmb_fft_frequency_corr,
            eq_narda_at_tarnok_urh,
            eq_duodem,
            eq_fft_frequency_corr,
            eq_esmb_fft_frequency_corr,
            eq_field_strength_ek,
            eq_field_strength_esmb,
            eq_field_strength_esmb_fft,
            eq_frequency_ek_fft,
            eq_occu_hp,
            eq_occu_hp_at_tarnok_urh,
            eq_urh_hp
        ]
        db.session.add(all_role)
        hp_role = Role(name='HP')
        db.session.add(hp_role)
        rowde_swartz_role = Role(name='RowdeShwartz')
        db.session.add(rowde_swartz_role)
        db.session.commit()

        """
        Define users
        """
        user_sagax = User()
        user_sagax.username = 'Sagax'
        user_sagax.password = 'qwe123'
        user_sagax.active = True
        user_sagax.roles = [
            all_role,
        ]
        db.session.add(user_sagax)
        user_admin = User()
        user_admin.username = 'admin'
        user_admin.password = 'qwe123'
        user_admin.active = True
        user_admin.roles = [
            admin_role,
        ]
        db.session.add(user_admin)
        user_operator = User()
        user_operator.username = 'operator'
        user_operator.password = 'qwe123'
        user_operator.active = True
        user_operator.roles = [
            operator_role,
        ]
        db.session.add(user_operator)
        user_operator_rs = User()
        user_operator_rs.username = 'operator_rs'
        user_operator_rs.password = 'qwe123'
        user_operator_rs.active = True
        user_operator_rs.roles = [
            rowde_swartz_role,
        ]
        db.session.add(user_operator_rs)
        user_operator_hp = User()
        user_operator_hp.username = 'operator_hp'
        user_operator_hp.password = 'qwe123'
        user_operator_hp.active = True
        user_operator_hp.roles = [
            hp_role,
        ]
        db.session.add(user_operator_hp)
        user_operator_inactive = User()
        user_operator_inactive.username = 'user_inactive'
        user_operator_inactive.password = 'qwe123'
        user_operator_inactive.active = False
        db.session.add(user_operator_inactive)
        user_roleless = User()
        user_roleless.username = 'user_roleless'
        user_roleless.password = 'qwe123'
        user_roleless.active = True
        db.session.add(user_roleless)
        db.session.commit()


        """
        Correction for 
        """

        db.session.close()

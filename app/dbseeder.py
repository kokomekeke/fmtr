from app.kernel import Kernel
from flask_sqlalchemy import SQLAlchemy


class DbSeeder(Kernel):
    def run(self, environment, workstation):
        self.kernel_registry.set_current_kernel(self)
        super().run(environment)
        self.seed()

    def seed(self):
        from app.models import Workstation, Equipment, Antenna
        db = self.service('db')  # type: SQLAlchemy

        db.create_all()

        ws_tarnok = Workstation()
        ws_tarnok.id = 1
        ws_tarnok.name = 'TARNOK'
        ws_tarnok.slug = 'tarnok'
        ws_tarnok.latitude = '49.4234234'
        ws_tarnok.longitude = '37.3423'

        db.session.add(ws_tarnok)
        db.session.commit()

        eq_narda = Equipment()
        eq_narda.id = 1
        eq_narda.workstation_id = ws_tarnok.id
        eq_narda.slug = 'narda'
        eq_narda.name = 'Narda'
        eq_narda.ip_addr = '10.0.2.6'
        eq_narda.port = '55555'

        db.session.add(eq_narda)
        db.session.commit()

        ant_rohde = Antenna()
        ant_rohde.name = 'RohdeSchwarz'
        ant_rohde.k_factor = 10
        ant_rohde.workstation_id = ws_tarnok.id
        ant_rohde.equipment_id = eq_narda.id

        db.session.add(ant_rohde)
        db.session.commit()

        eq_occu_hp = Equipment()
        eq_occu_hp.id = 2
        eq_occu_hp.workstation_id = ws_tarnok.id
        eq_occu_hp.slug = 'occupancy_hp'
        eq_occu_hp.name = 'Occupancy HP'
        eq_occu_hp.ip_addr = '18'
        eq_occu_hp.port = None

            db.session.add(eq_occu_hp)
        db.session.commit()

        ant_rohde2 = Antenna()
        ant_rohde2.name = 'RohdeSchwarz'
        ant_rohde2.k_factor = 10
        ant_rohde2.workstation_id = ws_tarnok.id
        ant_rohde2.equipment_id = eq_occu_hp.id

        db.session.add(ant_rohde2)
        db.session.commit()

        eq_field_strength_hp = Equipment()
        eq_field_strength_hp.id = 3
        eq_field_strength_hp.workstation_id = ws_tarnok.id
        eq_field_strength_hp.slug = 'field_strength_hp'
        eq_field_strength_hp.name = 'Field Strength HP'
        eq_field_strength_hp.ip_addr = '18'
        eq_field_strength_hp.port = None

        db.session.add(eq_field_strength_hp)
        db.session.commit()

        ant_rohde3 = Antenna()
        ant_rohde3.name = 'RohdeSchwarz'
        ant_rohde3.k_factor = 10
        ant_rohde3.workstation_id = ws_tarnok.id
        ant_rohde3.equipment_id = eq_field_strength_hp.id

        db.session.add(ant_rohde3)
        db.session.commit()


        eq_field_strength_esmb = Equipment()
        eq_field_strength_esmb.id = 4
        eq_field_strength_esmb.workstation_id = ws_tarnok.id
        eq_field_strength_esmb.slug = 'field_strength_esmb'
        eq_field_strength_esmb.name = 'Field Strength ESMB'
        eq_field_strength_esmb.ip_addr = '10.0.2.10'
        eq_field_strength_esmb.port = 5555

        db.session.add(eq_field_strength_esmb)
        db.session.commit()

        ant_rohde4 = Antenna()
        ant_rohde4.name = 'RohdeSchwarz'
        ant_rohde4.k_factor = 10
        ant_rohde4.workstation_id = ws_tarnok.id
        ant_rohde4.equipment_id = eq_field_strength_esmb.id

        db.session.add(ant_rohde4)
        db.session.commit()



        db.session.close()

import json

from sqlalchemy import asc


class IsWorkingDataAccessObject:
    def __init__(self):
        self.last_dump = ""

        self.equipments = []
        self.instruments = []
        self.devices = []

        self.load_static()

    def load_static(self):
        import fmeter
        import config
        from fmeter.models import db_session, Equipment, Instrument

        workstation_id = fmeter.get_kernel().workstation.id

        with fmeter.get_kernel().app.app_context():
            try:
                equipments_query = db_session.query(Equipment).filter_by(
                    workstation_id=workstation_id,
                    visible=True
                ).order_by(asc(Equipment.name)).all()

                for equipment in equipments_query:
                    self.equipments.append({
                        'id': equipment.id,
                        'slug': equipment.slug,
                        'name': {
                            'code': equipment.code,
                            'detail': equipment.detailed_name
                        },
                        'que_id': equipment.que_id,
                        'visa_addr': equipment.visa_addr,
                        'running_measure': None,
                        'is_running': None,
                        'alert_level': None,
                        'audio': True,
                    })

                instruments_query = db_session.query(Instrument).filter_by(
                    workstation_id=workstation_id,
                    visible=True
                ).order_by(asc(Instrument.name)).all()

                for instrument in instruments_query:
                    self.instruments.append({
                        'slug': instrument.slug,
                        'name': instrument.name,
                        'type': "NaN",
                        'visa_addr': instrument.visa_addr,
                        'state': 0,
                        'parameters': instrument.parameters
                    })

                # A további self.devices.append(...) részek

                db_session.commit()

            except Exception:
                db_session.rollback()
                raise

    @property
    def json(self) -> str:
        return json.dumps(self.mapped_to_dict)

    @property
    def mapped_to_dict(self) -> dict:
        """
        Get current values from instance
            for example: current_app.is_working['system_clock']
        :return: dict of instances current values
        """
        return {
            'equipments':      self.equipments,
            'devices':         self.devices,
            'instruments':     self.instruments
        }

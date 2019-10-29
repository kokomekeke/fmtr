import json

from sqlalchemy import asc


class IsWorkingDataAccessObject:
    def __init__(self):
        self.last_dump = ""

        self.logged_in_users = []
        self.equipments = []
        self.instruments = []
        self.devices = []

        self.load_static()

    def load_static(self):
        import fmeter
        import config
        from fmeter.models import db_session
        from fmeter.models import Equipment
        from fmeter.models import Instrument

        workstation_id = fmeter.get_kernel().workstation.id

        with fmeter.get_kernel().app.app_context():

            """
            Loading equipments from DB
            """
            equipments_query = db_session.query(Equipment).filter_by(
                workstation_id=workstation_id,
                visible=True
            ).order_by(asc(Equipment.name)).all()

            for equipment in equipments_query:
                self.equipments.append({
                    'id':              equipment.id,
                    'slug':            equipment.slug,
                    'name':            {'code': equipment.code, 'detail': equipment.detailed_name},
                    'que_id':          equipment.que_id,
                    'visa_addr':       equipment.visa_addr,
                    'running_measure': None,
                    'is_running':      None,
                    'alert_level':     None,
                    'audio':           True,
                })

            """
            Loading instruments from DB
            """
            instruments_query = db_session.query(Instrument).filter_by(
                workstation_id=workstation_id
            ).order_by(asc(Instrument.name)).all()

            for instrument in instruments_query:
                self.instruments.append({
                    'slug':       instrument.slug,
                    'name':       instrument.name,
                    'type':       "NaN",
                    'visa_addr':  instrument.visa_addr,
                    'state':      0,
                    'parameters': instrument.parameters
                })

            # TODO: Valami kevésbé beégetett megoldás...
            '''
            Manually register 
            - system IPs
            - ETH-GPIB converters
            '''
            if workstation_id == 1:  # AH-KHRH allomas
                self.devices.append({
                    'slug':    "eth_gpib1",
                    'name':    "ETH-GPIB-1",
                    'type':    "IP",
                    'address': str(config.Config.ETH_GPIB1_HOST),
                    'state':   0
                })

                self.devices.append({
                    'slug':    "eth_gpib2",
                    'name':    "ETH-GPIB-2",
                    'type':    "IP",
                    'address': str(config.Config.ETH_GPIB2_HOST),
                    'state':   0
                })

                self.devices.append({
                    'slug':    "storage",
                    'name':    "STORAGE szerver",
                    'type':    "IP",
                    'address': str(config.Config.STORAGE_HOST[workstation_id]),
                    'state':   0
                })
            else:
                self.devices.append({
                    'slug':    "storage",
                    'name':    "STORAGE szerver",
                    'type':    "IP",
                    'address': str(config.Config.STORAGE_HOST[workstation_id]),
                    'state':   0
                })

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
            'logged_in_users': self.logged_in_users,
            'equipments':      self.equipments,
            'devices':         self.devices,
            'instruments':     self.instruments
        }

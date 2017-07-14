from datetime import datetime
import jsonpickle
import app
from app.models import Measure, db

kernel = app.kernel()
workstation = kernel.workstation


class MeasureFactory:
    CONFIG_KEY_BLACK_LIST = ['name']

    @staticmethod
    def create(name, config, equipment_id):
        config = {key: config[key] for key in config if key not in MeasureFactory.CONFIG_KEY_BLACK_LIST}

        measure = Measure()
        measure.name = name
        measure.config = jsonpickle.encode(config)
        measure.equipment_id = equipment_id
        measure.workstation_id = workstation.id
        measure.created_at = datetime.now()

        return measure

    @staticmethod
    def create_and_save(name, config, equipment_id):
        measurement = MeasureFactory.create(name, config, equipment_id)

        db.session.add(measurement)
        db.session.commit()

        return measurement

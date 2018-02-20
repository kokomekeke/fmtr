from datetime import datetime
import jsonpickle
import app
from app.models import Measure, db_session

kernel = app.kernel()
workstation = kernel.workstation


class MeasureFactory:
    print("measure factory")
    CONFIG_KEY_BLACK_LIST = ['name']

    @staticmethod
    def create(name, config, equipment_id, run_time, ):
        config = {key: config[key] for key in config if key not in MeasureFactory.CONFIG_KEY_BLACK_LIST}

        # print('create meas', name)
        measure = Measure()
        measure.name = name
        measure.config = jsonpickle.encode(config)
        measure.run_time = run_time
        measure.equipment_id = equipment_id
        measure.workstation_id = workstation.id
        measure.created_at = datetime.now()

        kernel.app.logger.debug("Try persist new measurement: %s" % jsonpickle.encode(measure))

        # print('create meas end', name)
        return measure

    @staticmethod
    def edit(name, config, equipment_id, run_time, measure_id):
        config = {key: config[key] for key in config if key not in MeasureFactory.CONFIG_KEY_BLACK_LIST}

        measure = Measure.query.get(measure_id)
        measure.config = jsonpickle.encode(config)
        measure.run_time = run_time
        measure.equipment_id = equipment_id
        measure.workstation_id = workstation.id
        measure.created_at = datetime.now()
        measure.name = name

        kernel.app.logger.debug("Try persist new measurement: %s" % jsonpickle.encode(measure))

        return measure

    @staticmethod
    def edit_and_save(name, config, equipment_id, run_time, id):
        measurement = MeasureFactory.edit(name, config, equipment_id, run_time, id)
        db_session.merge(measurement)
        db_session.commit()
        kernel.app.logger.info("Measurement %s edited and saved with id %s" % (measurement.name, measurement.id))
        return measurement

    @staticmethod
    def create_and_save(name, config, equipment_id, run_time):
        measurement = MeasureFactory.create(name, config, equipment_id, run_time)
        db_session.add(measurement)
        db_session.commit()
        kernel.app.logger.info("Measurement %s created and saved with id %s" % (measurement.name, measurement.id))
        return measurement

    @staticmethod
    def delete(measure_id):
        measurement = Measure.query.get(measure_id)
        db_session.merge(measurement)
        db_session.delete(measurement)
        db_session.commit()
        kernel.app.logger.debug("Measurement %s created and saved with id %s" % (measurement.name, measurement.id))
        return measurement

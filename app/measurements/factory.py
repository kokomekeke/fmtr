import json
from datetime import datetime
import jsonpickle
from sqlalchemy.exc import IntegrityError

import app
from app.exceptions import PersistenceException
from app.models import Measure, db_session, Antenna, GlobalVar

kernel = app.kernel()
workstation = kernel.workstation


class MeasureFactory:
    print("measure factory")
    CONFIG_KEY_BLACK_LIST = ['name']

    @staticmethod
    def apply_changes_not_mapped_in_orm(config):
        """
        Workaround for foreign keys in the config
        :param config:
        :return:
        """
        if 'antenna' in config.keys() and type(config['antenna']) is Antenna:
            config['antenna'] = config['antenna'].id
        if 'mixer_factor' in config.keys() and type(config['mixer_factor']) is GlobalVar:
            config['mixer_factor'] = config['mixer_factor'].id

    @staticmethod
    def create(name, config, equipment_id, run_time, major=True) -> Measure:
        config = {key: config[key] for key in config if key not in MeasureFactory.CONFIG_KEY_BLACK_LIST}

        q = db_session.query(Measure).filter(
            Measure.equipment_id == equipment_id,
            Measure.name == name
        )

        if q.count() > 0:
            raise ValueError()

        measure = Measure()
        measure.name = name

        # TODO: workaround
        MeasureFactory.apply_changes_not_mapped_in_orm(config=config)

        measure.config = jsonpickle.encode(config)
        measure.run_time = run_time
        measure.equipment_id = equipment_id
        measure.workstation_id = workstation.id
        measure.created_at = datetime.now()
        measure.major = major

        kernel.app.logger.debug("Try persist new measurement: %s" % jsonpickle.encode(measure))
        return measure

    @staticmethod
    def edit(name, config, equipment_id, run_time, measure_id, major=True) -> Measure:
        config = {key: config[key] for key in config if key not in MeasureFactory.CONFIG_KEY_BLACK_LIST}

        measure = db_session.query(Measure).get(measure_id)
        # TODO: workaround
        MeasureFactory.apply_changes_not_mapped_in_orm(config=config)

        measure.config = jsonpickle.encode(config)
        measure.run_time = run_time
        measure.equipment_id = equipment_id
        measure.workstation_id = workstation.id
        measure.created_at = datetime.now()
        if name is not None:
            measure.name = name
        measure.major = major
        kernel.app.logger.info("Try persist measurement[%s]: %s" % (measure.id, measure))

        return measure

    @staticmethod
    def edit_and_save(name, config, equipment_id, run_time, id, major=True):
        try:
            measurement = MeasureFactory.edit(
                name,
                config,
                equipment_id,
                run_time,
                id,
                major=major)
            db_session.merge(measurement)
            db_session.commit()
            kernel.app.logger.warning("Measurement %s edited and saved with id %s, configuration: %s" % (
                measurement.name,
                measurement.id,
                json.dumps(measurement.configuration, indent=4, sort_keys=True)
            ))
            return measurement
        except IntegrityError as e:
            db_session.act_sess().rollback()
            # flash(save_fail_message)
            raise PersistenceException(message='Mérés nem módosítható, már létezik mérés ezen a néven')

    @staticmethod
    def persist(measurement):
        try:
            # measurement = MeasureFactory.edit(name, config, equipment_id, run_time, id,
            #                                   major=major)
            db_session.merge(measurement)
            db_session.commit()
            kernel.app.logger.warning("Measurement %s edited and saved with id %s, configuration: %s" % (
                measurement.name,
                measurement.id,
                json.dumps(measurement.configuration, indent=4, sort_keys=True)
            ))
            return measurement
        except IntegrityError as e:
            db_session.act_sess().rollback()
            # flash(save_fail_message)
            raise PersistenceException(message='Mérés nem módosítható, már létezik mérés ezen a néven')

    @staticmethod
    def create_and_save(name, config, equipment_id, run_time, major=True):
        try:
            measurement = MeasureFactory.create(
                name=name,
                config=config,
                equipment_id=equipment_id,
                run_time=run_time,
                major=major
            )
            db_session.add(measurement)
            db_session.commit()
            kernel.app.logger.warning("Measurement %s created and saved with id %s, configuration: %s" % (
                measurement.name,
                measurement.id,
                json.dumps(measurement.configuration, indent=4, sort_keys=True)
            ))
            return measurement
        except IntegrityError as e:
            db_session.act_sess().rollback()
            raise PersistenceException(message='Nem hozható létre két azonos nevű mérés')
        except ValueError as e:
            raise PersistenceException(message='Nem hozható létre két azonos nevű mérés')

    @staticmethod
    def delete(measure_id):
        measurement = db_session.query(Measure).get(measure_id)
        db_session.delete(measurement)
        db_session.commit()
        kernel.app.logger.warning("Measurement %s[id=%s] deleted, configuration: %s." % (
            measurement.name,
            measurement.id,
            json.dumps(measurement.configuration, indent=4, sort_keys=True)
        ))
        return measurement

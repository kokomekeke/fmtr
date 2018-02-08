from datetime import datetime
import jsonpickle
import app
from app.models import Measure, db, db_session

kernel = app.kernel()
workstation = kernel.workstation


class MeasureFactory:
    print("measure factory")
    CONFIG_KEY_BLACK_LIST = ['name']

    @staticmethod
    def create(name, config, equipment_id, run_time):
        print("creating measures with measure factory")
        config = {key: config[key] for key in config if key not in MeasureFactory.CONFIG_KEY_BLACK_LIST}

        # print('create meas', name)
        measure = Measure()
        measure.name = name
        measure.config = jsonpickle.encode(config)
        measure.run_time = run_time
        measure.equipment_id = equipment_id
        measure.workstation_id = workstation.id
        measure.created_at = datetime.now()

        # print('create meas end', name)
        return measure

    @staticmethod
    def create_and_save(name, config, equipment_id, run_time,edit=False,measureobj = None):

        if not edit:
            print("creating and saving in measure factory")
            measurement = MeasureFactory.create(name, config, equipment_id, run_time)

            db_session.add(measurement)
        else:
            measurement = measureobj
        db_session.commit()

        return measurement

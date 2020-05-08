import psycopg2


class BackupDAO:
    @staticmethod
    def insert_measure(measure, dsn: str):
        from fmeter.models import (
            BackupState
        )

        connection = psycopg2.connect(dsn)
        cursor = connection.cursor()
        cursor.execute(f"""
            INSERT INTO measures (
                id,
                workstation_id,
                equipment_id,
                config,
                run_time,
                "name",
                major,
                created_at,
                can_be_deleted,
                backup_state
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
        """, (
            measure.id,
            measure.workstation_id,
            measure.equipment_id,
            measure.config,
            measure.run_time,
            measure.name,
            measure.major,
            measure.created_at,
            measure.can_be_deleted,
            BackupState.SUCCESS
        ))

        connection.commit()
        connection.close()
        print("INSERT DONE")

    @staticmethod
    def insert_measure_run(measure_run, dsn: str):
        from fmeter.models import (
            BackupState
        )

        connection = psycopg2.connect(dsn)
        cursor = connection.cursor()
        cursor.execute(f"""
            INSERT INTO measure_runs (
                id,
                start_at,
                measure_id,
                serialized_parameters,
                backup_state
            ) VALUES (%s, %s, %s, %s, %s);
        """, (
            measure_run.id,
            measure_run.start_at,
            measure_run.measure_id,
            measure_run.serialized_parameters,
            BackupState.DEFAULT
        ))
        connection.commit()
        connection.close()

    @staticmethod
    def insert_measure_result(measure_result, dsn: str):
        from fmeter.models import (
            BackupState
        )

        connection = psycopg2.connect(dsn)
        cursor = connection.cursor()
        cursor.execute(f"""
            INSERT INTO measure_results (
                id,
                measure_run_id,
                results,
                chart_data,
                serialized_additional_calculation,
                serialized_markers,
                created_at,
                backup_state
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
        """, (
            measure_result.id,
            measure_result.measure_run_id,
            measure_result.results,
            measure_result.chart_data,
            measure_result.serialized_additional_calculation,
            measure_result.serialized_markers,
            measure_result.created_at,
            BackupState.DEFAULT
        ))

        connection.commit()
        connection.close()

    @staticmethod
    def insert_schedule(schedule, dsn: str):
        from fmeter.models import (
            BackupState
        )

        connection = psycopg2.connect(dsn)
        cursor = connection.cursor()
        cursor.execute(f"""
            INSERT INTO schedules (
                id,
                job_id,
                measure_id,
                equipment_id,
                start_date,
                end_date,
                measure_time,
                "type",
                run_type,
                status,
                trigger_metadata,
                created_at,
                creator,
                backup_state
            ) VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
           """, (
            schedule.id,
            schedule.job_id,
            schedule.measure_id,
            schedule.equipment_id,
            schedule.start_date,
            schedule.end_date,
            schedule.measure_time,
            schedule.type,
            schedule.run_type,
            schedule.status,
            schedule.trigger_metadata,
            schedule.created_at,
            schedule.creator,
            BackupState.DEFAULT
        ))
        connection.commit()
        connection.close()

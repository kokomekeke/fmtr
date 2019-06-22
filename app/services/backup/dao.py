import psycopg2


class BackupDAO:
    @staticmethod
    def insert_measure(measure, dsn: str):
        from app.models import (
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
        from app.models import (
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
        from app.models import (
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
        from app.models import (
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


import sqlalchemy
from sqlalchemy import and_, func


def column_windows(session, column, windowsize):
    """Return a series of WHERE clauses against
    a given column that break it into windows.

    Result is an iterable of tuples, consisting of
    ((start, end), whereclause), where (start, end) are the ids.

    Requires a database that supports window functions,
    i.e. Postgresql, SQL Server, Oracle.

    Enhance this yourself !  Add a "where" argument
    so that windows of just a subset of rows can
    be computed.

    """

    def int_for_range(start_id, end_id):
        if end_id:
            return and_(
                column >= start_id,
                column < end_id
            )
        else:
            return column >= start_id

    q = session.query(
        column,
        func.row_number(). \
            over(order_by=column). \
            label('rownum')
    ). \
        from_self(column)
    if windowsize > 1:
        q = q.filter(sqlalchemy.text("rownum %% %d=1" % windowsize))

    intervals = [id for id, in q]

    while intervals:
        start = intervals.pop(0)
        if intervals:
            end = intervals[0]
        else:
            end = None
        yield int_for_range(start, end)


def windowed_query(q, column, windowsize):
    """"Break a Query into windows on a given column."""

    for whereclause in column_windows(
            q.session,
            column, windowsize):
        for row in q.filter(whereclause).order_by(column):
            yield row
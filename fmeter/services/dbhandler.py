import threading
from contextlib import contextmanager

from flask_sqlalchemy import SQLAlchemy
from .base import FlaskExtension


class DbHandler(FlaskExtension):
    sessions = dict()
    connections = dict()
    thread_names = dict()

    def __init__(self, app):
        FlaskExtension.__init__(self, app=app)

    @property
    def pool_size(self) -> int:
        """
        :return: Calculate thread count based on config settings
        """
        return self.app.config['SQLALCHEMY_POOL_SIZE'] + self.app.config['SQLALCHEMY_MAX_OVERFLOW']

    @property
    def db(self) -> SQLAlchemy:
        return self.app.extensions['db']  # type: SQLAlchemy

    def __getattr__(self, item):
        self.app.logger.debug(
            f"DbHandlerService serving db_session for {threading.current_thread().getName()} ( db_session.{item} )"
        )
        thread_id = threading.get_ident()
        self.app.logger.warning(
            f"SESSION CHECK: "
            f"thread_id={thread_id}, "
            f"thread_name={threading.current_thread().name}, "
            f"exists={thread_id in self.connections}, "
            f"connections={list(self.connections.keys())}"
        )
        if thread_id not in self.connections:  # Creating new session if previous one is not available
            self.app.logger.warning(
                f"OPEN SESSION: "
                f"thread_id={thread_id}, "
                f"thread_name={threading.current_thread().name}"
            )
            self.connections[thread_id] = self.db.engine.connect()
            self.sessions[thread_id] = self.make_new_session()
            self.thread_names[thread_id] = threading.current_thread().getName()

        def handle(*args, **kwargs):
            func = getattr(self.sessions[thread_id], item)
            ret = func(*args, **kwargs)
            return ret

        if hasattr(self.sessions[thread_id], item) and callable(getattr(self.sessions[thread_id], item)):
            return handle
        elif hasattr(self.sessions[thread_id], item):
            return getattr(self.sessions[thread_id], item)

    @contextmanager
    def context(self):
        """
        Provide a transactional scope around a series of operations.
        """
        connection = self.db.engine.connect()
        session = self.make_new_session(connection=connection)
        try:
            yield session
            session.commit()
        except BaseException:
            session.rollback()
            raise
        finally:
            session.close()
            connection.close()

    def make_new_session(self, connection=None):
        thread_id = threading.get_ident()

        if not connection:
            connection = self.connections[thread_id]

        session = self.db.create_scoped_session(
            options=dict(
                bind=connection,
                binds={}
            )
        )

        self.app.logger.debug(f"""
            [o] OPENED db_session in DbHandlerService:
             - thread id       {threading.get_ident()},
             - thread name     {threading.current_thread().getName()},
             - session object  {str(session)}

            Pool state: {len(self.connections)} / {self.pool_size}
        """)

        return session

    def act_sess(self):
        thread_id = threading.get_ident()
        if thread_id not in self.connections:
            self.app.logger.warning(
                f"OPEN SESSION: "
                f"thread_id={thread_id}, "
                f"thread_name={threading.current_thread().name}"
            )
            self.connections[thread_id] = self.db.engine.connect()
            self.sessions[thread_id] = self.make_new_session()

        return self.sessions[thread_id]



    def close_session(self, thread_id=None):
        """
        Close the DB session and connection belonging to the given thread.

        Calling this method multiple times for the same thread is safe.
        """

        if thread_id is None:
            thread_id = threading.get_ident()

        session_to_close = self.sessions.pop(thread_id, None)
        connection_to_close = self.connections.pop(thread_id, None)
        thread_name = self.thread_names.pop(thread_id, None)

        # The session may already have been closed.
        # This can happen if cleanup is triggered more than once.
        if session_to_close is None and connection_to_close is None:
            self.app.logger.debug(
                f"DB session already closed or not registered: "
                f"thread_id={thread_id}, "
                f"thread_name={threading.current_thread().name}"
            )
            return

        if session_to_close is not None:
            try:
                session_to_close.close()
            except Exception:
                self.app.logger.exception(
                    f"Failed to close DB session for thread {thread_id}"
                )

        if connection_to_close is not None:
            try:
                connection_to_close.close()
            except Exception:
                self.app.logger.exception(
                    f"Failed to close DB connection for thread {thread_id}"
                )

        self.app.logger.debug(
            f"""
            [x] CLOSED db_session in DbHandlerService:
             - thread id        {thread_id}
             - thread name      {thread_name or threading.current_thread().name}
             - session object   {session_to_close}

            Pool state: {len(self.connections)} / {self.pool_size}
            """
        )


    def close_all(self):
        """
        Closing all DB sessions
        """
        self.app.logger.info("closing all DB sessions...")
        for thread_id in list(self.sessions):
            self.close_session(thread_id)

    @staticmethod
    def query_property():
        return Query()

    @property
    def state(self) -> dict:
        return {
            'thread_names': self.thread_names,
            'pool_usage':   f"{len(self.connections)} / {self.pool_size}"
        }


class Query:

    def __get__(self, instance, owner):
        from fmeter.models import db_session
        query = db_session.act_sess().query_property()
        owner.query = query
        return owner.query

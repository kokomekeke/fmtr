import threading

from flask_sqlalchemy import SQLAlchemy
from .base import FlaskService


class DbHandlerService(FlaskService):
    sessions = dict()
    connections = dict()

    def __init__(self, app):
        FlaskService.__init__(self, app=app)

    def __str__(self):
        return "<DbHandlerService>"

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
            f"DbHandler serving db_session for {threading.current_thread().getName()} ( db_session.{item} )"
        )
        thread_id = threading.get_ident()

        if thread_id not in self.connections:  # Creating new session if previous one is not available
            self.connections[thread_id] = self.db.engine.connect()
            self.sessions[thread_id] = self.make_new_session()

        def handle(*args, **kwargs):
            func = getattr(self.sessions[thread_id], item)
            ret = func(*args, **kwargs)
            return ret

        if hasattr(self.sessions[thread_id], item) and callable(getattr(self.sessions[thread_id], item)):
            return handle
        elif hasattr(self.sessions[thread_id], item):
            return getattr(self.sessions[thread_id], item)

    def make_new_session(self):
        thread_id = threading.get_ident()

        connection = self.connections[thread_id]
        session = self.db.create_scoped_session(
            options=dict(
                bind=connection,
                binds={}
            )
        )

        self.app.logger.debug(f"""
            [o] OPENED db_session in DbHandler:
             - thread id       {threading.get_ident()},
             - thread name     {threading.current_thread().getName()},
             - session object  {str(session)}
             
            Pool state: {len(self.connections)} / {self.pool_size}
        """)

        return session

    def act_sess(self):
        thread_id = threading.get_ident()
        if thread_id not in self.connections:

            self.connections[thread_id] = self.db.engine.connect()
            self.sessions[thread_id] = self.make_new_session()

        return self.sessions[thread_id]

    def close_session(self, thread_id=threading.get_ident()):
        """
        Closing a DB session
        :param thread_id:
        """
        try:
            session_to_close = self.sessions[thread_id]
            session_to_close.close()
            del self.sessions[thread_id]

            self.connections[thread_id].close()
            del self.connections[thread_id]

            self.app.logger.debug(f"""
                [x] CLOSED db_session in DbHandler:
                 - thread id        {threading.get_ident()}
                 - thread name      {threading.current_thread().getName()}
                 - session object   {str(session_to_close)} 
            
                Pool state: {len(self.connections)} / {self.pool_size}
            """)

        except KeyError:
            thread_keys = list(self.connections.keys())
            self.app.logger.error(
                f"""
                    Failed to remove db_session! Thread id {thread_id} is not in DbHandler
                    DbHandler - thread[{ threading.get_ident() } - { threading.current_thread().getName() }]:
                        number of keys: {len(thread_keys)}
                        list of current thread keys: {thread_keys}
                """
            )

    def close_all(self):
        """
        Closing all DB sessions
        """
        self.app.logger.info("Closing all DB sessions...")
        for thread_id in list(self.sessions):
            self.close_session(thread_id)

    @staticmethod
    def query_property():
        return Query()

    @property
    def info(self) -> dict:
        return dict(
            pool_usage=f"{len(self.connections)} / {self.pool_size}"
        )


class Query:

    def __get__(self, instance, owner):
        from app.models import db_session
        query = db_session.act_sess().query_property()
        owner.query = query
        return owner.query

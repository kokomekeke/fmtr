import threading
import app


class DbHandler:

    sessions = dict()
    dbs = dict()
    app = None

    def __init__(self, _app):
        _app.logger.info("DbHandler created")
        self.app = _app

        # Calculate thread count based on config settings
        self.thread_count = self.app.config['SQLALCHEMY_POOL_SIZE'] + self.app.config['SQLALCHEMY_MAX_OVERFLOW']
        self.app.logger.info(f"DbHandler thread count set to {self.thread_count}")

    def __str__(self):
        return "<DbHandler>"

    @property
    def db_service(self):
        return app.kernel().service('db')  # type: SQLAlchemy

    def __getattr__(self, item):
        self.app.logger.debug(
            f"DbHandler serving db_session for {threading.current_thread().getName()} ( db_session.{item} )"
        )
        thread_id = threading.get_ident()

        if thread_id not in self.dbs:  # Creating new session if previous one is not available
            self.dbs[thread_id] = self.db_service.engine.connect()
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
        connection = self.dbs[thread_id]
        options = dict(bind=connection, binds={})
        session = self.db_service.create_scoped_session(options=options)

        self.app.logger.debug(f"""
            [o] OPENED db_session in DbHandler:
             - thread id       {threading.get_ident()},
             - thread name     {threading.current_thread().getName()},
             - session object  {str(session)}
             
            Pool state: {len(self.dbs)} / {self.thread_count}
        """)

        return session

    def act_sess(self):
        thread_id = threading.get_ident()
        if thread_id not in self.dbs:

            self.dbs[thread_id] = self.db_service.engine.connect()
            self.sessions[thread_id] = self.make_new_session()

        return self.sessions[thread_id]

    def close_session(self, thread_id=threading.get_ident()):
        """
        Closing a DB session
        :param thread_id:
        :return:
        """
        try:
            session_to_close = self.sessions[thread_id]
            session_to_close.close()
            del self.sessions[thread_id]

            self.dbs[thread_id].close()
            del self.dbs[thread_id]

            self.app.logger.debug(f"""
                [x] CLOSED db_session in DbHandler:
                 - thread id        {threading.get_ident()}
                 - thread name      {threading.current_thread().getName()}
                 - session object   {str(session_to_close)} 
            
                Pool state: {len(self.dbs)} / {self.thread_count}
            """)

        except KeyError:
            thread_keys = list(self.dbs.keys())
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
        Closing all DB sessions ( used by shutdown hook in kernel )
        :return:
        """
        self.app.logger.info("Closing DB sessions...")
        for thread_id in list(self.sessions):
            self.close_session(thread_id)

    @staticmethod
    def query_property():
        return Query()

    @property
    def pool_usage_info(self) -> str:
        """
        Pool usage information for the UI
        :return:
        """
        return f"{len(self.dbs)} / {self.thread_count}"


class Query:

    def __get__(self, instance, owner):
        from app.models import db_session
        query = db_session.act_sess().query_property()
        owner.query = query
        return owner.query

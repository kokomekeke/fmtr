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

    def __getattr__(self, item):
        self.app.logger.debug(
            f"DbHandler serving db_session for {threading.current_thread().getName()} ( db_session.{item} )"
        )
        thread_id = threading.get_ident()

        if thread_id not in self.dbs:
            db = app.kernel().service('db')
            connection = db.engine.connect()
            # options = dict(bind=connection, binds={})
            # session = db.create_scoped_session(options=options)
            # db.session = session

            self.dbs[thread_id] = connection
            self.sessions[thread_id] = self.make_new_session()
            # if threading.current_thread().getName() == 'MainThread':
            #     self.dbs[thread_id] = app.kernel().service('db')
            # else:
            #     self.dbs[thread_id] = SQLAlchemy(self.app)
            # # self.dbs[thread_id] = app.kernel().service('db')
            # self.sessions[thread_id] = self.make_new_session()

        def handle(*args, **kwargs):
            func = getattr(self.sessions[thread_id], item)
            ret = func(*args, **kwargs)
            return ret

        if hasattr(self.sessions[thread_id], item) and callable(getattr(self.sessions[thread_id], item)):
            return handle
        elif hasattr(self.sessions[thread_id], item):
            return getattr(self.sessions[thread_id], item)

    def make_new_session(self):
        db = app.kernel().service('db')
        thread_id = threading.get_ident()
        connection = self.dbs[thread_id]
        options = dict(bind=connection, binds={})
        session = db.create_scoped_session(options=options)

        self.app.logger.debug(f"""
        
            Opening db session
                thread[
                    id={threading.get_ident()},
                    name={threading.current_thread().getName()},
                    session={str(session)} 
                ]
            
                DbHandler pool state: {len(self.dbs)} / {self.thread_count}
                
        """)

        return session

    def act_sess(self):
        thread_id = threading.get_ident()
        if thread_id not in self.dbs:
            # self.dbs[thread_id] = app.kernel().service('db')

            db = app.kernel().service('db')
            connection = db.engine.connect()
            # options = dict(bind=connection, binds={})
            # session = db.create_scoped_session(options=options)
            # db.session = session

            self.dbs[thread_id] = connection

            self.sessions[thread_id] = self.make_new_session()

            # self.app.logger.warning("Accessing from worker thread %s" % threading.current_thread().getName())
            # if threading.current_thread().getName() == 'MainThread':
            #     self.dbs[thread_id] = app.kernel().service('db')
            # else:
            #     self.dbs[thread_id] = SQLAlchemy(self.app)
            # self.sessions[thread_id] = self.make_new_session()
            # self.app.logger.info("Get acting session %s" % self.sessions[thread_id])

        return self.sessions[thread_id]

    def close_session(self, thread_id = threading.get_ident()):
        try:
            current_session = self.sessions[thread_id]
            current_session.close()
            del self.sessions[thread_id]

            self.dbs[thread_id].close()

            del self.dbs[thread_id]

            self.app.logger.debug("Close session for thread id=%s, name=%s, session=%s (%s/%s)" % (
                threading.get_ident(),
                threading.current_thread().getName(),
                str(current_session),
                len(self.dbs),
                self.thread_count
            ))
        except KeyError:
            thread_keys = list(self.dbs.keys())
            self.app.logger.error(
                f"""
                    DB Session is not in dbhandler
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

print('IMPORT APP.DBHANDLER')

import threading

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import scoped_session
from sqlalchemy.orm import sessionmaker



import app


class DbHandler:
    # TODO: csak szemeteli a logot, milyen infromciótartalma van?
    # print("dbhandler class")
    sessions = {}
    dbs = {}
    app = None


    def __init__(self, app):
        self.app = app
        self.thread_count = self.app.config['SQLALCHEMY_POOL_SIZE'] + self.app.config['SQLALCHEMY_MAX_OVERFLOW']

    def __getattr__(self, item):
        self.app.logger.debug("getting attr in dbhandler: %s" % item)
        thread_id = threading.get_ident()



        if thread_id not in self.dbs:
            db = app.kernel().service('db')
            #print('trying to make connections')
            connection = db.engine.connect()
            #TODO count the connections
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
            #print('finish connections')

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
        # return session
        # db.session = session
        # session_factory = sessionmaker(
        #     bind=self.dbs[thread_id].engine.execution_options(
        #         # isolation_level="READ COMMITTED",
        #         # isolation_level="AUTOCOMMIT",
        #         echo=True,
        #         echo_pool=True
        #     ),
        #     expire_on_commit=True,
        #     autocommit=False,
        #     autoflush=True,
        #
        # )
        # sess = scoped_session(session_factory)


        self.app.logger.warning("Open session for thread id=%s, name=%s, session=%s (%s/%s)" % (
            threading.get_ident(),
            threading.current_thread().getName(),
            str(session),
            len(self.dbs),
            self.thread_count
        ))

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

            self.app.logger.warning("Close session for thread id=%s, name=%s, session=%s (%s/%s)" % (
                threading.get_ident(),
                threading.current_thread().getName(),
                str(current_session),
                len(self.dbs),
                self.thread_count
            ))
        except KeyError as keye:
            thread_keys = list(self.dbs.keys())
            self.app.logger.error("Session for thread id=%s, name=%s not in dbhandler, current keys (%s): %s." % (
                threading.get_ident(),
                threading.current_thread().getName(),
                len(thread_keys),
                thread_keys,
            ))
            # raise keye


    def close_all(self):
        for thread_id in list(self.sessions):
            self.close_session(thread_id)

    def query_property(self):
        return Query()


class Query:

    def __get__(self, instance, owner):
        from app.models import db_session
        query = db_session.act_sess().query_property()
        owner.query = query
        return owner.query

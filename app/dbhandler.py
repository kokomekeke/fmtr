import threading
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import scoped_session
from sqlalchemy.orm import sessionmaker
import logging
logging.basicConfig(format='%(asctime)s %(message)s', datefmt='%m/%d/%Y %I:%M:%S %p')

class DbHandler:
    print("dbhandler class")
    sessions = {}
    dbs = {}
    app = None

    def __init__(self, app):
        print("initing dbhandler")
        self.app = app

    def __getattr__(self, item):
        print("getting attr in dbhandler", item)
        thread_id = threading.get_ident()
        if thread_id not in self.dbs:
            self.dbs[thread_id] = SQLAlchemy(self.app)
            self.sessions[thread_id] = self.make_new_session()

        def handle(*args, **kwargs):
            print("handle in dbhandle")
            func = getattr(self.sessions[thread_id], item)
            ret = func(*args, **kwargs)
            return ret

        if hasattr(self.sessions[thread_id], item) and callable(getattr(self.sessions[thread_id], item)):
            return handle
        elif hasattr(self.sessions[thread_id], item):
            return getattr(self.sessions[thread_id], item)

    def make_new_session(self):
        print("MAKING NEW SESSION")
        logging.getLogger('app').debug("making new dbsession")
        thread_id = threading.get_ident()
        session_factory = sessionmaker(
            # bind=db.engine.execution_options(isolation_level="AUTOCOMMIT"),
            bind=self.dbs[thread_id].engine.execution_options(echo=True, echo_pool=True),
            expire_on_commit=True,
            autocommit=False, autoflush=True)
        sess = scoped_session(session_factory)
        print("RETURNING SESSION")
        return sess

    def act_sess(self):
        print("acting session in dbhandler")
        thread_id = threading.get_ident()
        if thread_id not in self.dbs:
            self.dbs[thread_id] = SQLAlchemy(self.app)
            self.sessions[thread_id] = self.make_new_session()

        return self.sessions[thread_id]

    def query_property(self):
        print("quering property with the qeuery class")
        return Query()


class Query:
    print("query class")
    def __get__(self, instance, owner):
        print("__get__ in query class")
        from app.models import db_session
        query = db_session.act_sess().query_property()
        owner.query = query
        return owner.query

import app
from app.label_map import TypeLabelMap
from app.models import Antenna, GlobalVar

print('IMPORT APP.FORMS')

__all__ = ['login_form', 'register_form']


# TODO: csak szemeteli a logot, milyen infromciótartalma van?
# print("init in forms")


def antennas(measurement_slug):
    """
    :param measurement_slug:
    :return:
    """

    def query_factory():
        kernel = app.kernel()
        measure = kernel.service(measurement_slug)  # type: MeasureFieldStrengthESMB
        q = measure.equipment_db.antennas
        kernel.app.logger.info('%s get %s antennas' % (measure.equipment_db.slug, q))
        return q

    return query_factory


def mixers(measurement_slug):
    def query_factory():
        kernel = app.kernel()
        sess = kernel.service("db").session
        mixer_value = sess.query(GlobalVar)
        # mixer_value=mixerek[0].k_factor
        # print('mixer value:'+str(mixer_value))
        kernel.app.logger.info('%s get %s mixer value' % (measurement_slug, mixer_value))
        return mixer_value

    return query_factory

def name_of_form_factory(measurement_slug):
    return measurement_slug + '_form_factory'

import fmeter
from fmeter.label_map import TypeLabelMap
from fmeter.models import Antenna, GlobalVar

__all__ = ['login_form', 'register_form']


# TODO: csak szemeteli a logot, milyen infromciótartalma van?
# print("init in forms")


def antennas(measurement_slug):
    """
    :param measurement_slug:
    :return:
    """

    def query_factory():
        kernel = fmeter.get_kernel()
        measure = kernel.service(measurement_slug)
        q = measure.equipment_db.antennas
        kernel.app.logger.info('%s get %s antennas' % (measure.equipment_db.slug, q))
        return q

    return query_factory


def mixers(variable_slug):
    def query_factory():
        kernel = fmeter.get_kernel()
        sess = kernel.service("db").session
        mixer_value = sess.query(GlobalVar).filter_by(slug=variable_slug)
        # mixer_value=mixerek[0].k_factor
        # print('mixer value:'+str(mixer_value))
        kernel.app.logger.info('%s get %s mixer value' % (variable_slug, mixer_value))
        return mixer_value

    return query_factory

def name_of_form_factory(measurement_slug):
    return measurement_slug + '_form_factory'

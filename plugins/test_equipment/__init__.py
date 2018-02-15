from flask import Blueprint

# from plugins.test_equipment import equipments
# from plugins.test_equipment import measures
# from plugins.test_equipment import forms
# from plugins.test_equipment import controllers
from app.label_map import labels

MEASUREMENT_SLUG = 'test_equipment'
MEASUREMENT_FORM_FACTORY = MEASUREMENT_SLUG + '_form_factory'
MEASUREMENT_EQUIPMENT = MEASUREMENT_SLUG + '_eq'
blueprint = Blueprint(
    'plugins.' + MEASUREMENT_SLUG,
    __name__,
    template_folder='./templates'
)
MEASUREMENT_LABELS = {
    'start_f': 'Start frekvencia',
    'stop_f': 'Stop frekvencia',
    'rbw_f': 'RBW',
    'vbw_f': 'VBW',
    'vbw_mode_f': 'VBW mód',
    'det_f': 'Detektor',
    'avg_f': 'Átlagolási szám',
    'no_val_f': 'Pontszám',
    'interval': 'Mérés hossza',
    'period': 'Mintavételi idő',
    'antenna': 'Antenna típus',
    'tracemode_f': 'Kijelző mód',
    'ref_level_f': 'Referencia szint',
    'avg_time_f': 'Átlagolási idő',
    'avg_stat': 'AVG stat',
    'avg_mode_f': 'Átlagolási mód',
    'ip_addr_f': 'IP cím',
    'port_f': 'Port szám',
    'k_factor': 'K factor',
    'sweep_time': 'Sweepelési idő',
    'auto_export': 'Export ha kész',
}
labels[MEASUREMENT_SLUG] = MEASUREMENT_LABELS
print('IMPORTING PLUGINS.TEST_EQUIPMENT(slug=%s, from_factory=%s, equipment=%s)' % (
    MEASUREMENT_SLUG, MEASUREMENT_FORM_FACTORY, MEASUREMENT_EQUIPMENT))

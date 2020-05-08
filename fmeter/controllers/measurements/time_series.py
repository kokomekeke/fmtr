import json
import os
import threading
import traceback
from datetime import datetime
from flask import (
    Blueprint,
    jsonify,
    render_template,
    request,
    abort
)
from sqlalchemy import desc, asc
from sqlalchemy import func
from flask_babel import _

import fmeter

from fmeter.label_map import LabelMap
from fmeter.models import (
    Measure,
    MeasureResult,
    MeasureRun,
    db_session,
)

MINOR_MEASUREMENT_NAME = 'Segédmérés "%s" méréshez'

PER_PAGE = 10

blueprint = Blueprint(
    name='measurements.timeseries',
    import_name=__name__,
    template_folder='../../templates'
)

scheduled_success_message = 'Mérés sikeresen mentve és ütemezve.'
scheduled_fail_message = 'Mérés ütemezése sikertelen.'
scheduled_permission_fail_message = 'Nincs joga a mérés futtatásához.'
save_permission_fail_message = "Nincs joga a mérés módosításához!"
save_success_message = 'Mérés sikeresen mentve.'
delete_success_message = 'Mérés "%s" törölve.'
create_success_message = 'Mérés "%s" létrehozva.'
save_fail_message = 'A mérés bementeinek mentése sikertelen!'
delete_fail_message = 'A mérés törlése sikertelen!'
measurement_not_editable_message = "Nem szerkeszthető olyan mérés ami fut"
export_date_error_message = 'A szűrés záró dátuma nem lehet nagyobb mint a kezdő.'

socket = fmeter.get_kernel().socketio
kernel = fmeter.get_kernel()

measurement_slug_time_series_map = {
    'fft_frequency_corr':       "freq_error",
    'frequency_ek_fft':         "seek_level",
    'field_strength_ek':        "median",
    'esmb_fft_frequency_corr':  "freq_error",
    'field_strength_esmb_fft':  "seek_level",
    'field_strength_esmb':      "median",
    'gps_request':              "locked",
    'occupancy_hp':             "sweep_time",
    'field_strength_hp':        "median",
    'narda':                    "sweep_time",
    'duodem':                   "max_index",
    'urh_band_measure_hp':      "obw_val",
    'esmb_urh':                 "esmb_median",
    'sat_tandberg':             "signal_level"
}


@blueprint.route("/timeseries/<int:measure_id>/", methods=['GET'])
def time_series(measure_id):
    measure_entity = db_session.query(Measure).get(measure_id)

    # first_measure_result = db_session.query(MeasureResult).filter(
    #     MeasureRun.measure_id == measure_id
    # ).one_or_none()
    #
    # try:
    #     measurement_unit = first_measure_result.additional_calculation_data(
    #         measurement_slug_time_series_map[measure_entity.equipment.slug]
    #     )
    #     measurement_unit = measurement_unit.split(" ")[-1] if measurement_unit else ""
    # except:
    #     measurement_unit = None

    from bokeh.resources import INLINE

    return render_template(
        'measurements/timeseries.html',
        measure=measure_entity,
        additionalCalculationLabels=json.dumps(LabelMap.get_labels("additional_calculations")),
        measureDataToDraw=measurement_slug_time_series_map[measure_entity.equipment.slug],
        measureUnitName=json.dumps(LabelMap.get_labels("additional_calculations_units")),
        bokeh_res=INLINE.render()
    )


@blueprint.route("/api/time_series/<int:measure_id>/<string:key>", methods=['GET'])
def api_time_series_v3(measure_id, key):
    """
    :param measure_id:
    :param key:
    :return: time_series data in JSON format
    """
    begin = datetime.strptime(request.args.get('begin'), '%Y-%m-%d %H:%M:%S')
    end = datetime.strptime(request.args.get('end'), '%Y-%m-%d %H:%M:%S')
    measure_entity = db_session.query(Measure).get(measure_id)  # type: Measure

    # DUODEM only fetch last results
    if measure_entity.equipment.slug == 'duodem' and key in [
        'itu_calc_max',
        'max_index',
        'esmb_median',
        'calc_over',
        'max_pilot_index',
        'max_rds_index'
    ]:
        measure_runs = measure_entity.get_measure_runs_by_interval(begin, end)
        measure_results = list(filter(None, [measure_run.last_result for measure_run in measure_runs]))

    elif measure_entity.equipment.slug == 'esmb_urh' and key in [
        'offset_freq_avg',
        'bandw_avg',
        'median'
    ]:
        measure_runs = measure_entity.get_measure_runs_by_interval(begin, end)
        measure_results = list(filter(None, [measure_run.last_result for measure_run in measure_runs]))

    else:
        measure_results = measure_entity.get_measure_results_by_interval(begin, end)

    def value(d):
        if d is None:
            return d

        if d == 'None':
            return None

        if measure_entity.equipment.slug == "gps_request":
            return 1 if d == "IGEN" else 0
        else:
            return float(d.split(' ')[0])

    return jsonify({
        'label':                LabelMap.get_label('additional_calculations', key),
        'type':                 'line',
        'fill':                 False,
        'lineTension':          0,
        'pointRadius':          0,
        'pointBorderWidth':     0,
        'borderWidth':          1,
        'pointBorderColor':     'transparent',
        'pointBackgroundColor': 'transparent',
        'borderColor':          'rgba(0, 76, 153, 0.9)',
        'data': [{
            'x': datetime.strftime(r.created_at, '%Y-%m-%d %H:%M:%S'),
            'y': value(r.additional_calculation_map.get(key, None))
        } for r in measure_results]
    })


@blueprint.route("/api/timeseries/<int:measure_id>/", methods=['POST'])
def api_time_series(measure_id):
    request_payload = request.get_json()

    begin = datetime.strptime(request_payload['begin'], '%Y-%m-%d %H:%M:%S')
    end = datetime.strptime(request_payload['end'], '%Y-%m-%d %H:%M:%S')
    dataset_name = request_payload['keys']

    measure_entity = db_session.query(Measure).get(measure_id)  # type: Measure

    q = db_session.query(MeasureResult).join(MeasureRun).join(Measure).filter(*[
        MeasureRun.measure_id == measure_entity.id,
        MeasureRun.start_at >= begin,
        MeasureRun.start_at <= end
    ]).order_by(asc(MeasureResult.created_at))

    q = db_session.query(MeasureRun).join(MeasureRun).join(Measure).filter(*[
        MeasureRun.measure_id == measure_entity.id,
        MeasureRun.start_at >= begin,
        MeasureRun.start_at <= end
    ]).order_by(asc(MeasureResult.created_at))

    lasts = []
    for item in q:
        lasts.append(item.last_result)

    fmeter.get_kernel().app.logger.info(
        'Filtered time series for measure[%s:%s] with %s results: %s',
        measure_entity.equipment.slug,
        measure_entity.name,
        q.count(),
        json.dumps(request_payload),
    )

    def value(d):
        if d is None:
            return d

        if d == 'None':
            return None

        if measure_entity.equipment.slug == "gps_request":
            return 1 if d == "IGEN" else 0
        else:
            return float(d.split(' ')[0])

    data_sets = [
        dict(
            label=LabelMap.get_label('additional_calculations', d),
            type='line',
            fill=False,
            lineTension=0,
            pointRadius=0,
            pointBorderWidth=0,
            borderWidth=1,
            pointBorderColor='transparent',
            pointBackgroundColor='transparent',
            borderColor='rgba(0, 76, 153, 0.9)',
            data=[dict(
                x=datetime.strftime(r.created_at, '%Y-%m-%d %H:%M:%S'),
                y=value(r.additional_calculation_map.get(d, None))
            ) for r in q]
        ) for d in dataset_name
    ]

    if measure_entity.equipment.slug == 'duodem':
        for d in data_sets:
            for x in d['data']:
                if x['y'] == 0:
                    d['data'].remove(x)

    return jsonify(data_sets)


@blueprint.route("/api/timeseries-wf/<int:measure_id>/", methods=['POST'])
def api_timeseries_wf(measure_id):
    """
    # TODO: Beta code integrate
    :param measure_id:
    :return:
    """
    # TODO: make it paginated

    import numpy as np
    import colorcet
    from bokeh.plotting import figure, show, output_file, ColumnDataSource
    from bokeh.models import HoverTool
    from bokeh.models import CustomJSHover, ColorBar
    from bokeh.models.ranges import Range1d
    from bokeh.models import FuncTickFormatter
    # from bokeh.models import SingleIntervalTicker
    from bokeh.models import LinearAxis
    from bokeh.models.mappers import LinearColorMapper

    timeseries_params = request.get_json()
    begin = datetime.strptime(timeseries_params['begin'], '%Y-%m-%d %H:%M:%S')
    end = datetime.strptime(timeseries_params['end'], '%Y-%m-%d %H:%M:%S')

    # dataset_name = timeseries_params['keys']
    measure_entity = db_session.query(Measure).get(measure_id)  # type: Measure

    q = measure_entity.get_measure_results_by_interval(begin, end)

    # q = db_session.query(MeasureResult).join(MeasureRun).join(Measure).filter(*[
    #     MeasureRun.measure_id == measure_entity.id,
    #     MeasureRun.start_at >= begin,
    #     MeasureRun.start_at <= end
    # ]).order_by(asc(MeasureResult.created_at))

    kernel.app.logger.info(
        'Filtered timeseries for measure[%s:%s] with %s results: %s',
        measure_entity.equipment.slug,
        measure_entity.name,
        q.count(),
        json.dumps(timeseries_params),

    )

    if q.count() == 0:
        abort(422)

    array = []
    y_labels = []
    for i in q.all():
        y_labels.append(datetime.fromtimestamp(i.data['time']).strftime('%Y-%m-%d %H:%M:%S'))
        array.append([int(b) for b in i.data['result'].split(",")])

    array.reverse()
    d = np.array(array)

    if timeseries_params['autoscale']:
        FROM = min(map(min, array))
        TO = max(map(max, array))
    else:
        FROM = int(timeseries_params['from'])
        TO = int(timeseries_params['to'])

    p = figure(tools="pan,wheel_zoom,box_zoom,reset,crosshair,save")

    overrides = {}
    i = 0
    y_labels.reverse()
    for label in y_labels:
        overrides[i] = label
        i += 1

    p.yaxis.major_label_overrides = overrides
    p.sizing_mode = 'scale_width'

    # Zero padding
    p.x_range.range_padding = p.y_range.range_padding = 0

    y_to_datetime_mapping = CustomJSHover(code=f""" 
            const datetimeLookup = {json.dumps(y_labels)};
            return datetimeLookup[(special_vars.y | 0)];
    """)

    freq_formatter = CustomJSHover(code=""" 
             function mapFnc( x,  in_min,  in_max,  out_min,  out_max){
               return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min;
             }

             return `${Math.round(mapFnc(special_vars.x, 0, %d, %d, %d)).toLocaleString('hu-HU')} Hz`;
     """ % (max([len(l) for l in array]),
            measure_entity.configuration['start_f'],
            measure_entity.configuration['stop_f'])
                                   )

    color_bar = ColorBar(color_mapper=LinearColorMapper(
                    low=FROM,
                    high=TO,
                    palette=colorcet.b_rainbow_bgyr_35_85_c73
                ), width=16, location=(0, 0))

    p.add_layout(color_bar, 'right')

    if measure_entity.equipment.slug == 'urh_band_measure_hp':
        source = ColumnDataSource(data=dict(
            image=[d],
            x=list(range(0, 6001))
        ))

        p.image(
            'image',
            source=source,
            x=0,
            y=0,
            dw=max([len(l) for l in array]),
            dh=len(array),
            color_mapper=LinearColorMapper(
                low=FROM,
                high=TO,
                palette=colorcet.b_rainbow_bgyr_35_85_c73
            )
        )

        p.add_tools(HoverTool(
            tooltips=[
                ("Frekvencia", "@x{custom}"),
                ("Időbélyeg", "@image{custom}"),  # TODO nincs oka hogy image-t hasznaljuk
                ("Jelszint", "@image dBuV")
            ],
            formatters=dict(
                x=freq_formatter,
                image=y_to_datetime_mapping
            )
        ))

    else:
        source = ColumnDataSource(data=dict(
            image=[d],
            x=list(range(0, 6001))
        ))

        p.image(
            'image',
            source=source,
            x=0,
            y=0,
            dw=6001,
            dh=len(array),
            color_mapper=LinearColorMapper(
                low=FROM,
                high=TO,
                palette=colorcet.b_rainbow_bgyr_35_85_c73
            )
        )

        p.add_tools(HoverTool(
            tooltips=[
                ("Frekvencia", "@x{custom}"),
                ("Időbélyeg", "@image{custom}"),  # TODO nincs oka hogy image-t hasznaljuk
                ("Jelszint", "@image dBuV/m")
            ],
            formatters=dict(
                x=freq_formatter,
                image=y_to_datetime_mapping
            )
        ))
    p.xaxis.visible = None

    p.extra_x_ranges = dict(
        hz_range=Range1d(measure_entity.configuration['start_f'], measure_entity.configuration['stop_f'])
    )

    p.add_layout(
        LinearAxis(
            axis_label="Frekvencia [ Hz ]",
            x_range_name='hz_range',
            formatter=FuncTickFormatter(code="return `${tick} Hz`")
        ),
        place='below'
    )

    p.toolbar.logo = None
    # output_file("image.html", title="wf")
    # show(p)  # open a browser

    from bokeh.embed import components

    script, div = components(p, wrap_script=False)
    return jsonify({
        'bokehVersion': '1.1.0',
        'div': div,
        'script': script
    })
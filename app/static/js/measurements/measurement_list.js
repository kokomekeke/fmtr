

class MeasurementList{

    constructor(measure_record_selector, schedules_endpoint_pattern, schedule_record_template){
        this.schedules_endpoint_pattern = schedules_endpoint_pattern;
        this.schedule_record_template = schedule_record_template;
        this.measureRecordElements = $(measure_record_selector);

        this.scheduleRefreshInterval = setInterval(this.startScheduleRefresh.bind(this), 10000);
    }

    startScheduleRefresh(){
        let t = this;
        t.measureRecordElements.each(function(){
            t.updateScheduleList($(this).data('measure-id'));
        })
    }

    getMeasureRecordElement(measure_id){
        return this.measureRecordElements.filter('#measure-' + measure_id)
    }

    addScheduleRecord(parent, data){
        // TODO: triger_metadata dupla stringelés kiszedése backenden
        data.trigger_metadata_parsed = JSON.parse(data.trigger_metadata)
        let values = {
            'id': data.id,
            'start_date': formatDate(new Date(data.start_date.replace('GMT', ''))),
            'end_date': (data.type === 'infinite'? 'Végtelen' : formatDate(new Date(data.end_date.replace('GMT', '')))),
            'next_run_time': data.next_run_time ? formatDate(new Date(data.next_run_time.replace('GMT', ''))) : 'Never',
            'type': (data.type === 'date'? 'Exact date' : (data.type === 'infinite' ? 'Végtelen': 'Periodical')),
            'type_meta': data.type === 'date' ? '' : data.trigger_metadata_parsed.period_value+' '+data.trigger_metadata_parsed.period_unit,
            'run_type': capitalize(data.run_type),
            'status': (data.status ? 'Enabled' : 'Disabled' ),
        };

        let record = this.schedule_record_template;

        for(let key in values){
            let regexp = new RegExp('__' + key + '__', 'g');
            record = record.replace(regexp, values[key]);
        }

        record = $(record);
        parent.append(record);

        if(data.deleteable){
            record.find('form.delete').removeClass('hidden');
        }
        if(data.statusable){
            let statusForm = record.find('form.status');
            statusForm.removeClass('hidden');

            if(data.status){
                statusForm.find('input').val('0');
                statusForm.find('button').text('Disable').removeClass('btn-succes').addClass('btn-danger');
            }else{
                statusForm.find('input').val('1');
                statusForm.find('button').text('Enable').removeClass('btn-danger').addClass('btn-success');
            }

        }
    }

    updateScheduleList(measure_id){
        let schedulesTable = this.getMeasureRecordElement(measure_id).find('.schedules table tbody');

        let endpoint = this.schedules_endpoint_pattern.replace('__id__', measure_id);
        $.get(endpoint, [], (response) => {
            schedulesTable.empty();

            for(let key in response['schedules']){
                if(response['schedules'][key]['run_type'] !== 'immediate'){
                    this.addScheduleRecord(schedulesTable, response['schedules'][key]);
                }
            }

        }, 'json');
    }

}

Object.assign(MeasurementList.prototype, general_chartable);
Object.assign(MeasurementList.prototype, base_initiable);
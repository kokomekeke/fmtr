class MeasurementList{

    constructor(measure_record_selector, schedules_endpoint_pattern, schedule_edit_endpoint_pattern){
        this.schedules_endpoint_pattern = schedules_endpoint_pattern;
        this.schedule_edit_endpoint_pattern = schedule_edit_endpoint_pattern;
        this.measureRecordElements = $(measure_record_selector);

        this.init();
    }

    init(){
        this.startScheduleRefresh();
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

    getEndpoint(measure_id) {
        let endpoint = this.schedules_endpoint_pattern.replace('__id__', measure_id);
        return endpoint;
    }

    getScheduleEditEndpoint(schedule_id) {
        let endpoint = this.schedule_edit_endpoint_pattern.replace('__id__', schedule_id);
        return endpoint;
    }

    addScheduleRecord(parent, data){
        let self = this;
        let data_id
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
            'status': (data.status ? 'Enabled' : 'Disabled' )
        };
        let endpoint = this.getScheduleEditEndpoint(data.id);

        
        let table_row_template = `<tr>
                                    <td>${values.start_date}</td>
                                    <td>${values.end_date}</td>
                                    <td>${values.next_run_time}</td>
                                    <td>${values.type}
                                            <br>
                                            <small>${values.type_meta}</small>
                                    </td>
                                    <td>${values.run_type}</td>
                                    <td>${values.status}</td>
                                    <td class="text-center">
                                        <div class="btn-group-vertical" role="group">
                                            <button id="modify_schedule_${values.id}" data-schedule-action="${endpoint}" schedule="${values.id}" class="btn btn-primary btn-xs">Módosítás</button>
                                            <form action="/schedule/${values.id}" class="inline-form delete" method="POST" onsubmit="return confirm('Biztosan szeretné törölni?')">
                                                <input type="hidden" name="_method" value="DELETE" />
                                                <button type="submit" class="btn btn-danger btn-xs">Törlés</button>
                                            </form>
                                            <script>

                                            </script>
                                        </div>
                                    </td>
                                </tr>`;


        let record = $(table_row_template);
        parent.append(record);

        let scheduleHandler = new ScheduleHandler(
            $('button[data-schedule-action]'),
            '#schedule-modal',
            '#schedule-form',
            function (button, modal, form) {
                return button.data('schedule-action');
            });
        scheduleHandler.on('ajax_success', function (data) {
                console.log('scheduleajax success', data.response);
                self.updateScheduleList(data.response.measure_id);
        });

        let modifyButton = document.getElementById('modify_schedule_' + values.id);
        modifyButton.onclick = function()  {
            console.log('Modify schedule', values);
            scheduleHandler.setModel(values);
        };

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

        let endpoint = this.getEndpoint(measure_id);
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
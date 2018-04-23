class QueueWidget {

    constructor(measure_name, element, socket) {
        this.measure_name = measure_name;
        this.element = element;
        this.e = $(this.element);
        this.socket = socket;

        this.template =
                        /*<th>Schedule Time</th>*/
            `<div class="queue-widget panel panel-default">
                  <div class="panel-heading">Mérési sor</div>
                    <table class="table table-striped table-hover">
                        <thead>
                        <th>Prioritás</th>
                        <th>Mérés neve</th>
                        <th>Futás típusa</th>
                        <th>Aktuális státusz</th>
                        </thead>
                        <tbody>
                        </tbody>
                    </table>
                </div>`;
                
    }

    init() {
        this.initWidget();
        this.initStream();
    }

    initWidget() {
        this.e.html(this.template);
    }

    initStream() {
        let t = this;

        this.socket.on('process_queue_' + this.measure_name, function (data) {
            t.e.find('tbody').html('');
            if (typeof data.running_job !== 'undefined') {
                t.handleRunningJob(data.running_job);

                var event = new CustomEvent("current_meas_state_changed", {
                    compose: true,
                    bubbles: true,
                    detail: { job_running: data.running_job !== null }
                });
                dispatchEvent(event);
            }

            if (typeof data.queue !== 'undefined') {
                t.handleQueueElements(data.queue);
            }
        });
    }

    getRow(priority, run_type, status, job) {
        console.debug('Queue update', priority, run_type, status, job);
        let start_date = new Date(job.schedule.start_date);
        let ret = '<tr><td>'+priority+'<td>' + job.measure_name + '</td>' +
            '</td><td>'+(run_type=='immediate'?'Manual':'Scheduled')+'</td>' +
/*
            '<td'+(start_date < Date.now() && status=='pending' ? ' class="job-late"' : '')+'>'+(start_date.getHours()+':'+start_date.getMinutes()+':'+
            start_date.getSeconds())+'</td>' +
*/
            '<td>'+
            (status=='running'?'<span class="status-running"></span> Running':'<span class="status-pending"></span> Pending');

        ret += '</td><td><form method="post" action="/job/kill"><input type="hidden" name="schedule_id" value="'+job.schedule_id+'"><button class="btn btn-default btn-xs">Leállít</button></form></td></tr>';
        return ret;
    }

    handleRunningJob(running_job) {
        if (running_job !== null) {
            this.e.find('tbody').prepend(this.getRow(1, running_job.run_type, 'running', running_job));
        }
    }

    handleQueueElements(queue) {
        if (queue !== null && queue.length > 0) {
            let in_queue = parseInt(this.e.find('tbody tr').length);
            for(let i in queue) {
                this.e.find('tbody').append(this.getRow(in_queue + parseInt(i) + 1, queue[i].run_type, 'pending', queue[i]));
            }
        }
    }
}
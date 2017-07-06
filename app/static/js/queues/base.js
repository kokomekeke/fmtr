class QueueWidget {

    constructor(measure_name, element, socket) {
        this.measure_name = measure_name;
        this.element = element;
        this.e = $(this.element);
        this.socket = socket;

        this.template =
                        /*<th>Schedule Time</th>*/
            `<div class="queue-widget panel panel-default">
                  <div class="panel-heading">Queue</div>
                    <table class="table table-striped table-hover">
                        <thead>
                        <th>Priority</th>
                        <th>Measure Name</th>
                        <th>Run Type</th>
                        <th>Status</th>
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
            }

            if (typeof data.queue !== 'undefined') {
                t.handleQueueElements(data.queue);
            }
        });
    }

    getRow(priority, run_type, status, job) {
        let start_date = new Date(job.schedule.start_date);
        console.log(start_date);
        let ret = '<tr><td>'+priority+'<td>develop in progress</td>' +
            '</td><td>'+(run_type=='immediate'?'Manual':'Scheduled')+'</td>' +
/*
            '<td'+(start_date < Date.now() && status=='pending' ? ' class="job-late"' : '')+'>'+(start_date.getHours()+':'+start_date.getMinutes()+':'+
            start_date.getSeconds())+'</td>' +
*/
            '<td>'+
            (status=='running'?'<span class="status-running"></span> Running':'<span class="status-pending"></span> Pending');

        ret += '</td></tr>';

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
                console.log(queue[i]);
                this.e.find('tbody').append(this.getRow(in_queue + parseInt(i) + 1, queue[i].run_type, 'pending', queue[i]));
            }
        }
    }

}
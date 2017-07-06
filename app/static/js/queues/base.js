class QueueWidget {

    constructor(measure_name, element, socket) {
        this.measure_name = measure_name;
        this.element = element;
        this.e = $(this.element);
        this.socket = socket;

        this.template =
            `<div class="queue-widget panel panel-default">
                  <div class="panel-heading">Queue</div>
                  <div class="panel-body">
                    <table class="table table-bordered table-striped">
                        <thead>
                        <th>Priority</th>
                        <th>Run Type</th>
                        <th>Status</th>
                        </thead>
                        <tbody>
                        </tbody>
                    </table>
                  </div>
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

    getRow(priority, run_type, status) {
        return '<tr><td>'+priority+'</td><td>'+(run_type=='immediate'?'Manual':'Scheduled')+'</td><td>'+
            (status=='running'?'<span class="status-running"></span> Running':'<span class="status-pending"></span> Pending')+'</td></tr>';
    }

    handleRunningJob(running_job) {
        if (running_job !== null) {
            this.e.find('tbody').prepend(this.getRow(1, running_job.run_type, 'running'));
        }
    }

    handleQueueElements(queue) {
        if (queue !== null && queue.length > 0) {
            let in_queue = parseInt(this.e.find('tbody tr').length);
            for(let i in queue) {
                this.e.find('tbody').append(this.getRow(in_queue + parseInt(i) + 1, queue[i].run_type, 'pending'));
            }
        }
    }

}
class QueueWidget {

    constructor(que_id, measure_name, element, socket) {
        this.que_id = que_id;
        this.measure_name = measure_name;
        this.element = element;
        this.e = $(this.element);
        this.socket = socket;

        this.queu_msg_template = 
            `<div class="alert [[TYPE]] alert-dismissible">
                <a href="#" class="close" data-dismiss="alert" aria-label="close">&times;</a>
                [[MSG]]
            </div>`

        this.template =
          `<alert></alert>
           <div class="queue-widget panel panel-default">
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

        this.updateResultsEvent = new CustomEvent("updateResultsEvent", { compose: true, bubbles: true, detail: {
        }});
                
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

        this.socket.on('process_queue_' + this.que_id, function (data) {
            t.e.find('tbody').html('');
            /* TODO: lehet hogy nem a legoptimalisabb helyen van eldobva,
                illetve mindent frissitunk, jo lenne csak measure id alapjan
                csak azt a paginatort... */
            dispatchEvent(t.updateResultsEvent);
            if (typeof data.running_job !== 'undefined') {
                t.handleRunningJob(data.running_job);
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

        ret += '</td><td><a onclick="queue.handleJobKill('+job.schedule.id+')" class="btn btn-default btn-xs">Leállít</button></a></td></tr>';
        return ret;
    }

    handleRunningJob(running_job) {
        if (running_job !== null) {
            this.e.find('tbody').prepend(this.getRow(1, running_job.run_type, 'running', running_job));
        }
    }

    handleJobKill(id) {
        let t = this;
        $.ajax({
            type: "POST",
            url: "/job/kill/"+id
        }).done( function (data) {
            t.e.find('alert').html(t.queu_msg_template
                                    .replace("[[TYPE]]", data.msg_class)
                                    .replace("[[MSG]]", data.message));
        });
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
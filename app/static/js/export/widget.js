class ExportWidget {

    constructor(init_settings) {
        this.export_div = init_settings.export_div
        this.socket = init_settings.socket;
        this.export_endpoint = init_settings.export_endpoint;
        this.filter_endpoint = init_settings.filter_endpoint;
        this.cancel_endpoint = init_settings.cancel_endpoint;
        this.local_storage_addr = init_settings.local_storage_addr;
        this.all_true_checkbox = init_settings.all_true_checkbox;

        /* TextAreaLog buffer size ( rows ) */
        this.maxRowNum = 15;

        /* Elements */
        this.elements = {
            filter_button: this.export_div.find("#buttonFilter"),
            export_form: this.export_div.find("#export_form"),
            export_checkboxes: document.getElementsByClassName("export-check-box"),
            date_from: this.export_div.find("#from"),
            date_to: this.export_div.find("#to"),
            generate_images_chechkbox: document.getElementById("generate_images"),
            concat_measures_chechkbox: document.getElementById("concat_measures"),
            filter_to_filename_checkbox: document.getElementById("filter_to_filename"),
            alerts: document.getElementById("export_alert"),
            export_progress_box: document.getElementById("export_progress_box"),
            pbar: document.getElementById("progress_bar"),
            export_log: document.getElementById("export_log")
        };

        /* progress indication */
        this.runs = {
            finished: 0,
            all: 0
        };
    }

    init() {
        let t = this;
        console.log("[EXPORT WIDGET] created...");

        this.logger = new TextAreaLogger({
            textArea: this.elements.export_log,
            maxRowNum: this.maxRowNum
        });

        this.toggleProcessIndicatorsVisbility(false);
        
        this.initStream();

        document.addEventListener("DOMContentLoaded", function() {
            console.debug('handle "DOMContentLoaded" event');
            t.restoreCheckBoxStates();
            t.handleFilter(); /* Automatikus -1 nap ablakos szures kerese betoltes utan */
            /* Attach event handler to concat checkbox to limit user input */
            t.elements.concat_measures_chechkbox.addEventListener('change', t.limitOnConcatInput.bind(t))
        });
        console.debug("[EXPORT WIDGET] - Init done");
    }

    limitOnConcatInput() {
        if(this.elements.concat_measures_chechkbox.checked){
            this.elements.generate_images_chechkbox.checked = false;
            this.elements.generate_images_chechkbox.disabled = true;
        } else {
            this.elements.generate_images_chechkbox.checked = false;
            this.elements.generate_images_chechkbox.disabled = false;
        }
    }

    handleExport() {
        let t = this;
        let formData = {};

        formData.form = this.elements.export_form.serializeArray();

        formData['generate_images'] = this.elements.generate_images_chechkbox.checked;
        formData['concat_measures'] = this.elements.concat_measures_chechkbox.checked;
        formData['filter_to_filename'] = this.elements.filter_to_filename_checkbox.checked;
//        formData['checkbox_states'] = JSON.parse(localStorage.getItem(this.local_storage_addr));
        formData['checkbox_states'] = document.getElementById('measureIndexView').selectedMeasures;

        formData = JSON.stringify(formData);

        console.debug('export form data to submit', formData);

        const export_req = new XMLHttpRequest();

        export_req.open('POST', this.export_endpoint, true);

        export_req.responseType = 'arraybuffer';
        
        /* Handle file as an ajax response */
        export_req.onload = function () {

            t.exportProcessFinishedIndication();

            if (this.status === 200) {
            
                t.doAlert("success", "Az exportok elkészültek!");

                var filename = "";
                var disposition = export_req.getResponseHeader('Content-Disposition');
                if (disposition && disposition.indexOf('attachment') !== -1) {
                    var filenameRegex = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/;
                    var matches = filenameRegex.exec(disposition);
                    if (matches != null && matches[1]) filename = matches[1].replace(/['"]/g, '');
                }
                var type = export_req.getResponseHeader('Content-Type');

                var blob = typeof File === 'function' ? new File([this.response], filename, {type: type}) : new Blob([this.response], {type: type});
                if (typeof window.navigator.msSaveBlob !== 'undefined') {
                    // IE workaround for "HTML7007: One or more blob URLs were revoked by closing the blob for which they were created. These URLs will no longer resolve as the data backing the URL has been freed."
                    window.navigator.msSaveBlob(blob, filename);
                } else {
                    var URL = window.URL || window.webkitURL;
                    var downloadUrl = URL.createObjectURL(blob);

                    if (filename) {
                        // use HTML5 a[download] attribute to specify filename
                        var a = document.createElement("a");
                        // safari doesn't support this yet
                        if (typeof a.download === 'undefined') {
                            window.location = downloadUrl;
                        } else {
                            a.href = downloadUrl;
                            a.download = filename;
                            document.body.appendChild(a);
                            a.click();
                        }
                    } else {
                        window.location = downloadUrl;
                    }

                    setTimeout(function () {
                        URL.revokeObjectURL(downloadUrl);
                    }, 100); // cleanup
                }
            } else if (this.status === 204) {

                t.doAlert("info", `Nincs exportálásra kijelölt mérés, vagy a szűrt idősávban még nincs mérési eredmény.`);

            } else if (this.status === 500) {

                t.doAlert("danger", `<strong>500 - Belső szerver hiba</strong>
                                        lépett fel az exportálás közben.`);

            } else if (this.status === 501) {
                // FIXME: valmiért az export json objektum nek jön át csak egy array buffer.
                let message = 'Nincs exportálandó adat.'; //this.response.message
                t.doAlert("info", '<strong>'+message+'</strong>');
            }
        };

        export_req.setRequestHeader('Content-type', 'application/json');
        export_req.send(formData);

        this.exportProcessRunningIndication();

    }

    handleFilter() {
            let event = new CustomEvent("filtered", { compose: true, bubbles: true, detail: {
                from: this.elements.date_from.val().replace(" ", "_"),
                to: this.elements.date_to.val().replace(" ", "_")
            }});
            dispatchEvent(event);
    }

    /* CHECKBOX HANDLER METHODS */
    restoreCheckBoxStates() {
        // console.log("RESTORE CHECKBOX STATE");
        let checkbox_states = JSON.parse(localStorage.getItem(this.local_storage_addr));
        // console.log(this.elements.export_checkboxes);
        if (checkbox_states === null) {
            checkbox_states = {};
            localStorage.setItem(this.local_storage_addr, JSON.stringify(checkbox_states));
        }

        for (let i = 0; i < this.elements.export_checkboxes.length; i++) {
            let selected = this.elements.export_checkboxes[i];
            selected.checked = checkbox_states[selected.value]
        }
    }

    setCheckBoxState(item) {
        console.log("SET CHECKBOX STATE");
        let checkbox_states = JSON.parse(localStorage.getItem(this.local_storage_addr));
        if (!checkbox_states) {
            checkbox_states = {};
        }
        checkbox_states[item.value] = item.checked;
        localStorage.setItem(this.local_storage_addr, JSON.stringify(checkbox_states));
    }

    setAllCheckbox(item) {
        let all_true_checkbox = this.all_true_checkbox;
        if (item.checked) {
            localStorage.setItem(this.local_storage_addr, JSON.stringify(all_true_checkbox));
        } else {
            localStorage.setItem(this.local_storage_addr, JSON.stringify({}));
        }
        this.restoreCheckBoxStates();
    }

    /* EXPORT PROCESS INDICATION RELATED METHODS */
    initStream() {
        /* FIXME: this socket handling assumes single client usage... */
        let t = this;

        this.socket.on('export_state', function (data) {
            if (typeof data.text_log !== 'undefined') {
                t.logger.print(data.text_log);
            }

            if (typeof data.num_of_runs !== 'undefined') {
                t.runs.all = data.num_of_runs;
                t.setPbar();
            }

            if (typeof data.finished !== 'undefined') {
                if (data.finished){
                    t.runs.finished++;
                    t.setPbar();
                }
            }

        });
    }

    setPbar() {
        let pbar = this.elements.pbar;
        pbar.setAttribute("aria-valuenow", this.runs.finished/this.runs.all*100);
        pbar.setAttribute("style", "width:"+this.runs.finished/this.runs.all*100+"%");
        pbar.innerText = "["+ this.runs.finished + "/" + this.runs.all +" ]";
    }

    resetProcessIndicators() {
        this.logger.clear();
        this.runs.finished = 0;
        this.runs.all = 0;
        this.setPbar();
    }

    toggleProcessIndicatorsVisbility(visible) {

        let self = this;
        let formData = {};
        formData = JSON.stringify({
            process_id: '1'
        });

        const export_req = new XMLHttpRequest();


        export_req.open('POST', this.cancel_endpoint, true);

        export_req.responseType = 'application/json';
        /* Handle file as an ajax response */
        export_req.onload = function () {
            if (this.status === 200) {
                self.elements.export_progress_box.style.display = visible ? "block" : "none";
            } else {
                console.log('Cancelling export failed');
            }
        }
        export_req.setRequestHeader('Content-type', 'application/json');
        export_req.send(formData);

    }

    doAlert(alert_type, msg) {
        let node = document.createElement("DIV");
        node.innerHTML = `<div class="alert alert-${alert_type} alert-dismissible">
                                <a href="#"
                                    class="close"
                                    data-dismiss="alert"
                                    aria-label="close">&times;
                                </a>
                            ${msg}
                        </div>`;
        this.elements.alerts.appendChild(node);
        
    }

    exportProcessFinishedIndication() {
        $('#loading-cog').addClass('hidden');
        $('#buttonExport').removeAttr('disabled');
    }

    exportProcessRunningIndication() {
         $('#loading-cog').removeClass('hidden');
         $('#buttonExport').attr('disabled', 'disabled');
         this.resetProcessIndicators();
         this.toggleProcessIndicatorsVisbility(true);
    }


}
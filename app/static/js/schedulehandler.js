class ScheduleHandler {
    constructor(button, modal_element, form_element, action, scheduleConfirmModal = null) {
        this.button = button;
        this.modal_element = modal_element;
        this.modal = $(this.modal_element);
        this.form_element = form_element;
        this.form = $(this.form_element);
        this.lastEventOrigin = null;
		
        if(action === null){
            this.action = this.form.attr('action');
        }else{
            this.action = action;
        }

        this.initButton();
        this.initForm();

        this.callbacks = {
            'ajax_success': [],
            'ajax_error': [],
        };
		
		this.scheduleConfirmModal = scheduleConfirmModal;
		this.scheduleConfirmModal.setFormToSubmit(this.form);
		
		let _this = this;
		$(this.form_element + " input, " + this.form_element + " select").change(function() { _this.scheduleConfirmModal.confirmed = false; });
		$(this.form_element + " .datetimepicker").on("dp.change", function() { _this.scheduleConfirmModal.confirmed = false; });
    }
	
    handleErrors(errors) {
		console.log(errors);
        let errs = [];
        for (let field in errors) {
            $('#' + field).closest('.form-group').addClass('has-error');
            if (typeof errors[field] == 'object') {
                errs.push(errors[field].join('<br>'));
            } else {
                errs.push(errors[field]);
            }
        }
        $('#schedule-alerts').html('<div class="alert alert-danger">' + errs.join('<br>') + '</div>');
    }

    setStatus(status) {
        this.status = status;
        if (status) {
            this.form.find('.loader').removeClass('hidden');
            this.form.find('.schedule-form-container:visible').find('input, select, textarea, button').attr('disabled', true);
        } else {
            this.form.find('.loader').addClass('hidden');
            this.form.find('.schedule-form-container:visible').find('input, select, textarea, button').attr('disabled', false);
        }
    }

    // TODO: ilyet sose csinalunk, de sajnos az az informacio elveszett hogy mi a tipus kodja
    setModel(model){
        let t = this.resolveScheduleType(model.type);
        this.form.find('#sched_type')[0].options.selectedIndex = t;
        if (t === 0) {
            this.form.find('#sched_date_run_date')[0].value = model.start_date;
        } else if (t === 1) {
            this.form.find('#sched_interval_start_date')[0].value = model.start_date;
            this.form.find('#sched_interval_end_date')[0].value = model.end_date;
            this.form.find('#sched_interval_period_value')[0].value = model.period_value;
            this.form.find('#sched_interval_period_unit')[0].value = model.period_unit;
        } else {
            this.form.find('#sched_infinite_start_date')[0].value = model.start_date;
            this.form.find('#sched_interval_period_value')[0].value = model.period_value;
            this.form.find('#sched_interval_period_unit')[0].value = model.period_unit;
        }




        console.log('shedule-handler set model', model);
    }
    resolveScheduleType(value) {
        let scheduleTypeOptionsList = ['date', 'interval', 'infinite'];
        let result = '';
        if (value === 'Exact date') result = 'date';
        else if (value === 'Végtelen') result = 'infinite';
        else result = 'interval';
        return scheduleTypeOptionsList.indexOf(result);
    }


    getFormData() {
        return this.form.serializeJSON();
    }

    getFormAction(selected_button) {
        if(typeof this.action === 'function'){
            return this.action(selected_button, this.modal, this.form);
        }

        return this.action;
    }

	isFormInputValid() {
		let sched_type = this.form.find("#sched_type").val();
		this.formErrors = [];
		let now = moment();
		if (sched_type === "date") {
			let run_date = this.form.find('#sched_date_run_date');
			
			if (run_date.val().length === 0)
				this.formErrors.push("Az indítás időpontja nem lehet üres!");
			else if (moment(run_date.val()).isBefore(now))
				this.formErrors.push("Az indítási időpontnak a jövőben kell lennie!");
		} else if (sched_type === "interval") {
			let	start_date		=	this.form.find('#sched_interval_start_date'),
				end_data		=	this.form.find('#sched_interval_end_date'),
				period_value	=	this.form.find('#sched_interval_period_value'),
				period_unit		=	this.form.find('#sched_interval_period_unit');
			
			if (start_date.val().length === 0)
				this.formErrors.push("Az indítás időpontja nem lehet üres!");
			else if (moment(start_date.val()).isBefore(now))
				this.formErrors.push("Az indítási időpontnak a jövőben kell lennie!");
			
			if (end_date.val().length === 0)
				this.formErrors.push("A befejezés időponta nem lehet üres!");
			else if (moment(end_date.val()).isBefore(now))
				this.formErrors.push("A befejezés időpontjának a jövőben kell lennie!");
			
			if (period_value.val().length === 0)
				this.formErrors.push("A periódus értéke nem lehet üres!");
			else if (Number(period_value.val()) <= 0)
				this.formErrors.push("A periódus értékének pozitívnak kell lennie!");
			
			if (period_unit.val().length === 0)
				this.formErrors.push("A periódus léptéke nem lehet üres!");
		} else {
			let	start_date		=	this.form.find('#sched_infinite_start_date'),
				period_value	=	this.form.find('#sched_interval_period_value'),
				period_unit		=	this.form.find('#sched_interval_period_unit');
			
			if (start_date.val().length === 0)
				this.formErrors.push("A indítás időpontja nem lehet üres!");
			else if (moment(start_date.val()).isBefore(now))
				this.formErrors.push("Az indítási időpontnak a jövőben kell lennie!");
			
			if (end_date.val().length === 0)
				this.formErrors.push("A befejezés időponta nem lehet üres!");
			else if (moment(end_date.val()).isBefore(now))
				this.formErrors.push("A befejezés időpontjának a jövőben kell lennie!");
			
			if (period_value.val().length === 0)
				this.formErrors.push("A periódus értéke nem lehet üres!");
			else if (Number(period_value.val()) <= 0)
				this.formErrors.push("A periódus értékének pozitívnak kell lennie!");
		}
		
		return this.formErrors.length === 0;
	}
	
	setErrorMessage() {
		$('#schedule-alerts').html('<div class="alert alert-danger">' + this.formErrors.join("<br />") + '</div>');
	}
	
    initForm() {
        let t = this;

        t.form.find('#sched_type').change(function() {
            $('.schedule-form-container').find('input, select, textarea').attr('disabled', true);
            $('.schedule-form-container').hide();
            $('#schedule-form-' + $(this).val()).show();
            $('#schedule-form-' + $(this).val()).find('input, select, textarea').attr('disabled', false);
        });

        t.form.find('#sched_type').change();

        t.form.submit(function (e) {
			if (!t.isFormInputValid()) {
				t.setErrorMessage();
				return false;
			}
			if (typeof t.scheduleConfirmModal !== "undefined" && !t.scheduleConfirmModal.confirmed) {
				t.scheduleConfirmModal.showModal();
				return false;
			}
            if (t.status) {
                return false;
            }
            t.form.find('.has-error').removeClass('has-error');
            $('#schedule-alerts').html('');

            let data = jQuery.param(t.getFormData());

            t.setStatus(true);

            $.post(t.action, data, function (response) {
                if (response && typeof response.errors !== "undefined") {
                    t.setStatus(false);
                    t.handleErrors(response.errors);

                    t.dispatchEvent('ajax_error', {response: response, lastEventOrigin: t.lastEventOrigin});
                } else if (response && response.status === 1) {
                    t.setStatus(false);
                    if (typeof response.message !== 'undefined') {
                        $('#schedule-alerts').html('<div class="alert alert-success">' + response.message + '</div>');
                    }

                    t.dispatchEvent('ajax_success', {response: response, lastEventOrigin: t.lastEventOrigin});
                }
            }, 'json');

            return false;
        });
    }

    initButton() {
        let t = this;
        this.button.click(function() {
            t.modal.modal('show');
            t.action = t.getFormAction($(this));
            t.lastEventOrigin = $(this);
        });
    }

    dispatchEvent(event, args){
        for(let key in this.callbacks[event]){
            this.callbacks[event][key](args);
        }
    }

    on(event, callback){
        if(typeof this.callbacks[event] === 'undefined'){
            throw new ReferenceError('Event ('+event+') is not allowed!');
        }

        this.callbacks[event].push(callback);
    }
}

class ChartScheduleHandler extends ScheduleHandler{
    constructor(chart, modal_element, form_element, action, scheduleConfirmModal = null) {
        super(chart.form.find('button.schedule'), modal_element, form_element, action, scheduleConfirmModal);
		
        this.chart = chart;
    }

    getFormData() {
        let data = super.getFormData();
        let chart_data = this.chart.form.serializeJSON();
        for(let key in chart_data) {
            data['chart_data_' + key] = chart_data[key];
        }

        return data;
    }

    initButton() {
        let t = this;
        this.button.click(function() {
            t.lastEventOrigin=$(this);
            t.chart.submitForm($(this), true, function() {
                t.modal.modal('show');
            });
        });
    }
}

class ScheduleConfirmModal {
	constructor(confirmModalElement, confirmModalContentElement, scheduleModalConfirmButton) {
		this.confirmModal = $(confirmModalElement)[0];
		this.modalContentContainer = $(confirmModalContentElement)[0];
		this.scheduleModalConfirmButton = $(scheduleModalConfirmButton)[0];
		this.confirmed = false;
		this.baseSettingInputs = $("#dashboard input, #dashboard select").toArray();
		this.createBaseSettingItems();
		let _this = this;
		this.scheduleModalConfirmButton.addEventListener("click", function(e) {
			_this.confirmed = true;
			_this.formToSend.submit();
		});
	}
	
	setFormToSubmit(formToSend) {
		this.formToSend = formToSend;
	}
	
	createBaseSettingItems() {
		let _this = this;
		this.baseSettingItems = [];
		this.baseSettingInputs.forEach(function(input) {
			if ((input.type !== "radio" || input.checked) && input.type !== "hidden") _this.baseSettingItems.push(new ScheduleConfirmModalItem(input));
		});
	}
	
	createScheduleSettingItems() {
		this.scheduleSettingItems = [];
		var scheduleInputContainers = {
			"date":		"#schedule-form-date",
			"interval": "#schedule-form-interval",
			"infinite":	"#schedule-form-infinite"
		};
		var scheduleType = document.getElementById("sched_type");
		var usedInputContainer = scheduleInputContainers[scheduleType.options[scheduleType.selectedIndex].value];
		this.scheduleSettingItems.push(new ScheduleConfirmModalItem(scheduleType));
		var temp = $(usedInputContainer + " input, " + usedInputContainer + " select");
		for (var i = 0; i<temp.length; ++i) this.scheduleSettingItems.push(new ScheduleConfirmModalItem(temp[i]));
	}
	
	prepareContent() {
		this.modalContent = document.createElement("div");
		//base settings
		let baseSettingsContainer = document.createElement("ul");
		for (let i = 0; i<this.baseSettingItems.length; ++i) {
			this.baseSettingItems[i].refresh();
			baseSettingsContainer.append(this.baseSettingItems[i].getFormatedContent("li", "label", "span", "span"));
		}
		this.modalContent.append($("#dashboard h5").html());
		this.modalContent.append(baseSettingsContainer);
		
		this.createScheduleSettingItems();
		//schedule settings
		let scheduleSettingsContainer = document.createElement("ul");
		for (let i = 0; i<this.scheduleSettingItems.length; ++i) {
			this.scheduleSettingItems[i].refresh();
			scheduleSettingsContainer.append(this.scheduleSettingItems[i].getFormatedContent("li", "label", "span", "span"));
		}
		this.modalContent.append("Ütemezési beállítások");
		this.modalContent.append(scheduleSettingsContainer);
	}
	
	clearModalContent() {
		while (this.modalContentContainer.lastChild) this.modalContentContainer.removeChild(this.modalContentContainer.lastChild);
	}
	
	setModalContent() {
		this.clearModalContent();
		this.prepareContent();
		this.modalContentContainer.append(this.modalContent);
	}
	
	showModal() {
		this.setModalContent();
		$("#" + this.confirmModal.getAttribute("id")).modal("show");
	}
}

class ScheduleConfirmModalItem {
		constructor(element) {
			this.element = element;
		}
		
		refresh() {
			this.setText();
			this.setDescription();
			this.setUnit();
		}
		
		findElementAndGetContent(context, elementTagName) {
			let i = 0;
			while (i < context.childNodes.length && context.childNodes[i].tagName !== elementTagName) ++i;
			if (i < context.childNodes.length) return context.childNodes[i];
			return undefined;
		}
		
		setText() {
			if 		(this.element.tagName === "SELECT") this.text = this.element.options[this.element.selectedIndex].innerHTML;
			else if (this.element.tagName === "INPUT") {
				if (this.element.type === "radio") this.text = this.findElementAndGetContent(this.element.parentElement, "LABEL").innerHTML;
				else this.text = this.element.value;
			} else throw new TypeError("Unsupported element!");
		}
		
		setDescription() {
			let temp = this.findElementAndGetContent(this.element.parentElement.parentElement.parentElement.parentElement, "LABEL")
			if (typeof temp === "undefined") temp = this.findElementAndGetContent(this.element.parentElement.parentElement.parentElement, "LABEL");
			if (typeof temp === "undefined") temp = this.findElementAndGetContent(this.element.parentElement.parentElement, "LABEL");
			if (typeof temp === "undefined") temp = this.findElementAndGetContent(this.element.parentElement, "LABEL");
			if (typeof temp === "undefined") temp = this.findElementAndGetContent(this.description, "LABEL");
			
			if (typeof temp !== "undefined") {
				this.description = temp.innerHTML;
				temp = this.findElementAndGetContent(temp, "LABEL");
				if (typeof temp !== "undefined") this.description = temp.innerHTML;
			}
			else this.description = "";
		}
		
		setUnit() {
			let temp = this.findElementAndGetContent(this.element.parentElement, "SPAN");
			if (typeof temp !== "undefined") this.unit = temp.innerHTML;
			else this.unit = "";
		}
		
		createElementAndSetContent(elementTagName, content) {
			if (elementTagName === null || elementTagName === "") return content;
			let createdElement = document.createElement(elementTagName);
			createdElement.append(content);
			return createdElement;
		}
		
		getFormatedContent(containerElementTagName, descriptionContainerElementTagName = null, textContainerElementTagName = null, unitContainerElementTagName = null) {
			if (typeof containerElementTagName === "undefined" || containerElementTagName == null) throw new TypeError("Must define container element's tag name");
			let containerElement = document.createElement(containerElementTagName);
			
			containerElement.append(this.createElementAndSetContent(descriptionContainerElementTagName, this.description + ":"));
			containerElement.append(this.createElementAndSetContent(textContainerElementTagName, " " + this.text));
			containerElement.append(this.createElementAndSetContent(unitContainerElementTagName, " " + this.unit));
			
			return containerElement;
		}
		
	}
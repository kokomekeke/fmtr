class EventLogHandler {
	constructor(fromDate, toDate) {
		this.container = $("#ajaxContent");
		this.eventDataTable = $("#eventDataTable");
		this.askExportModal = $("#askExportModal");
		this.exportModal = $("#exportModal");
		this.fromDateElement = $("#fromDate");
		this.toDateElement = $("#toDate");
		this.fromDateDefault = new Date().toISOString().slice(0, 10);
		this.toDateDefault = new Date((new Date()).getTime() + 86400000).toISOString().slice(0, 10);
		this.eventsLoading = false;
		
		this.initControls();
		
		if (fromDate.length === 0 && toDate.length === 0) {
			fromDate = this.fromDateDefault;
			toDate = this.toDateDefault;
		}
		
		this.loadEventLog(fromDate, toDate);
	}
	
	beginExport(button) {
		let downloadTab = window.open("/eventlog/export/" + $(button).attr("data-mime") + "&"
										+ this.fromDateElement.val() + "&"
										+ this.toDateElement.val());
		$("#exportModal").modal("hide");
	}
	
	initControls() {
		let _this = this;
		$("a#eventsLink, a#eventRefreshButton").click(function() {
			_this.loadEventLog(_this.fromDateElement.val(), _this.toDateElement.val());
		});
		this.initDateTimePickers();
		$("button.askExportModalButton, a#eventExport").click(function() {
			_this.showExportModal();
		});
		$("button.exportModalButton").click(function() {
			_this.beginExport(this);
		});
	}
	
	initDateTimePickers() {
		let _this = this;
		this.fromDateElement.datetimepicker({format: "YYYY-MM-DD", useCurrent: true, defaultDate: this.fromDateDefault});
		this.fromDateElement.on("blur", function() {
			if (!moment(_this.getDateFromDateTimePicker(this)).isValid()) $(this).val(_this.fromDateDefault);
		});
		
		this.toDateElement.datetimepicker({format: "YYYY-MM-DD", useCurrent: true, defaultDate: this.toDateDefault});
		this.toDateElement.on("blur", function() {
			if (!moment(_this.getDateFromDateTimePicker(this)).isValid()) $(this).val(_this.toDateDefault);
		});
	}
	
	showAskExportModal() {
		this.askExportModal.modal();
	}
	
	showExportModal() {
		this.exportModal.modal();
	}
	
	clearTableContent() {
		let child = this.eventDataTable.find("tbody")[0].childNodes[0];
		while (typeof child !== "undefined") {
			this.eventDataTable.find("tbody")[0].removeChild(child);
			child = this.eventDataTable.find("tbody")[0].childNodes[0];
		}
	}
	
	prepareTable(events) {
		this.clearTableContent();
		for (let i = 0; i<events.length; i++) {
			let row = document.createElement("tr");
			let	idCell = document.createElement("td"),
				timestampCell = document.createElement("td"),
				messageCell = document.createElement("td"),
				measureCell = document.createElement("td");
			idCell.innerHTML = events[i].id;
			timestampCell.innerHTML = moment(new Date(events[i].timestamp)).format("YYYY-MM-DD HH:mm:ss");
			messageCell.innerHTML = events[i].message;
			if (events[i].equipment !== null && events[i].measure !== null)
				measureCell.innerHTML = "<label>" + events[i].equipment.name + "</label><span> : </span><label>" + events[i].measure.name + "</label>";
			else measureCell.innerHTML = "-";
			row.append(idCell, timestampCell, messageCell, measureCell);
			this.eventDataTable.find("tbody").append(row);
		}
		this.eventDataTable.css("display", "table");
	}
	
	formatTable() {
		this.eventDataTable.DataTable( {
			"order": [[ 1, "desc" ]],
			initComplete: function () {
				this.api().columns().every( function () {
					let column = this;
					let select = $('<select><option value=""></option></select>').appendTo( $(column.footer()).empty() ).on( 'change', function () {
						let val = $.fn.dataTable.util.escapeRegex($(this).val());
						column.search( val ? '^'+val+'$' : '', true, false ).draw();
					});

					column.data().unique().sort().each( function ( d, j ) {
						select.append( '<option value="'+d+'">'+d+'</option>' )
					});
				});
			}
		});
	}

	loadEventLog(fromDate, toDate) {
		let _this = this;
		if (this.eventsLoading && !confirm("Még fut az eseménynapló betöltése, biztos frissíted?")) return;
		this.eventsLoading = true;
		$.ajax({
			url: "/eventlog/get_events/" + fromDate + "&" + toDate,
			method: "POST",
			success: function(data) {
				if (data === "TOO_MANY_RECORD") _this.showAskExportModal();
				else if (data === "FORMAT_ERROR") alert(data);
				else {
					_this.eventDataTable.DataTable().destroy(); //need to destroy before reload
					_this.prepareTable(data);
					_this.formatTable();
				}
			},
			error: function(a, b, c) {
				alert("Failed to load eventlog!")
			}
		}).always(function() {
			_this.eventsLoading = false;
		});
	}
	
	getDateFromDateTimePicker(picker) {
		return $(picker).data("DateTimePicker").date().toISOString().slice(0, 10)
	}
}
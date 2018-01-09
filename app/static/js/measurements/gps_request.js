class FieldStrengthESMBMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'GPS coordinate';
    }


}

Object.assign(GPSRequestMeasureHandler.prototype, general_chartable);
Object.assign(GPSRequestMeasureHandler.prototype, gps_initiable);

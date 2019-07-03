const DEFAULT_TIMEOUT = 3000;
const DEFAULT_LOCATION = 'topRight';
const THEME = 'semanticui';

export function successNotification(message) {

    new Noty({
        theme: THEME,
        type: 'success',
        timeout: DEFAULT_TIMEOUT,
        layout: DEFAULT_LOCATION,
        text: message
    }).show();

}


export function infoNotification(message) {

    new Noty({
        theme: THEME,
        type: 'info',
        timeout: DEFAULT_TIMEOUT,
        layout: DEFAULT_LOCATION,
        text: message
    }).show();

}


export function errorNotification(message) {

    new Noty({
        theme: THEME,
        type: 'error',
        timeout: DEFAULT_TIMEOUT,
        layout: DEFAULT_LOCATION,
        text: message
    }).show();

}




export function warningNotification(message) {

    new Noty({
        theme: THEME,
        type: 'warning',
        timeout: DEFAULT_TIMEOUT,
        layout: DEFAULT_LOCATION,
        text: message
    }).show();

}
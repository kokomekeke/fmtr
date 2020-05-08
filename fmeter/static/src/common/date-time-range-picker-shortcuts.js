export const shortcut = [{
    text: _('last week'),
    onClick(picker) {
        const end = new Date();
        const start = new Date();
        start.setTime(start.getTime() - 3600 * 1000 * 24 * 7);
        picker.$emit('pick', [start, end]);
    }
}, {
    text: _('last month'),
    onClick(picker) {
        const end = new Date();
        const start = new Date();
        start.setTime(start.getTime() - 3600 * 1000 * 24 * 30);
        picker.$emit('pick', [start, end]);
    }
}, {
    text: _('last 3 months'),
    onClick(picker) {
        const end = new Date();
        const start = new Date();
        start.setTime(start.getTime() - 3600 * 1000 * 24 * 90);
        picker.$emit('pick', [start, end]);
    }
}, {
    text: _('today'),
    onClick(picker) {
        picker.$emit('pick', [
            moment().format('YYYY-MM-DD 00:00:00'),
            moment().add("days", 1).format('YYYY-MM-DD 00:00:00')
        ]);
    }
}];

export const today = moment().format('YYYY-MM-DD 00:00:00');
export const tommorow = moment().add("days", 1).format('YYYY-MM-DD 00:00:00');

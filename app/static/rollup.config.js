import resolve from 'rollup-plugin-node-resolve';

export default {
	external: [],
	input: [
		/* Common */
		'src/common/icons.js',
		'src/common/api.js',
		'src/common/shared-styles.js',

		/* Components */
		'src/components/fmeter-std-err-popup.js',
		'src/components/fmeter-system-clock.js',
		'src/components/fmeter-map-visualization.js',
		'src/components/fmeter-waterfall.js',
		'src/components/fmeter-datetime-range-slider.js',
		'src/components/fmeter-modal.js',
		'src/components/fmeter-logged-in-users.js',
		'src/components/fmeter-queue-widget.js',
		'src/components/fmeter-services-widget.js',
		'src/components/fmeter-status-nav-bar.js',
		'src/components/fmeter-datetime-picker.js',
		'src/components/fmeter-ajax-wtf.js',

		/* Views */
		'src/views/fmeter-password-modify-view.js',
		'src/fmeter-measure-index-view.js',
		'src/fmeter-measure-detail-view.js',
		'src/fmeter-marker-view.js',
		'src/fmeter-chart-view.js',
		'src/fmeter-measure-configuration-view.js',
		'src/fmeter-pagination.js',
		'src/fmeter-timeseries-view.js',
		'src/views/fmeter-home-view.js',
		'src/views/fmeter-event-log-view.js',
		'src/views/fmeter-settings-view.js'
	],
	output: {
		dir: 'dist',
    format: 'es',
		sourcemap: true
	},
	plugins: [
    	resolve()
	]
};
import resolve from 'rollup-plugin-node-resolve';

export default {
	external: [],
	input: ['src/fmeter-system-clock-element.js',
			'src/fmeter-measure-index-view.js',
			'src/fmeter-marker-view.js',
		    'src/fmeter-datetime-picker-element.js',
			'src/fmeter-pagination.js',
			'src/fmeter-logged-in-users-element.js',
			'src/fmeter-queue-widget.js',
			'src/fmeter-status-nav-bar.js',
			'src/fmeter-home-view.js'],
	output: {
		dir: 'dist',
    format: 'es',
		sourcemap: true
	},
	plugins: [
    	resolve()
	]
};
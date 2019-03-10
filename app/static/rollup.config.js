import resolve from 'rollup-plugin-node-resolve';

export default {
	external: [],
	input: ['src/components/fmeter-system-clock.js',
			'src/fmeter-measure-index-view.js',
			'src/fmeter-marker-view.js',
			'src/fmeter-measure-configuration-view.js',
		    'src/components/fmeter-datetime-picker.js',
			'src/fmeter-pagination.js',
			'src/components/fmeter-logged-in-users.js',
			'src/fmeter-queue-widget.js',
			'src/fmeter-status-nav-bar.js',
			'src/views/fmeter-home-view.js'],
	output: {
		dir: 'dist',
    format: 'es',
		sourcemap: true
	},
	plugins: [
    	resolve()
	]
};
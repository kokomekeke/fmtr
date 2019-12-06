import resolve from 'rollup-plugin-node-resolve';
import postcss from 'rollup-plugin-postcss';
import commonjs from 'rollup-plugin-commonjs';
import vue from 'rollup-plugin-vue';
import replace from 'rollup-plugin-replace';
import analyze from 'rollup-plugin-analyzer';
import progress from 'rollup-plugin-progress';
// import minify from 'rollup-plugin-babel-minify';
// import gzip from 'rollup-plugin-gzip';


export default {
	external: [],
	input: [
		/* Common */
		'src/common/icons.js',
		'src/common/api.js',
		'src/common/shared-styles.js',

		/* Components */
		'src/components/fmeter-std-err-popup.js',
		'src/components/fmeter-map-visualization.js',
		// 'src/components/fmeter-waterfall.js',
		// 'src/components/fmeter-datetime-range-slider.js',
		'src/components/fmeter-modal.js',
		// 'src/components/fmeter-services-widget.js',
		'src/components/fmeter-datetime-picker.js',

		/* Views */
		// 'src/fmeter-measure-index-view.js',
		'src/fmeter-measure-detail-view.js',
		'src/fmeter-marker-view.js',
		'src/fmeter-chart-view.js',
		// 'src/fmeter-measure-configuration-view.js',
		'src/fmeter-pagination.js',
		'src/fmeter-timeseries-view.js',

		/* VueJS components and views */
		'src/main.js',
	],
	output: {
		dir: 'dist',
    format: 'es',
		sourcemap: true
	},
	plugins: [
    	resolve(),
		postcss(),
		commonjs(),
		vue(),
		// minify(), #FIXME: minify is broken with source :(
		replace({
		  'process.env.NODE_ENV': JSON.stringify( 'development' )
		}),
		// gzip(),
		analyze({
			limit: 5,
			summaryOnly: true
		}),
		progress()
	]
};
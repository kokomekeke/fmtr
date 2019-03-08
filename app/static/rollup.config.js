import resolve from 'rollup-plugin-node-resolve';

export default {
	external: [],
	input: ['src/fmeter-system-clock-element.js'],
	output: {
		file: 'dist/index.js',
    format: 'es',
		sourcemap: true
	},
	plugins: [
    resolve()
  ]
};
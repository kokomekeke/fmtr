import resolve from 'rollup-plugin-node-resolve';

export default {
	external: [],
	input: ['src/fmeter-system-clock-element.js',
			'src/fmeter-logged-in-users-element.js'],
	output: {
		dir: 'dist',
    format: 'es',
		sourcemap: true
	},
	plugins: [
    resolve()
  ]
};
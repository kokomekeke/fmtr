<template>
  <div ref="bokeh">
      <div v-html="plotDiv"></div>
  </div>
</template>

<script>
export default {
  props: {
    plot: null
  },
  mounted() {},
  watch: {
    plot: function(val, oldVal) {

        let bokehRunScript = document.createElement('script');
        bokehRunScript.setAttribute('type', 'text/javascript');

        let t = document.createTextNode(this.plot.script);
        bokehRunScript.appendChild(t);

        document.body.appendChild(bokehRunScript);

    }
  },
  computed: {
      plotDiv: function () {
          return this.plot ? this.plot.div:'';
      }
  }
};
</script>

import {LitElement, html, css} from 'lit-element';
import {sharedStyles} from "../common/shared-styles.js";

class FmeterWaterfall extends LitElement {
    static get properties() {
        return {
            isAnimatable: { type: Boolean },
            isZoomable: { type: Boolean },
            isSelectable: { type: Boolean },
        };
    }

    constructor() {
        super();

        /* Default values */
        this.isAnimatable = true;
        this.isZoomable = true;
        this.isSelectable = true;

        // Assume a 50px margin around the waterfall display
        this.margin = 80;


        // Store the parsed CSV data and URL
        this.data = null;
        // this.dataURL = 'https://raw.githubusercontent.com/ddcc/d3-waterfall/master/example/data.csv';
        this.dataURL = 'http://localhost:5000/api/timeseries-wf/3/';
        // Stored the parsed JSON data and URL
        this.annotations = null;
        this.annotationURL = 'https://raw.githubusercontent.com/ddcc/d3-waterfall/master/example/frequencies.json';


        this.tooltip = null;

        // Build the scaling functions from data to pixel coordinates
        this.x = null;
        this.y = null;
        this.z = d3.scaleSequential(d3.interpolateViridis);

        this.animation = null;
        // Store the request identifier for the animation callback

        // Build the elements used for zooming
        this.zoom = d3.zoom().on("zoom", this.onZoom);
        // Stores the ImageBitmap of the canvas
        this.image = null;
    }

    render() {
        return html`
            <!--<a href="#" onclick="this.href = w.canvas.node().toDataURL('image/png');" download="waterfall.png">Download</a>-->
            <div id="waterfall"></div>
            <div id="toolbar"></div>
    `;
    }

    static get styles() {
        return css`
            a, a:visited {
                color: red;
            }
            select {
                position: relative;
            }
            div.tooltip {
                background: #000;
                border: 0px;
                border-radius: 3px;
                color: #fff;
                padding: 8px;
                text-align: center;
            }
            
            #waterfall {
                max-height: 450px;
            }
            
            :host {
                display: block;
                height: 450px;
            }
        `;
    }

    firstUpdated(_changedProperties) {
        this.setupDiv();
        this.getData();
    }


    setupDiv() {
        // Parent container for the canvas, svg, and interpolator drop-down
        this.div = d3.select(this.shadowRoot.getElementById('waterfall'));
        this.toolbarDiv = d3.select(this.shadowRoot.getElementById('toolbar'));

        // Build canvas first, behind the svg
        this.canvas = this.div.append("canvas");

        // Build the svg and its elements
        this.svg = this.div.append("svg");
        this.svgGroup = this.svg.append("g");
        this.rectangle = this.svgGroup.append("rect");
        this.xAxis = null;
        this.yAxis = null;
        this.xAxisGroup = this.svgGroup.append("g");
        this.yAxisGroup = this.svgGroup.append("g");
        this.xAxisLabel = this.svgGroup.append("text");
        this.yAxisLabel = this.svgGroup.append("text");
        this.tooltipGroup = this.svgGroup.append("g");

        // Build the drop-down selection for the interpolator
        this.interpolators = ["Viridis",
                              "Inferno",
                              "Magma",
                              "Plasma",
                              "Warm",
                              "Cool",
                              "Rainbow",
                              "CubehelixDefault"];

        this.interpolateSelect = this.isSelectable ? this.toolbarDiv.append("select")
            .attr('id', 'ipSelect')
            .on("change", (event) => {
                console.log(event);
                this.onInterpolateChange(event, this);
            }).selectAll("option").data(this.interpolators)
            .enter()
            .append("option")
            .attr("value", function(d) { return d; })
            .text(function(d) { return d; }) : null;
    }

    getData() {

        window.axios.post(this.dataURL, {
            begin: '2019-05-04 00:00:00',
            end: '2019-05-06 00:00:00'
        }).then(response => {


            console.log(response.data);
            this.parseCSVData(response.data);
            this.initDisplay();

        }).catch(error => console.log(error));

        /*
        window.axios.get(this.dataURL).then(response => {

            // this.parseCSVData(response.data);
            // this.initDisplay();

        }).catch(error => console.log(error));
        */

        /*
        let data = d3.request(w.dataURL).mimeType("text/plain");
        let annotations = (w.annotationURL) ? d3.request(w.annotationURL).mimeType("application/json") : null;

        d3.queue()
            .defer(handleRequest, data, parseCSVData)
            .defer(handleRequest, annotations, parseJSONData)
            .awaitAll(function(error) {
                if (error) throw error;
                if (cb) cb(w);
            });
         */
    }

    parseCSVData(response) {
        const parser = d3.timeParse("%Y-%m-%d %H:%M:%S");

        let freqStep = 0;
        let freqRange = [Number.MAX_VALUE, Number.MIN_VALUE];
        let timeRange = [Number.MAX_VALUE, Number.MIN_VALUE];
        let dbRange = [Number.MAX_VALUE, Number.MIN_VALUE];

        function parseRow(d) {
            let dateTime = parser(d[0] + d[1]); // date + time
            let freqLow = +d[2]; // Hz low
            let freqHigh = +d[3]; // Hz high

            freqStep = +d[4]; // Hz step

            let results = [];
            for (let i = 6; i < d.length; i++) {
                let dB = +d[i];
                // Clamp NaN results or unrecognized string parses
                if (isNaN(dB))
                    dB = dbRange[0];

                dbRange = [Math.min(dbRange[0], dB), Math.max(dbRange[1], dB)];

                results.push({
                    dateTime: dateTime,
                    freq: freqLow + (i - 6) * freqStep,
                    dB: dB,
                });
            }

            // Compute the fixed frequency step, and frequency/time/dB range
            freqRange = [Math.min(freqRange[0], freqLow), Math.max(freqRange[1], freqHigh)];
            timeRange = [Math.min(timeRange[0], dateTime), Math.max(timeRange[1], dateTime)];

            return results;
        }

        let array = d3.csvParseRows(response, parseRow);
        // Convert the raw values from an 1 * (N x M) to N * M array,
        // where N is the number of sweeps across the frequency range,
        // and M is the number of readings in each sweep.
        let values = [];
        let i = -1;
        array.forEach(function(d) {
            for (let j = 0; j < d.length; j++) {
                if (d[j].freq != array[0][0].freq) {
                    values[i].values.push({
                        freq: d[j].freq,
                        dB: d[j].dB,
                    });
                } else {
                    values[++i] = {
                        dateTime: d[j].dateTime,
                        values: [],
                    };
                }
            }
        });

        // Adjust the time range by the estimated width/duration of the last step
        timeRange[1] += +values[values.length - 1].dateTime - +values[values.length - 2].dateTime;

        // Create the data object with metadata and values array
        this.data = {
            freqStep: freqStep,
            freqRange: freqRange,
            timeRange: timeRange,
            dbRange: dbRange,
            values: values
        };
    }

    initDisplay() {
        // Compute the element sizes
        const width = this.div.node().clientWidth - 5;
        const height = window.innerHeight - 400;
        const elementWidth = width - 2 * this.margin;
        const elementHeight = height - 2 * this.margin;

        // Set the svg size and add margin for labels
        this.svg.attr("width", width)
                .attr("height", height)
                .style("position", "absolute");
        this.svgGroup.attr("transform", "translate(" + this.margin + "," + this.margin + ")");

        // Create the scaling functions from the actual values to the size of the drawing surface on the canvas.
        // Apply rounded interpolation to eliminate graphical artifacts from numerical imprecision.
        this.x = d3.scaleLinear().range([0, elementWidth]).interpolate(d3.interpolateRound);
        this.y = d3.scaleTime().range([0, elementHeight]).interpolate(d3.interpolateRound);

        // Set the domain for each axis using the data range (min, max)
        this.x.domain(this.data.freqRange);
        this.y.domain(this.data.timeRange);
        this.z.domain(this.data.dbRange);

        // Set the canvas size to the element size, and draw an invisible svg rectangle on top
        this.canvas.attr("width", elementWidth)
                   .attr("height", elementHeight)
                   .style("padding", this.margin + "px")
                   .style("position", "absolute");

        this.rectangle.attr("width", elementWidth)
                      .attr("height", elementHeight)
                      .style("fill", "#fff")
                      .style("opacity", 0)
                      .call(this.zoom);

        // Set the ticks on the axes, with a custom formatter for units
        this.xAxis = d3.axisTop(this.x).ticks(16).tickFormat(this.formatFrequency);
        this.xAxisGroup.attr("class", "axis x-axis")
                       .call(this.xAxis);
        this.yAxis = d3.axisLeft(this.y);
        this.yAxisGroup.attr("class", "axis y-axis")
                       .call(this.yAxis);

        // Set the text labels on the axes
        this.xAxisLabel.attr("class", "axis x-axis")
                       .attr("text-anchor", "middle")
                       .attr("transform", "translate(" + elementWidth / 2 + "," + -this.margin / 2 + ")")
                       .text("Frekvencia");
        this.yAxisLabel.attr("class", "axis y-axis")
                       .attr("text-anchor", "middle")
                       .attr("transform", "translate(" + -this.margin / 2 + "," + (this.margin / 4) + ")")
                       .text("Időbélyeg");

        // Create the tooltips, with clamping enabled
        if (this.annotations) {
            this.x.clamp(true);

            this.tooltip = this.div.append("div")
                                   .attr("class", "tooltip")
                                   .style("opacity", 0.75)
                                   .style("position", "absolute")
                                   .style("visibility", "hidden")
                                   .on("mouseover", this.onTooltipMouseover)
                                   .on("mouseout", this.onTooltipMouseout);

            // Display the annotations by highlighting the signal and showing the tooltip
            this.tooltipGroup.selectAll("rect")
                             .data(w.annotations)
                             .enter().append("rect")
                                     .attr("class", "signal")
                                     .attr("x", function(d) { return this.x(d.freqStart); })
                                     .attr("y", this.y(+this.y.domain()[0]))
                                     .attr("width", function(d) { return w.x(d.freqStop) - this.x(d.freqStart); })
                                     .attr("height",  this.y(+this.y.domain()[1]) - this.y(+this.y.domain()[0]))
                                     .style("fill", "#FFFFFF")
                                     .style("opacity", 0)
                                     .on("mouseover", this.onSignalMouseover)
                                     .on("mouseout", this.onSignalMouseout)
                                     .call(this.zoom);

            this.x.clamp(false);
        }

        // Draw the waterfall
        this.renderDisplay();
    }

    renderDisplay() {
        const context = this.canvas.node().getContext("2d");

        // Invalidate the image data cache
        if (this.isZoomable) this.image = null;

        if (this.isAnimatable && window.requestAnimationFrame) {
            let i = 0;
            let drawStep = (timestamp) => {

                this.drawRow.call({ context: context, x: this.x, y: this.y, z: this.z, data: this.data }, i, this.data.values);

                // Cache the image data if done
                if (++i < this.data.values.length) {

                    this.animation = window.requestAnimationFrame(drawStep);

                } else if (this.isZoomable && createImageBitmap) {

                    createImageBitmap(
                        context.getImageData(
                            0,
                            0,
                            context.canvas.width,
                            context.canvas.height
                        )
                    ).then((resolve, reject) => {
                        if (reject) throw reject;
                        this.image = resolve;
                    });

                }
            };

            this.animation = window.requestAnimationFrame(drawStep);
        } else {
            this.data.values.forEach(this.drawRow, {
                                                        context: context,
                                                        x: this.x,
                                                        y: this.y,
                                                        z: this.z,
                                                        data: this.data
                                                    });
        }
    }

    drawRow(i, array) {
        for (let j = 0; j < array[i].values.length; ++j) {

            let rowWidth = (i != array.length - 1 && j < array[i + 1].values.length) ?
                this.y(+array[i + 1].dateTime) - this.y(+array[i].dateTime) :
                this.y(+array[i].dateTime) - this.y(+array[i - 1].dateTime);

            this.context.fillStyle = this.z(array[i].values[j].dB);
            this.context.fillRect(this.x(array[i].values[j].freq), this.y(array[i].dateTime), this.x(array[i].values[j].freq + this.data.freqStep) - this.x(array[i].values[j].freq), rowWidth);

        }
    }

    /* Event handlers */
    onTooltipMouseover(d, i) {
        this.signal.transition().duration(0);
        this.tooltip.transition().duration(0);
        this.signal.style("opacity", 0.5);
    }

    // Callback for when the selected color interpolator is changed.
    onInterpolateChange(event, _this) {
        // Cancel any existing callbacks to drawStep
        if (_this.animation && window.cancelAnimationFrame) window.cancelAnimationFrame(_this.animation);

        let selectElement = this.shadowRoot.getElementById('ipSelect');
        console.log(this.interpolateSelect);
        const interpolator = d3["interpolate" + _this.interpolators[selectElement.selectedIndex]];
        //const interpolator = d3["interpolateMagma"];

        console.log(interpolator);

        // Change the interpolator and redraw
        _this.z.interpolator(interpolator);
        // _this.z = d3.scaleSequential(d3.interpolateViridis);
        let context = _this.canvas.node().getContext("2d");
        context.clearRect(0, 0, context.canvas.width, context.canvas.height);
        this.renderDisplay();
    }

    // Callback to implement pan/zoom.
    // Zooming is implemented using a stored ImageBitmap of the canvas to avoid redrawing the entire waterfall.
    // TODO: Render canvas using higher resolution for better zooming.
    onZoom() {
        // Prevent zooming if no image available or not zoomable
        if (!this.image || !this.isZoomable) return;

        // Build the new scaling functions, with clamping disabled, and rescale the axes
        this.xAxisGroup.call(this.xAxis.scale(d3.event.transform.rescaleX(this.x)));
        this.yAxisGroup.call(this.yAxis.scale(d3.event.transform.rescaleY(this.y)));

        // Rescale the annotations
        if (this.annotations) {
            this.tooltipGroup.attr("transform", "translate(" + d3.event.transform.x + "," + d3.event.transform.y + ") scale(" + d3.event.transform.k + ")");
        }

        // Set the transformation matrix and redraw
        let context = this.canvas.node().getContext("2d");
        context.clearRect(0, 0, context.canvas.width, context.canvas.height);
        context.save();
        context.translate(d3.event.transform.x, d3.event.transform.y);
        context.scale(d3.event.transform.k, d3.event.transform.k);
        context.drawImage(this.image, 0, 0, context.canvas.width, context.canvas.height);
        context.restore();
    }

    formatFrequency(n) {
        return d3.format(".3s")(n) + "Hz";
    }
}

customElements.define('fmeter-waterfall', FmeterWaterfall);

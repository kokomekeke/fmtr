import {LitElement, html, css} from 'lit-element';
import { afterNextRender } from "@polymer/polymer/lib/utils/render-status";

class FmeterDatetimeRangeSlider extends LitElement {
    static get properties() {
        return {
            from: { type: String, converter: (value) => moment(value).valueOf() },
            to: { type: String, converter: (value) => moment(value).valueOf() },
            selectedFrom: { type: String, reflect: true },
            selectedTo: { type: String, reflect: true },
            showTooltip: { type: Number }
        };
    }

    constructor() {
        super();
        /* Default values */
        // this.min = moment(this.from).valueOf();
        // this.max = moment(this.to).valueOf();
        this.showTooltip = false;
    }

      attributeChangedCallback(name, oldval, newval) {
    console.log('attribute change: ', newval);
    super.attributeChangedCallback(name, oldval, newval);
  }

    render() {
        return html`
            
            <link 
                rel="stylesheet"
                href="/static/node_modules/nouislider/distribute/nouislider.min.css"
            />
            
            <div class="content">
                ${this.selectedFrom} - ${this.from}<br>
                ${this.selectedTo} - ${this.to}
              <div class="slider-wrapper">
                <header>
                  <ul class="shortcuts">
                    <li data-min-range="86400000">24 óra</li>
                    <li data-min-range="43200000">12 óra</li>
                    <li data-min-range="21600000">6 óra</li>
                    <li data-min-range="10800000">3 óra</li>
                    <li data-min-range="3600000">1 óra</li>
                    <li data-min-range="1800000">30 perc</li>
                    <li data-min-range="600000">10 perc</li>
                    <li class="active" data-min-range="300000">5 perc</li>
                  </ul>
                  <!--<h3>Date range:</h3>-->
                </header>
                <div id="slider-div" class="slider"></div>
              </div>
              
              <div class="sample-submit-data">
                <h4>Data to use when submitting the form:</h4>
                <p>
                  <label for="month-range-min">Min:</label>
                  <input name="month-range-min" type="text" value="" />
                </p>
                <p>
                  <label for="month-range-min">Max:</label>
                  <input name="month-range-max" type="text" value="" />
                </p>
              </div>
              
            </div>
            
        `;
    }

    static get styles() {
        return css`
            

            .slider-wrapper {
              padding: 0 30px;
              border: 1px solid transparent;
            }
            .slider-wrapper .shortcuts {
              font-size: 0.8em;
              float: right;
              list-style: none;
              margin: -12px -25px 0 0;
              padding: 0;
            }
            .slider-wrapper .shortcuts li {
              float: left;
              padding: 10px;
              border: 1px solid #050457;
              border-right: none;
              margin: 0;
            }
            .slider-wrapper .shortcuts li:nth-child(1) {
              border-radius: 5px 0 0 5px;
            }
            .slider-wrapper .shortcuts li:nth-child(8) {
              border-right: 1px solid #050457;
              border-radius: 0 5px 5px 0;
            }
            .slider-wrapper .shortcuts li:hover {
              cursor: pointer;
              color: white;
              background-color: #337ab7;
            }
            .slider-wrapper .shortcuts li.active {
              background-color: #050457;
              color: white;
            }
            .slider-wrapper .noUi-connect {
              background-color: #050457;
              /* border: 2px solid #337ab7; */
              box-shadow: none;
            }
            .slider-wrapper .noUi-tooltip {
              white-space: nowrap;
            }
            .slider-wrapper .noUi-pips {
              top: 200%;
            }
            .slider-wrapper .noUi-pips .noUi-marker {
              display: none;
            }
            .slider-wrapper .noUi-pips .noUi-value {
              font-size: 0.9em;
              color: black;
              margin-left: -35px;
              -webkit-transform: rotate(290deg);
              -moz-transform: rotate(290deg);
              -o-transform: rotate(290deg);
              writing-mode: lr-tb;
            }
            .slider-wrapper .noUi-handle {
              font-size: 0.8em;
              background-color: #050457;
              box-shadow: none;
              border: 2px solid #337ab7;
              border-radius: 15px;
              width: 30px;
              height: 30px;
            }
            .slider-wrapper .noUi-handle:before, .slider-wrapper .noUi-handle:after {
              display: none;
            }
            .slider-wrapper .noUi-handle[data-handle="1"] .noUi-tooltip {
              bottom: -180%;
            }
            
            .slider {
              margin: 70px 20px 70px 20px;
            }
            
            .sample-submit-data {
              display: none;
            }

        `;
    }

    query(str) {
        return this.shadowRoot.querySelectorAll(str);
    }

    slider() {
        const _this = this;

        let totalMonthsShown = 12;

        let sliderElement = this.shadowRoot.getElementById('slider-div');
        this.sliderElement = sliderElement;

        let range = {
          'min': this.min,
          'max': this.max
        };

        // Create the slider
        noUiSlider.create(this.sliderElement, {

            start: [
                this.max-300000,
                this.max
            ],

            range: {
              'min': this.min,
              'max': this.max
            },

            behaviour: "tap-drag",
            step: 10000,
            tooltips: this.showTooltip,
            connect: true,
            animate: true,
            animationDuration: 600,
            pips: {
                mode: 'positions',
                values: [10, 20, 30, 40, 50, 60, 70, 80, 90],
                density: 5,
                format: {
                    to: function (value) {
                        return `<small>${moment(value).format('YYYY-MM-DD')}</small>
                                <br>
                                <strong>${moment(value).format('HH:mm:ss')}</strong>`;
                    },
                    from: function (value) {
                        return value;
                    }
                }
            }

        });

        // Remove the shortcut active class when manually setting a range.
        this.sliderElement.noUiSlider.on('start', function() {
          $(_this.query('.shortcuts li')).removeClass('active');
        });


        this.sliderElement.noUiSlider.on('update', (values, handle) => {
            const prefixes = ['Ettől', 'Eddig'];
            const index = parseInt(values[handle]);

          // Set the tooltip values.
          $(_this.query('.noUi-handle[data-handle="' + handle + '"]'))
              .find('.noUi-tooltip')
              .html(prefixes[handle] + '<br /><strong>' + moment(index).format('YYYY-MM-DD HH:mm:ss') + '</strong>');

          // Update the pips values.
            /*
          $(_this.query('.noUi-pips .noUi-value')).each(function() {
            let index = $(this).html();
            $(this).html(monthLabels[index]);
          });*/

          // Update the input elements.
          this.selectedFrom = moment(parseInt(values[0])).format('YYYY-MM-DD HH:mm:ss');
          this.selectedTo = moment(parseInt(values[1])).format('YYYY-MM-DD HH:mm:ss');

        });

        $(_this.query('.slider-wrapper .shortcuts li')).mousedown(function () {

          let monthPeriod = $(this).attr('data-min-range');


          _this.sliderElement.noUiSlider.set([_this.max - monthPeriod, _this.max]);

          $(_this.query('.shortcuts li')).removeClass('active');
          $(this).addClass('active');

        });

    }

    firstUpdated(_changedProperties) {
        this.min = moment(this.from).valueOf();
        this.max = moment(this.to).valueOf();

        afterNextRender(this, () => {
           this.slider();
        });
    }

    updated(_changedProperties) {
        // this.min = moment(this.from).valueOf();
        // this.max = moment(this.to).valueOf();
        this.shadowRoot.getElementById('slider-div').noUiSlider.updateOptions('range', {
            min: moment(this.from).valueOf(),
            max: moment(this.to).valueOf()
        });
    }

}

customElements.define('fmeter-datetime-range-slider', FmeterDatetimeRangeSlider);

import {LitElement, html, css} from 'lit-element';
import { afterNextRender } from "@polymer/polymer/lib/utils/render-status";
import '../components/fmeter-datetime-picker.js';

class FmeterDatetimeRangeSlider extends LitElement {
    static get properties() {
        return {
            min: { type: String },
            max: { type: String },
            from: { type: String, reflect: true },
            to: { type: String, reflect: true },
            showTooltip: { type: Boolean }
        };
    }

    constructor() {
        super();

        /* Default values */
        // this.min = moment().valueOf();
        // this.max = moment().endOf('day').valueOf();
        this.showTooltip = false;
    }

    attributeChangedCallback(name, oldval, newval) {
      // console.log(`SLIDER ATTRIBUTE CHANGED TO: ${name} - ${newval}`);
      if (this.sliderElement) {
          this.shadowRoot.getElementById('slider-div').noUiSlider.updateOptions({
            range: {
              min: this.convertedMin,
              max: this.convertedMax
            }
          });
      }

      
      super.attributeChangedCallback(name, oldval, newval);
    }

    render() {
        return html`
            
            <link 
                rel="stylesheet"
                href="/static/node_modules/nouislider/distribute/nouislider.min.css"
            />
            
            <div class="content">
              <div class="flex-1">
                      <fmeter-datetime-picker
                        label='Ettől'
                        date="${this.from}">
                      </fmeter-datetime-picker>
                      <fmeter-datetime-picker
                        label='Eddig'
                        date="${this.to}"
                      </fmeter-datetime-picker>
                  </div>
            
              <div class="slider-wrapper flex-2">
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
            .content {
                display: flex; /* or inline-flex */
            }
            
            .flex-1 {
                flex-grow: 1; 
            }
            
            .flex-2 {
                flex-grow: 2;
            }
            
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
              -webkit-transform: rotate(310deg);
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

    get sliderElement () {
        return this.shadowRoot.getElementById('slider-div');
    }

    get convertedMin () {
        return moment(this.min).valueOf();
    }

    get convertedMax () {
        return moment(this.max).valueOf();
    }

    query(str) {
        return this.shadowRoot.querySelectorAll(str);
    }

    slider() {
        const _this = this;

        // Create the slider
        noUiSlider.create(this.sliderElement, {

            start: [
                this.convertedMax-300000,
                this.convertedMax
            ],

            range: {
              'min': this.convertedMin,
              'max': this.convertedMax
            },

            behaviour: "tap-drag",
            step: 10000,
            tooltips: this.showTooltip,
            connect: true,
            animate: true,
            animationDuration: 600,
            pips: {
                mode: 'positions',
                values: [10, 30, 50, 70, 90],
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
          $(this.query('.noUi-handle[data-handle="' + handle + '"]'))
              .find('.noUi-tooltip')
              .html(prefixes[handle] + '<br /><strong>' + moment(index).format('YYYY-MM-DD HH:mm:ss') + '</strong>');

          // Update the pips values.
            /*
          $(_this.query('.noUi-pips .noUi-value')).each(function() {
            let index = $(this).html();
            $(this).html(monthLabels[index]);
          });*/

          // Update the input elements.
          this.from = moment(parseInt(values[0])).format('YYYY-MM-DD HH:mm:ss');
          this.to = moment(parseInt(values[1])).format('YYYY-MM-DD HH:mm:ss');

          this.dispatchEvent(new CustomEvent('from-changed'));
          this.dispatchEvent(new CustomEvent('to-changed'));
        });

        $(_this.query('.slider-wrapper .shortcuts li')).mousedown(function () {

          _this.sliderElement.noUiSlider.set([
              _this.convertedMax - $(this).attr('data-min-range'),
              _this.convertedMax
          ]);

          $(_this.query('.shortcuts li')).removeClass('active');
          $(this).addClass('active');

        });

    }

    firstUpdated(_changedProperties) {
        // alert(`this.min = ${this.min} \n this.max = ${this.max} \n\n ${this.min === this.max}`);

        afterNextRender(this, () => {
           this.slider();
        });
    }

}

customElements.define('fmeter-datetime-range-slider', FmeterDatetimeRangeSlider);

import {LitElement, html, css} from 'lit-element';
import { afterNextRender } from "@polymer/polymer/lib/utils/render-status";

class FmeterDatetimeRangeSlider extends LitElement {
    static get properties() {
        return {
            from: { type: String},
            to: { type: String},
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
                ${this.from}${this.min}<br>
                ${this.to}${this.max}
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
        const self = this;

        function leapYear(year) {
          return ((year % 4 == 0) && (year % 100 != 0)) || (year % 400 == 0);
        }

        let totalMonthsShown = 12;

        var today = new Date();
        var todayMonthIndex = today.getMonth();
        var todayYear = today.getFullYear();

        var monthSlider = this.shadowRoot.getElementById('slider-div');

        const months = [
            'Jan', 'Feb', 'Mar', 'Apr', 'May', 'June', 'July', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
        ];

        const daysInMonths = [31,28,31,30,31,30,31,31,30,31,30,31];

        var monthLabels = [];
        var monthYearLabels = [];
        var monthData = [];
        var lastDaysData = [];

        // Start iterator variables with today's year and month.
        var thisYear = todayYear;
        var thisMonth = todayMonthIndex;

        // Iterate backwards through all the months to display setting
        // the values of items on the scale
        for (let i = (totalMonthsShown - 1); i >= 0; i--) {

          monthYearLabels[i] = months[thisMonth] + ' ' + thisYear;
          monthLabels[i] = months[thisMonth];
          monthData[i] = thisYear + '-' + (thisMonth + 1);

          // February then ensure leap days are considered.
          if (thisMonth == 1 && leapYear(thisYear)) {
            lastDaysData[i] = 29;
          }
          else {
            lastDaysData[i] = daysInMonths[thisMonth];
          }

          // When month reaches January then decrement the year
          // and set the month to December for the next iteration.
          // For all other months then the only the month is decremented.
          if (thisMonth == 0) {
            thisMonth = 11;
            thisYear--;
          }
          else {
            thisMonth--;
          }

        }

        let range = {
          'min': this.min,
          'max': this.max
        };

        console.log(this.min);

        noUiSlider.create(monthSlider, {
            start: [range.max-300000, range.max],
            behaviour: "tap-drag",
            step: 10000,
            range: range,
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
        monthSlider.noUiSlider.on('start', function() {
          $(self.query('.shortcuts li')).removeClass('active');
        });


        monthSlider.noUiSlider.on('update', (values, handle) => {
            const prefixes = ['Ettől', 'Eddig'];
            const monthIndex = parseInt(values[handle]);



          if (handle == 0) {
            var day = 1;
          }
          else if (handle == 1) {
            var day = lastDaysData[monthIndex];
          }

          // Set the tooltip values.
          $(self.query('.noUi-handle[data-handle="' + handle + '"]'))
              .find('.noUi-tooltip')
              .html(prefixes[handle] + '<br /><strong>' + moment(monthIndex).format('YYYY-MM-DD HH:mm:ss') + '</strong>');

          // Update the pips values.
          $(self.query('.noUi-pips .noUi-value')).each(function() {
            let index = $(this).html();
            $(this).html(monthLabels[index]);
          });

          // Update the input elements.
          var minValueIndex = parseInt(values[0]);
          var maxValueIndex = parseInt(values[1]);

          this.selectedFrom = moment(minValueIndex).format('YYYY-MM-DD HH:mm:ss');
          this.selectedTo = moment(maxValueIndex).format('YYYY-MM-DD HH:mm:ss');

          $(self.query('input[name="month-range-min"]')).val(minValueIndex);
          $(self.query('input[name="month-range-max"]')).val(maxValueIndex);

        });

        const _this = this;
        $(self.query('.slider-wrapper .shortcuts li')).mousedown(function () {

          let monthPeriod = $(this).attr('data-min-range');


          monthSlider.noUiSlider.set([_this.max - monthPeriod, _this.max]);

          $(self.query('.shortcuts li')).removeClass('active');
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

}

customElements.define('fmeter-datetime-range-slider', FmeterDatetimeRangeSlider);

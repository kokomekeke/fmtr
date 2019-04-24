import {LitElement, html, css} from 'lit-element';
import { afterNextRender } from "@polymer/polymer/lib/utils/render-status";

class FmeterDatetimeRangeSlider extends LitElement {
    static get properties() {
        return {
            min: { type: Number },
            max: { type: Number },
            from: { type: Number },
            to: { type: Number }
        };
    }

    constructor() {
        super();

        afterNextRender(this, () => {
           this.slider();
        });

        /* Default values */
        this.min = 1524508456;
        this.max = 1556044458;
        this.from = this.min;
        this.to = this.max;
    }

    render() {
        return html`
            
            <link 
                rel="stylesheet"
                href="/static/node_modules/nouislider/distribute/nouislider.min.css"
            />
            
            <div class="content">
  
              <div class="month-slider-wrapper">
                <header>
                  <ul class="shortcuts">
                    <li data-min-range="31">30 nap</li>
                    <li data-min-range="6">30 perc</li>
                    <li data-min-range="3">10 perc</li>
                    <li class="active" data-min-range="1">5 perc</li>
                  </ul>
                  <!--<h3>Date range:</h3>-->
                </header>
                <div id="month-slider" class="slider"></div>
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
              width: 600px;
              margin: 100px auto;
            }
            
            .month-slider-wrapper {
              padding: 0 30px;
              border: 1px solid #eee;
            }
            .month-slider-wrapper .shortcuts {
              font-size: 0.8em;
              float: right;
              list-style: none;
              margin: -12px -25px 0 0;
              padding: 0;
            }
            .month-slider-wrapper .shortcuts li {
              float: left;
              padding: 10px;
              border: 1px solid #5bbce4;
              border-right: none;
              margin: 0;
            }
            .month-slider-wrapper .shortcuts li:nth-child(1) {
              border-radius: 5px 0 0 5px;
            }
            .month-slider-wrapper .shortcuts li:nth-child(4) {
              border-right: 1px solid #5bbce4;
              border-radius: 0 5px 5px 0;
            }
            .month-slider-wrapper .shortcuts li:hover {
              cursor: pointer;
              background-color: #b3e0f2;
            }
            .month-slider-wrapper .shortcuts li.active {
              background-color: #050457;
              color: white;
            }
            .month-slider-wrapper .noUi-connect {
              background-color: #050457;
              border: 2px solid #5bbce4;
              box-shadow: none;
            }
            .month-slider-wrapper .noUi-tooltip {
              white-space: nowrap;
            }
            .month-slider-wrapper .noUi-pips {
              top: 40%;
            }
            .month-slider-wrapper .noUi-pips .noUi-marker {
              display: none;
            }
            .month-slider-wrapper .noUi-pips .noUi-value {
              font-size: 0.8em;
            }
            .month-slider-wrapper .noUi-handle {
              font-size: 0.8em;
              background-color: #050457;
              box-shadow: none;
              border: 2px solid #5bbce4;
              border-radius: 15px;
              width: 30px;
              height: 30px;
            }
            .month-slider-wrapper .noUi-handle:before, .month-slider-wrapper .noUi-handle:after {
              display: none;
            }
            .month-slider-wrapper .noUi-handle[data-handle="1"] .noUi-tooltip {
              bottom: -225%;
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

        var totalMonthsShown = 12;

        var today = new Date();
        var todayMonthIndex = today.getMonth();
        var todayYear = today.getFullYear();

        var monthSlider = this.shadowRoot.getElementById('month-slider');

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
        }

        console.log(this.min);

        noUiSlider.create(monthSlider, {
            start: [range.min, range.max-100],
            step: 10000,
            range: range,
          tooltips: true,
          connect: true,
          animate: true,
            animationDuration: 600,
            /*
          pips: {
                mode: 'steps',
            // Force major pips for value.
            filter: function() {
              return 1;
            }
            }*/
        });

        // Remove the shortcut active class when manually setting a range.
        monthSlider.noUiSlider.on('start', function() {
          $(self.query('.shortcuts li')).removeClass('active');
        });


        monthSlider.noUiSlider.on('update', function (values, handle) {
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
              .html(prefixes[handle] + '<br /><strong>' + moment.unix(monthIndex).format('YYYY-MM-DD HH:mm:ss') + '</strong>');

          // Update the pips values.
          $(self.query('.noUi-pips .noUi-value')).each(function() {
            let index = $(this).html();
            $(this).html(monthLabels[index]);
          });

          // Update the input elements.
          var minValueIndex = parseInt(values[0]);
          var maxValueIndex = parseInt(values[1]);
          $(self.query('input[name="month-range-min"]')).val(minValueIndex);
          $(self.query('input[name="month-range-max"]')).val(maxValueIndex);

        });

        $(self.query('.month-slider-wrapper .shortcuts li')).mousedown(function() {
          var monthPeriod = $(this).attr('data-min-range');

          var newValues = [
            (totalMonthsShown - monthPeriod),
            (totalMonthsShown -1)
            ];

          monthSlider.noUiSlider.set(newValues);

          $(self.query('.shortcuts li')).removeClass('active');
          $(this).addClass('active');

        });

    }

    firstUpdated(_changedProperties) {

    }

}

customElements.define('fmeter-datetime-range-slider', FmeterDatetimeRangeSlider);

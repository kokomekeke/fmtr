import { LitElement, html, css } from 'lit-element';
import { getSchedules } from '../common/api.js'
import '../fmeter-pagination.js';

class FmeterUpcomingSchedulesView extends LitElement {
  connectedCallback() {
    super.connectedCallback();

  }

  static get properties() {
    return {
      schedules: { type: Array }
    };
  }

  constructor() {
    super();
    this.schedules = [];


    getSchedules().then((response) => {

        this.schedules = response.data;

    }).catch((error) => {
        console.error(error);
    })
  }

  static get styles() {
    return css`

        a,
        span,
        h1,
        h2,
        h3,
        span {
          text-decoration: none;
        }
        
        a:hover {
          color: #777;
        }
        
        #content {
          text-align: center;
        }
        
        .timeline {
          border-left: 0.25em solid #050457;
          background: #fafafa;
          margin: 2em auto;
          line-height: 1.4em;
          padding: 1em;
          padding-left: 3em;
          list-style: none;
          text-align: left;
          margin-left: 10em;
          margin-right: 3em;
          border-radius: 0.5em;
          min-width: 900px;
        }
        
        .event {
          min-width: 20em;
          width: 100%;
          vertical-align: middle;
          box-sizing: border-box;
          position: relative;
        }
        
        .timeline .event:before,
        .timeline .event:after {
          position: absolute;
          display: block;
          top: 1em;
        }
        
        .timeline .event:before {
          left: -14em;
          color: #000000;
          content: attr(data-date);
          text-align: right;
          font-weight: 100;
          font-size: 1em;
          min-width: 9em;
        }
        
        .timeline .event:after {
          box-shadow: 0 0 0 0.2em #050457;
          left: -3.5em;
          background-color: #FFFFFF;
          border-radius: 50%;
          height: 0.75em;
          width: 0.75em;
          content: "";
        }
        
        .timeline .event .member-location,
        .timeline .event .member-parameters {
          display: none;
        }
        
        .timeline .event:last-of-type .member-location,
        .timeline .event:last-of-type .member-parameters {
          display: block;
        }
        
        .member-infos {
          padding: 5px;
          text-align: left;
          position: relative;
        }
        
        .member-title {
          color: black;
          cursor: pointer;
          font-weight: 300;
        }
        
        .member-title:hover {
          color: #050457af;
        }
        
        hr {
          margin-top: 10px;
          margin-bottom: 10px;
          border: 0;
          border-top: 1px solid #eeeeee;
        }
        
        .hidden {
          display: None;
        }
       
    `;
  }

  toggle(event) {
      // TODO: Avoid using jQuery
      $(event.target).next().slideToggle();
  }

  render(){
    return html`

      <div id="content">
        <ul class="timeline ${this.schedules.length === 0 ? 'hidden':''}">
          
          <fmeter-pagination
                    id="paginator"
                    total="${this.schedules.length}"
                    page="${0}"
                    limit="${5}"
                    size="0"
                    class="layout self-end">
            </fmeter-pagination>
            
          ${this.schedules.map(schedule => html`
              
            <li class="event" data-date="${schedule.next_run_time}">
              <div class="member-infos">
                
                ${JSON.stringify(schedule)}
                
                <h3 @click="${this.toggle}" class='member-title'>
                    ${schedule.measure_name} - ${schedule.equipment_name}
                </h3>
                        
                <div style="display: none">
                    <hr>
                    <ul>
                        <li><strong>Indító: </strong>${schedule.creator.username} (${schedule.created_at})</li>
                        <li><strong>Típus: </strong>${schedule.type_translated} ${schedule.type_meta_text}</li>
                    </ul>
                </div>
              
            </li>
              
           `)}

          </ul>
        </div>
`;
  }
}

customElements.define('fmeter-upcoming-schedules-view', FmeterUpcomingSchedulesView);

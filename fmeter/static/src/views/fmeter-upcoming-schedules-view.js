import { LitElement, html, css } from 'lit-element';
import '../fmeter-pagination.js';

class FmeterUpcomingSchedulesView extends LitElement {
  connectedCallback() {
    super.connectedCallback();

  }

  static get properties() {
    return {
      data: { type: Object }
    };
  }

  constructor() {
    super();
    this.data = {
      total_count: 0,
      page: 1,
      items: []
    };
  }

  static get styles() {
    return css`
        :host {
            width: 800px;
            height: 400px;
        }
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
      event.target.nextElementSibling.classList.toggle('hidden')
      // $(event.target).next().slideToggle();
  }

  paginatorChanged(event) {

    fetch(`/api/schedulesV2?page=${event.target.page}`)
      .then(response => response.json())
      .then(json => {
        this.data = json;
      })
      .catch(error => console.log(error));

  }

  render(){
    return html`

      <div id="content">
        <ul class="timeline ${this.data.items.length === 0 ? 'hidden':''}">
          
          <fmeter-pagination
                    id="paginator"
                    total="${this.data.total_count}"
                    page="${this.data.page}"
                    @page-changed="${this.paginatorChanged}"
                    limit="${5}"
                    size="0"
                    class="layout self-end">
          </fmeter-pagination>
            
          ${this.data.items.map(schedule => html`
              
            <li class="event" data-date="${schedule.next_run_time ? schedule.next_run_time : ' - '}">
              <div class="member-infos">
                
                <h3 @click="${this.toggle}" class='member-title'>
                    ${schedule.measure_name} - ${schedule.equipment_name}
                </h3>
                        
                <div class="hidden">
                    <hr>
                    <ul>
                        <li><strong>Indító: </strong>${schedule.creator?schedule.creator.username:''} (${schedule.created_at})</li>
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

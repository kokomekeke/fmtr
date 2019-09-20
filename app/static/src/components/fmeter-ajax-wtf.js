import {LitElement, html, css} from 'lit-element';
import {unsafeHTML} from 'lit-html/directives/unsafe-html.js';


class FmeterAjaxWtf extends LitElement {
    static get properties() {
        return {
            action: ''
        };
    }

    constructor() {
        super();

    }

    firstUpdated(changedProperties) {
        this.formElement.addEventListener('submit', this.handleSubmit.bind(this));
    }

    render() {
        return html`
            <form id="form">
                ${unsafeHTML(this.innerHTML)}
            </form>
        `;
    }

    static get styles() {
        return css`
            
        `;
    }

    get formElement() {
        return this.shadowRoot.getElementById('form');
    }

    handleSubmit(event) {
        event.preventDefault();
      fetch(this.action, {
        method: 'post',
        body: new FormData(this.formElement)
      }).then((response) => {
        return response.json();
      }).then((data) => {
        console.log(data);
        alert(JSON.stringify(data));
      });


    }

}

customElements.define('fmeter-ajax-wtf', FmeterAjaxWtf);

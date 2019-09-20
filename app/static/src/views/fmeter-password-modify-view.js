import { LitElement, html, css } from 'lit-element';
import '@polymer/paper-input/paper-input.js';
import '@polymer/paper-button/paper-button.js';
import '../common/icons.js';
import { formCss } from "../common/shared-styles";


class FmeterPasswordModifyView extends LitElement {

  static get styles() {
    return css`
      ${formCss}
    `;
  }

  render() {
    return html`
         
         <h2>${_("modify password")}</h2>
         
         <paper-input
            type='password'
            label=${_("current password")}
         ></paper-input>
         
         <paper-input
            type='password'
            label=${_("new password")}
         ></paper-input>
         
         <paper-input
            type='password'
            label=${_("confirm password")}
         ></paper-input>
         
         <paper-button
            @click=${this.onSubmit}
         >${_("modify password")}!</paper-button>
    `;
  }

  get formIsValid() {
    return true;
  }

  submit() {
    if (this.formIsValid) {
      alert();
    }
  }

}

customElements.define('fmeter-password-modify-view', FmeterPasswordModifyView);

/*
  TODO: https://codepen.io/anon/pen/zXOpoW
*/
import { LitElement, html, css } from 'lit-element';

class FmeterModal extends LitElement {
  static get properties() {
    return {
      visible: { type: Boolean },
      closeLocation: { type: String },
      slotPadding: { type: Number }
    };
  }

  static get styles() {
    return css`
      .modal {
        z-index: 1001;
        display: none;
        position: fixed;
        top: 0;
        right: 0;
        bottom: 0;
        left: 0;
        padding: 55px;
        //overflow: auto;
        background-color: rgba(0, 0, 0, 0.88);
        -webkit-animation-duration: 0.35s;
                animation-duration: 0.35s;
        -webkit-animation-fill-mode: both;
                animation-fill-mode: both;
        -webkit-animation-name: fadeIn;
                animation-name: fadeIn;
        /* Modifiers */
        /* States */
      }
      .modal__dialog {
        position: relative;
        /* max-width: 900px; */
        /* padding: 20px; */
        margin: auto;
        border-radius: 4px;
        background-color: #fff;
      }
      
      .modal__dialog__outer {
        position: relative;
        /*max-width: 900px;*/
        padding: 60px;
        margin: auto;
        background-color: transparent;
      }
      
      .modal__close {
        position: absolute;
        top: 20px;
        right: 20px;
        padding: 0;
        border: none;
        color: #ccc;
        background-color: transparent;
        background-image: none;
        font-size: 45px;
      }
      .modal__close:focus {
        outline: 0;
      }
      
      .modal__close:hover {
        color: #ff0000;
        cursor: pointer;
      }
      
      .modal__header {
        /*border-bottom: 1px solid #e2e2e2;*/
      }
      .modal__title {
        padding: 10px;
        color: rgb(5, 4, 87);
        text-transform: uppercase;
        font-weight: 300;
      }
      .modal__content {
        font-size: 13px;
        line-height: 1.6;
        color: #555;
      }
      .modal__footer {
        padding-top: 20px;
        /* border-top: 1px solid #e2e2e2; */
        text-align: right;
      }
      .modal--fullscreen .modal__dialog {
        width: 100%;
        max-width: none;
        height: 100%;
        border-radius: 0;
      }
      .modal.modal-active {
        display: flex;
      }
      /* Animation */
      @-webkit-keyframes fadeIn {
        0% {
          opacity: 0;
        }
        100% {
          opacity: 1;
        }
      }
      @keyframes fadeIn {
        0% {
          opacity: 0;
        }
        100% {
          opacity: 1;
        }
      }
      
    `;
  }

  constructor() {
    super();

    this.closeLocation = 'outside-close';
    this.slotPadding = 20;
  }

  hide() {
    this.visible = false;
  }

  show() {
    this.visible = true;
  }

  render(){
    return html`

      <!-- Sample Modal -->
      <div id="modal" class="modal ${this.visible ? 'modal-active' : ''}">
          
            ${this.closeLocation === 'outside' ?
              html`<button class="modal__close" @click="${() => this.visible = false}">×</button>`: html``
            }
            <div class="modal__dialog__outer">
            
              ${this.closeLocation === 'outside-close' ?
                html`<button class="modal__close" @click="${() => this.visible = false}">×</button>`: html``
              }
              
              <div id="modalDialog" class="modal__dialog" style="padding: ${this.slotPadding}px">
              
                  <header class="modal__header">
                      <h3 class="modal__title"><slot name="title"><!--[ title ]--></slot></h3>            
                    ${this.closeLocation === 'inside' ?
                      html`<button class="modal__close" @click="${() => this.visible = false}">×</button>`: html``
                    }
              </header>
              
              <div class="modal__content">
                <slot name="content"><!--[ content ]--></slot>
              </div>
              
              <footer class="modal__footer">
                <slot name="footer"><!--[ footer ]--></slot>
              </footer>
              
            </div>
          </div>
          
      </div>
      <!--
    
      <div class="modal" data-modal-name="sample-modal2" data-modal-dismiss>
          <div class="modal__dialog">
          
          
              <header class="modal__header">
                  <h3 class="modal__title">Clicking the background will dismiss the modal</h3>
              </header>
              <div class="modal__content">
                  <p>Simply add the data attribute "data-modal-dismiss" in the parent in order to do so</p>
              </div>
              
              
              
          </div>
      </div>


      <div class="modal modal--fullscreen" data-modal-name="sample-modal3">
          <div class="modal__dialog">
          
          
              <button class="modal__close" data-modal-dismiss>×</button>
              <header class="modal__header">
                  <h3 class="modal__title">Fullscreen modal</h3>
              </header>
              <div class="modal__content">
                  <p>Add modifier modal--fullscreen in modal class</p>
                  <p>Lorem ipsum dolor sit amet, consectetur adipisicing elit. Alias officiis voluptatum cumque suscipit, ea impedit laudantium explicabo veritatis magnam aliquid ad, eaque nemo quas laborum harum assumenda! Ea fugiat atque quo, hic voluptas enim quod natus. Reprehenderit quaerat beatae nisi expedita suscipit amet, eaque, vel consequatur dolor iste odit numquam aspernatur illo dicta facilis tempore aliquid deserunt temporibus facere ut. Provident, quam tempora accusantium vero asperiores accusamus impedit ratione repellat. Saepe ad, ab exercitationem porro deserunt ipsum iste laborum veritatis veniam ducimus neque ex harum quod adipisci, reprehenderit hic, dicta explicabo iusto excepturi. Pariatur unde dolores officia numquam, totam, quas.</p>
              </div>
              <footer class="modal__footer">
                  <button  data-modal-dismiss class="demo__btn">Dismiss</button>
              </footer>
              
              
              
          </div>
      </div> -->
  `;
  }
}

customElements.define('fmeter-modal', FmeterModal);

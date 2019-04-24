import {LitElement, html, css} from 'lit-element';

class FmeterWaterfall extends LitElement {
    static get properties() {
        return {};
    }

    constructor() {
        super();

        /* Default values */
    }

    render() {
        return html`

      <!-- Imports -->
      <link rel="stylesheet" href="/static/node_modules/jquery.easyui/themes/black/easyui.css">
      <link rel="stylesheet" href="/static/node_modules/jquery.easyui/themes/icon.css">
      <link rel="stylesheet" href="/static/node_modules/jquery.easyui/themes/color.css">
      <script src="/static/node_modules/jquery.easyui/jquery.min.js"></script>
      <script src="/static/node_modules/jquery.easyui/jquery.easyui.min.js"></script>
      
      <div id="waterfall" class="sgxWaterfall"><!-- Waterfall injected here --></div>
      
    `;
    }

    static get styles() {
        return css`
            
      .sgxWaterfall {
        background-color: #d0d0b0;  
        border-radius: 5px;
        padding: 10px;
      }
      
      .sgxWaterfall .controller {
        margin: 20px 0px 10px 0px;
      }
      
      .sgxWaterfall .controller .element {
        margin: 5px 0px;
      }
      
      .sgxWaterfall .controller .title {
        display: block;
        margin: 10px 0px;
      }
      
      .sgxWaterfall .controller .element .caption {
        display: table-cell;
        vertical-align: middle;
        width: 100px;
      }
      
      .sgxWaterfall .controller .element .content {
        display: table-cell;
      }
      
      .sgxWaterfall #fileselector.controller,
      .sgxWaterfall #horizontal.controller #pixel_width.element,
      .sgxWaterfall #vertical.controller #pixel_height.element {
        margin: 20px 0px 10px 0px;
      }
      
    `;
    }

    firstUpdated(_changedProperties) {
        const wf = this.shadowRoot.querySelector('#waterfall');

        // check
        if (!window.File || !window.FileReader || !window.FileList || !window.Blob) {
            alert("The File APIs are not fully supported in this browser.");
        } else {
            $(wf).sgxWaterfall({
                width: 640,
                height: 400,
                datasource: {
                    type: "localfile"
                },
                controllers: {
                    gain: {
                        display: true,
                        min: 0,
                        max: 5,
                        step: 0.1,
                        value: 1
                    },
                    offset: {
                        display: true,
                        min: -100,
                        max: 100,
                        step: 1,
                        value: -75,
                    },
                    resize: {
                        display: true
                    },
                    scales: {
                        horizontal: {
                            display: true,
                            enabled: true,
                            fit: true,
                            divider: {
                                minor: 5000,
                                major: 50000
                            }
                        },
                        vertical: {
                            display: true,
                            enabled: true,
                            fit: true,
                            mode: "absolute",
                            divider: {
                                minor: 60,
                                major: 300
                            }
                        }
                    },
                    waterfall: {
                        pixel: {
                            width: 1,
                            height: 1
                        }
                    }
                },
                running: true
            });
        }

    }

}

customElements.define('fmeter-waterfall', FmeterWaterfall);

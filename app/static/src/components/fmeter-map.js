import { LitElement, html, css } from 'lit-element';

class FmeterMap extends LitElement {
  static get properties() {
    return {
      longitude: { type: Number },
      latitude: { type: Number },
      markers: { type: Array }
    };
  }

  constructor() {
    super();

    /* Default values */
    this.longitude = 47.2284;
    this.latitude = 18.5264;
    this.zoom = 6;
    this.markers = [];
  }

  render() {
    return html`
         <link rel="stylesheet" href="/static/node_modules/leaflet/dist/leaflet.css" />
         <div id="leaflet-map-container"></div>
    `;
  }

  static get styles() {
    return css`
      #leaflet-map-container {
       height: 480px;
       width: 800px; 
     }
    `;
  }

  firstUpdated(_changedProperties) {
    const mapHtmlElement= this.shadowRoot.querySelector('#leaflet-map-container');

    this.map = L.map(mapHtmlElement).setView([this.longitude, this.latitude], this.zoom);

      this.greenIcon = new L.icon({
          iconUrl: '/static/node_modules/leaflet/dist/images/marker-icon.png',
          shadowUrl: '/static/node_modules/leaflet/dist/images/marker-shadow.png',

          iconAnchor:   [12, 41], // point of the icon which will correspond to marker's location
          shadowAnchor: [12, 41],  // the same for the shadow
      });

      /* Loading tiles from server */
      L.tileLayer('/map-tiles/{z}/{x}/{y}.png', {
         tms: true,
        maxZoom: 6
      }).addTo(this.map);

      this.markersLayer = new L.LayerGroup();
      this.markersLayer.addTo(this.map);

  }

  renderMarkers() {
    /* Rendering markers */
    this.markersLayer.clearLayers();

    this.markers.forEach((item) => {
      this.markersLayer.addLayer(L.marker([item.longitude, item.latitude], {icon: this.greenIcon}));
    });

  }

  moveMap() {
      this.map.setView([this.longitude, this.latitude], this.zoom)
  }

   updated(changedProperties) {
    console.log(changedProperties);

    changedProperties.forEach((oldValue, propName) => {
      switch(propName) {
        case 'markers':
          this.renderMarkers();
        break;

        case 'longitude':
        case 'latitude':
          this.moveMap();
        break;
      }
    });
  }

}

customElements.define('fmeter-map', FmeterMap);

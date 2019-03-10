/*
@license
Copyright (c) 2016 The Polymer Project Authors. All rights reserved.
This code may only be used under the BSD style license found at http://polymer.github.io/LICENSE.txt
The complete set of authors may be found at http://polymer.github.io/AUTHORS.txt
The complete set of contributors may be found at http://polymer.github.io/CONTRIBUTORS.txt
Code distributed by Google as part of the polymer project is also
subject to an additional IP rights grant found at http://polymer.github.io/PATENTS.txt
*/

import { PolymerElement, html } from '@polymer/polymer';
import '@polymer/paper-input/paper-input-container.js'
import '@polymer/iron-input/iron-input.js'

/*
    A miért:
        Bootstrap datetime picker bele injectálja magát a paper-input shadow domjába, és ott nincs meg a
        a bootstrap datetimepicker CSS fajl/Bootstrap ikonok tartalma.
        Ezért kell manuálisan létrehozni egy "paper-input-ot"

    TODO: Jobb megoldás? esetleg Polymer nativ megoldas hasznalata?
        Ez a megoldás eléggé hasonlít arra amit most hasznalunk, csak Polymerben megvalósítva:
        https://www.webcomponents.org/element/@fooloomanzoo/datetime-picker
*/

class FmeterDatetimePickerElement extends PolymerElement {

  static get template() {
    return html`
        <script type="text/javascript" src="../node_modules/jquery/dist/jquery.min.js"></script>
        <script type="text/javascript" src="../js/bootstrap-datetimepicker.min.js"></script>
        <style>
            .dropdown-menu {
              position: absolute;
              top: 100%;
              left: 0;
              z-index: 1000;
              display: none;
              float: left;
              min-width: 160px;
              padding: 5px 0;
              margin: 2px 0 0;
              font-size: 14px;
              text-align: left;
              list-style: none;
              background-color: #fff;
              -webkit-background-clip: padding-box;
                      background-clip: padding-box;
              border: 1px solid #ccc;
              border: 1px solid rgba(0, 0, 0, .15);
              border-radius: 4px;
              -webkit-box-shadow: 0 6px 12px rgba(0, 0, 0, .175);
                      box-shadow: 0 6px 12px rgba(0, 0, 0, .175);
            }

            /* Bootstrap3 - DT miatti workaround a Paperinput CSS Scopeja miatt. */
            input {
                position: relative;
                outline: none;
                box-shadow: none;
                margin: 0;
                padding: 0;
                width: 100%;
                max-width: 100%;
                background: transparent;
                border: none;
                color: var(--paper-input-container-input-color, var(--primary-text-color));
                -webkit-appearance: none;
                text-align: inherit;
                vertical-align: bottom;
                min-width: 0;
                font-family: var(--paper-font-subhead_-_font-family);
                -webkit-font-smoothing: var(--paper-font-subhead_-_-webkit-font-smoothing);
                font-size: var(--paper-font-subhead_-_font-size);
                font-weight: var(--paper-font-subhead_-_font-weight);
                line-height: var(--paper-font-subhead_-_line-height);
            }

             @font-face {
              font-family: 'Glyphicons Halflings';

              src: url('../fonts/glyphicons-halflings-regular.eot');
              src: url('../fonts/glyphicons-halflings-regular.eot?#iefix') format('embedded-opentype'), url('../fonts/glyphicons-halflings-regular.woff2') format('woff2'), url('../fonts/glyphicons-halflings-regular.woff') format('woff'), url('../fonts/glyphicons-halflings-regular.ttf') format('truetype'), url('../fonts/glyphicons-halflings-regular.svg#glyphicons_halflingsregular') format('svg');
            }
            .glyphicon {
              position: relative;
              top: 1px;
              display: inline-block;
              font-family: 'Glyphicons Halflings';
              font-style: normal;
              font-weight: normal;
              line-height: 1;

              -webkit-font-smoothing: antialiased;
              -moz-osx-font-smoothing: grayscale;
            }

            .glyphicon-chevron-left:before {
              content: "\\e079";
            }
            .glyphicon-chevron-right:before {
              content: "\\e080";
            }
            .glyphicon-chevron-up:before {
              content: "\\e113";
            }
            .glyphicon-chevron-down:before {
              content: "\\e114";
            }

            /*!
             * Datetimepicker for Bootstrap 3
             * version : 4.17.47
             * https://github.com/Eonasdan/bootstrap-datetimepicker/
             */

            .bootstrap-datetimepicker-widget {
              list-style: none;
            }
            .bootstrap-datetimepicker-widget.dropdown-menu {
              display: block;
              margin: 2px 0;
              padding: 4px;
              width: 15em;
              max-width: 15em;
            }
            .bootstrap-datetimepicker-widget .col-md-6 {
              width: 100%;
            }
            .bootstrap-datetimepicker-widget.dropdown-menu:before,
            .bootstrap-datetimepicker-widget.dropdown-menu:after {
              content: '';
              display: inline-block;
              position: absolute;
            }
            .bootstrap-datetimepicker-widget.dropdown-menu.bottom:before {
              border-left: 7px solid transparent;
              border-right: 7px solid transparent;
              border-bottom: 7px solid #ccc;
              border-bottom-color: rgba(0, 0, 0, 0.2);
              top: -7px;
              left: 7px;
            }
            .bootstrap-datetimepicker-widget.dropdown-menu.bottom:after {
              border-left: 6px solid transparent;
              border-right: 6px solid transparent;
              border-bottom: 6px solid white;
              top: -6px;
              left: 8px;
            }
            .bootstrap-datetimepicker-widget.dropdown-menu.top:before {
              border-left: 7px solid transparent;
              border-right: 7px solid transparent;
              border-top: 7px solid #ccc;
              border-top-color: rgba(0, 0, 0, 0.2);
              bottom: -7px;
              left: 6px;
            }
            .bootstrap-datetimepicker-widget.dropdown-menu.top:after {
              border-left: 6px solid transparent;
              border-right: 6px solid transparent;
              border-top: 6px solid white;
              bottom: -6px;
              left: 7px;
            }
            .bootstrap-datetimepicker-widget.dropdown-menu.pull-right:before {
              left: auto;
              right: 6px;
            }
            .bootstrap-datetimepicker-widget.dropdown-menu.pull-right:after {
              left: auto;
              right: 7px;
            }
            .bootstrap-datetimepicker-widget .list-unstyled {
              margin: 0;
            }
            .bootstrap-datetimepicker-widget a[data-action] {
              padding: 6px 0;
            }
            .bootstrap-datetimepicker-widget a[data-action]:active {
              box-shadow: none;
            }
            .bootstrap-datetimepicker-widget .timepicker-hour,
            .bootstrap-datetimepicker-widget .timepicker-minute,
            .bootstrap-datetimepicker-widget .timepicker-second {
              width: 14px;
              font-weight: bold;
              font-size: 1.0em;
              margin: 0;
            }
            .bootstrap-datetimepicker-widget button[data-action] {
              padding: 6px;
            }

            .bootstrap-datetimepicker-widget .btn {
              color: #050457;
            }

            .bootstrap-datetimepicker-widget .btn[data-action="#050457tHours"]::after {
              position: absolute;
              width: 1px;
              height: 1px;
              margin: -1px;
              padding: 0;
              overflow: hidden;
              clip: rect(0, 0, 0, 0);
              border: 0;
              content: "#050457t Hours";
            }
            .bootstrap-datetimepicker-widget .btn[data-action="#050457tMinutes"]::after {
              position: absolute;
              width: 1px;
              height: 1px;
              margin: -1px;
              padding: 0;
              overflow: hidden;
              clip: rect(0, 0, 0, 0);
              border: 0;
              content: "#050457t Minutes";
            }
            .bootstrap-datetimepicker-widget .btn[data-action="decrementHours"]::after {
              position: absolute;
              width: 1px;
              height: 1px;
              margin: -1px;
              padding: 0;
              overflow: hidden;
              clip: rect(0, 0, 0, 0);
              border: 0;
              content: "Decrement Hours";
            }
            .bootstrap-datetimepicker-widget .btn[data-action="decrementMinutes"]::after {
              position: absolute;
              width: 1px;
              height: 1px;
              margin: -1px;
              padding: 0;
              overflow: hidden;
              clip: rect(0, 0, 0, 0);
              border: 0;
              content: "Decrement Minutes";
            }
            .bootstrap-datetimepicker-widget .btn[data-action="showHours"]::after {
              position: absolute;
              width: 1px;
              height: 1px;
              margin: -1px;
              padding: 0;
              overflow: hidden;
              clip: rect(0, 0, 0, 0);
              border: 0;
              content: "Show Hours";
            }
            .bootstrap-datetimepicker-widget .btn[data-action="showMinutes"]::after {
              position: absolute;
              width: 1px;
              height: 1px;
              margin: -1px;
              padding: 0;
              overflow: hidden;
              clip: rect(0, 0, 0, 0);
              border: 0;
              content: "Show Minutes";
            }
            .bootstrap-datetimepicker-widget .btn[data-action="togglePeriod"]::after {
              position: absolute;
              width: 1px;
              height: 1px;
              margin: -1px;
              padding: 0;
              overflow: hidden;
              clip: rect(0, 0, 0, 0);
              border: 0;
              content: "Toggle AM/PM";
            }
            .bootstrap-datetimepicker-widget .btn[data-action="clear"]::after {
              position: absolute;
              width: 1px;
              height: 1px;
              margin: -1px;
              padding: 0;
              overflow: hidden;
              clip: rect(0, 0, 0, 0);
              border: 0;
              content: "Clear the picker";
            }
            .bootstrap-datetimepicker-widget .btn[data-action="today"]::after {
              position: absolute;
              width: 1px;
              height: 1px;
              margin: -1px;
              padding: 0;
              overflow: hidden;
              clip: rect(0, 0, 0, 0);
              border: 0;
              content: "Set the date to today";
            }
            .bootstrap-datetimepicker-widget .picker-switch {
              text-align: center;
            }
            .bootstrap-datetimepicker-widget .picker-switch::after {
              position: absolute;
              width: 1px;
              height: 1px;
              margin: -1px;
              padding: 0;
              overflow: hidden;
              clip: rect(0, 0, 0, 0);
              border: 0;
              content: "Toggle Date and Time Screens";
            }
            .bootstrap-datetimepicker-widget .picker-switch td {
              padding: 0;
              margin: 0;
              height: auto;
              width: auto;
              line-height: inherit;
            }
            .bootstrap-datetimepicker-widget .picker-switch td span {
              line-height: 2.5;
              height: 2.5em;
              width: 100%;
            }
            .bootstrap-datetimepicker-widget table {
              width: 100%;
              margin: 0;
            }
            .bootstrap-datetimepicker-widget table td,
            .bootstrap-datetimepicker-widget table th {
              text-align: center;
              border-radius: 4px;
            }
            .bootstrap-datetimepicker-widget table th {
              height: 20px;
              line-height: 20px;
              width: 20px;
            }
            .bootstrap-datetimepicker-widget table th.picker-switch {
              width: 145px;
            }
            .bootstrap-datetimepicker-widget table th.disabled,
            .bootstrap-datetimepicker-widget table th.disabled:hover {
              background: none;
              color: #777777;
              cursor: not-allowed;
            }
            .bootstrap-datetimepicker-widget table th.prev::after {
              position: absolute;
              width: 1px;
              height: 1px;
              margin: -1px;
              padding: 0;
              overflow: hidden;
              clip: rect(0, 0, 0, 0);
              border: 0;
              content: "Previous Month";
            }
            .bootstrap-datetimepicker-widget table th.next::after {
              position: absolute;
              width: 1px;
              height: 1px;
              margin: -1px;
              padding: 0;
              overflow: hidden;
              clip: rect(0, 0, 0, 0);
              border: 0;
              content: "Next Month";
            }
            .bootstrap-datetimepicker-widget table thead tr:first-child th {
              cursor: pointer;
            }
            .bootstrap-datetimepicker-widget table thead tr:first-child th:hover {
              background: #eeeeee;
            }
            .bootstrap-datetimepicker-widget table td {
            }
            .bootstrap-datetimepicker-widget table td.cw {
              font-size: 1.0em;
              height: 20px;
              line-height: 20px;
              color: #777777;
            }
            .bootstrap-datetimepicker-widget table td.day {
              height: 20px;
              line-height: 20px;
              width: 20px;
            }
            .bootstrap-datetimepicker-widget table td.day:hover,
            .bootstrap-datetimepicker-widget table td.hour:hover,
            .bootstrap-datetimepicker-widget table td.minute:hover,
            .bootstrap-datetimepicker-widget table td.second:hover {
              background: #eeeeee;
              cursor: pointer;
            }
            .bootstrap-datetimepicker-widget table td.old,
            .bootstrap-datetimepicker-widget table td.new {
              color: #777777;
            }
            .bootstrap-datetimepicker-widget table td.today {
              position: relative;
            }
            .bootstrap-datetimepicker-widget table td.today:before {
              content: '';
              display: inline-block;
              border: solid transparent;
              border-width: 0 0 7px 7px;
              border-bottom-color: #050457;
              border-top-color: rgba(0, 0, 0, 0.2);
              position: absolute;
              bottom: 4px;
              right: 4px;
            }
            .bootstrap-datetimepicker-widget table td.active,
            .bootstrap-datetimepicker-widget table td.active:hover {
              background-color: #050457;
              color: #fff;
              text-shadow: 0 -1px 0 rgba(0, 0, 0, 0.25);
            }
            .bootstrap-datetimepicker-widget table td.active.today:before {
              border-bottom-color: #fff;
            }
            .bootstrap-datetimepicker-widget table td.disabled,
            .bootstrap-datetimepicker-widget table td.disabled:hover {
              background: none;
              color: #777777;
              cursor: not-allowed;
            }
            .bootstrap-datetimepicker-widget table td span {
              display: inline-block;
              margin: 2px 1.5px;
              cursor: pointer;
              border-radius: 4px;
            }
            .bootstrap-datetimepicker-widget table td span:hover {
              background: #eeeeee;
            }
            .bootstrap-datetimepicker-widget table td span.active {
              background-color: #050457;
              color: #fff;
              text-shadow: 0 -1px 0 rgba(0, 0, 0, 0.25);
            }
            .bootstrap-datetimepicker-widget table td span.old {
              color: #777777;
            }
            .bootstrap-datetimepicker-widget table td span.disabled,
            .bootstrap-datetimepicker-widget table td span.disabled:hover {
              background: none;
              color: #777777;
              cursor: not-allowed;
            }
            .bootstrap-datetimepicker-widget.usetwentyfour td.hour {
              height: 27px;
              line-height: 27px;
            }
            .bootstrap-datetimepicker-widget.wider {
              width: 21em;
            }
            .bootstrap-datetimepicker-widget .datepicker-decades .decade {
              line-height: 1.8em !important;
            }
            .input-group.date .input-group-addon {
              cursor: pointer;
            }
            .sr-only {
              position: absolute;
              width: 1px;
              height: 1px;
              margin: -1px;
              padding: 0;
              overflow: hidden;
              clip: rect(0, 0, 0, 0);
              border: 0;
            }
        </style>
        
        <paper-input-container>
            <label slot="label">{{label}}</label>
            <iron-input bind-value="{{date}}" slot="input">
                <input  id="dt" value="{{value::input}}">
            </iron-input>
        </paper-input-container>
    `;
  }

     static get properties() {
        return {
            label: {
                type: String,
                notify: true
            },
            date: {
                type: String,
                notify: true,
                reflectToAttribute: true
            }
        };
    }

    connectedCallback() {
        super.connectedCallback();

        $(this.$.dt).datetimepicker({
            format: 'YYYY-MM-DD HH:mm:ss',
            sideBySide: true,
            locale: 'hu'
            /* Így lehetne ikonokat felülírni és akkor nem kellene behúznia glyphicon fontot.
                Ezt nem sikerült össze hozni mert svg css contentkent nem mukodott.
                FIXME: Saját ikonok használata, Glyphicon import helyett.
            icons: {
                time: 'glyphicon glyphicon-time',
                date: 'glyphicon glyphicon-calendar',
                up: 'glyphicon glyphicon-chevron-up',
                down: 'glyphicon glyphicon-chevron-down',
                previous: 'glyphicon glyphicon-backward',
                next: 'glyphicon glyphicon-chevron-right',
                today: 'glyphicon glyphicon-screenshot',
                clear: 'glyphicon glyphicon-trash',
                close: 'glyphicon glyphicon-remove'
            }
            */
        });

    }

}

customElements.define('fmeter-datetime-picker-element', FmeterDatetimePickerElement);

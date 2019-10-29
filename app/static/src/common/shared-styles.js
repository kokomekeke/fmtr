import { html } from '@polymer/polymer/polymer-element.js';
import { css } from 'lit-element';
import '@polymer/iron-flex-layout/iron-flex-layout-classes.js';



export const formCss = css`
        paper-button {
        color: #fff;
        background-color: #050457;
        border-color: #050457;

        display: inline-block;
        padding: 6px 12px;
        margin-bottom: 0;
        font-size: 14px;
        font-weight: normal;
        line-height: 1.42857143;
        text-align: center;
        white-space: nowrap;
        vertical-align: middle;

        touch-action: manipulation;
        cursor: pointer;

        user-select: none;
        background-image: none;
        border: 1px solid transparent;
        border-radius: 4px;
        /*font-family: 'Roboto', 'Noto', sans-serif;*/
        /*font-weight: normal;*/
        /*font-size: 12px;*/
        /*-webkit-font-smoothing: antialiased;*/
    }
    
    paper-checkbox {
      --paper-checkbox-checked-color: #050457;
      --paper-checkbox-checked-ink-color: #050457;
    }

    div.layout-load {
        @apply --layout-vertical;
        @apply --layout-center;
        margin: 16px;
    }

    /*paper-icon-button,*/
    /*paper-checkbox {*/
        /*color: black;*/
    /*}*/

    paper-icon-button.btn-danger {
        color: #d9534f;
        background-color: transparent;
        border: none;
    }

    paper-button.small {
        padding: 3px 3px;
        font-size: 12px;
    }

    paper-button.small iron-icon {
        width: 12px;
        height: 12px;
    }
`;

export const sharedStyles = html`
    <style include="iron-flex iron-flex-reverse iron-flex-alignment"></style>
    <style>
            .spinner {
                -webkit-animation-name: spin;
                -webkit-animation-duration: 4000ms;
                -webkit-animation-iteration-count: infinite;
                -webkit-animation-timing-function: linear;
                -moz-animation-name: spin;
                -moz-animation-duration: 4000ms;
                -moz-animation-iteration-count: infinite;
                -moz-animation-timing-function: linear;
                -ms-animation-name: spin;
                -ms-animation-duration: 4000ms;
                -ms-animation-iteration-count: infinite;
                -ms-animation-timing-function: linear;
                animation-name: spin;
                animation-duration: 4000ms;
                animation-iteration-count: infinite;
                animation-timing-function: linear;
            }
    
            .w100 {
                width:100%;
            }
            .delete-status paper-progress {
                --paper-progress-active-color: red;
            }

            .panel {
                padding: 19px;
                margin-bottom: 20px;
                background-color: #f5f5f5;
                border: 1px solid #e3e3e3;
                border-radius: 4px;
                -webkit-box-shadow: inset 0 1px 1px rgba(0, 0, 0, .05);
                box-shadow: inset 0 1px 1px rgba(0, 0, 0, .05);
            }

            .delete-status {
                font-size: 12px;
            }

            
            span.label.label-info {
                background-color: #5bc0de;
                display: inline;
                padding: .2em .6em .3em;
                font-size: 75%;
                font-weight: bold;
                line-height: 1;
                color: #fff;
                text-align: center;
                white-space: nowrap;
                vertical-align: baseline;
                border-radius: .25em;
            }

            paper-icon-item.item,
            paper-item.item {
                border: 1px solid #e3e3e3;
            }

            .gly-spin {
                -webkit-animation: spin 2s infinite linear;
                -moz-animation: spin 2s infinite linear;
                -o-animation: spin 2s infinite linear;
                animation: spin 2s infinite linear;
            }

            @-moz-keyframes spin {
                0% {
                    -moz-transform: rotate(0deg);
                }
                100% {
                    -moz-transform: rotate(359deg);
                }
            }

            @-webkit-keyframes spin {
                0% {
                    -webkit-transform: rotate(0deg);
                }
                100% {
                    -webkit-transform: rotate(359deg);
                }
            }

            @-o-keyframes spin {
                0% {
                    -o-transform: rotate(0deg);
                }
                100% {
                    -o-transform: rotate(359deg);
                }
            }

            @keyframes spin {
                0% {
                    -webkit-transform: rotate(0deg);
                    transform: rotate(0deg);
                }
                100% {
                    -webkit-transform: rotate(359deg);
                    transform: rotate(359deg);
                }
            }

            @media (min-width: 768px ) {
                .logo {
                    padding-top: 10px !important;
                    padding-left: 0 !important;
                    padding-bottom: 0 !important;
                }
            }
                paper-button {
        color: #fff;
        background-color: #050457;
        border-color: #050457;

        display: inline-block;
        padding: 6px 12px;
        margin-bottom: 0;
        font-size: 14px;
        font-weight: normal;
        line-height: 1.42857143;
        text-align: center;
        white-space: nowrap;
        vertical-align: middle;

        touch-action: manipulation;
        cursor: pointer;

        user-select: none;
        background-image: none;
        border: 1px solid transparent;
        border-radius: 4px;
        /*font-family: 'Roboto', 'Noto', sans-serif;*/
        /*font-weight: normal;*/
        /*font-size: 12px;*/
        /*-webkit-font-smoothing: antialiased;*/
    }
            
            paper-checkbox {
              --paper-checkbox-checked-color: #050457;
              --paper-checkbox-checked-ink-color: #050457;
            }
        
            div.layout-load {
                @apply --layout-vertical;
                @apply --layout-center;
                margin: 16px;
            }
        
            /*paper-icon-button,*/
            /*paper-checkbox {*/
                /*color: black;*/
            /*}*/
        
            paper-icon-button.btn-danger {
                color: #d9534f;
                background-color: transparent;
                border: none;
            }
        
            paper-button.small {
                padding: 3px 3px;
                font-size: 12px;
            }
        
            paper-button.small iron-icon {
                width: 12px;
                height: 12px;
            }

            form .loader.hidden {
                display: none;
            }

            .inline-form {
                display: inline-block;
                vertical-align: middle;
            }

            form .help-block {
                font-size: 11px;
                margin-bottom: 0;
            }

            h2 /*.title*/
            {
                margin-top: 0;
                font-size: 22px;
            }

            .navbar {
                margin-bottom: 10px;
            }

            @media (min-width: 768px ) {

                #form-buttons .btn-block {
                    display: inline;
                    width: auto;
                    margin-top: 0;
                }

                .measurement-filters {
                    overflow-y: auto;
                    overflow-x: hidden;
                }

                .measurement-filters .form-group {
                    margin-bottom: 3px;
                    border-bottom: 1px #dcdcdc dashed;
                    padding-bottom: 3px;
                }

                .measurement-filters .form-group:last-child {
                    margin-bottom: 0px;
                    border-bottom: 0;
                }

                .measurement-filters .form-group label {
                    margin-bottom: 0px;
                    font-size: 11px;
                }

                .measurement-filters .form-group .meas-label {
                    padding-right: 5px;
                    top: 50%;
                    left: 0;
                }

                .measurement-filters .form-group .meas-input {
                    padding-left: 5px;
                    display: inline;
                }
            }

            .form-group .left {
                padding-left: 5px;
                padding-right: 5px;
            }

            .form-group .right {
                padding-left: 5px;
                padding-right: 1px;
            }

            .form-control-static {
                min-height: 0;
            }

            dl {
                margin-bottom: 0;
            }

            table tr td:last-child.text-right {
                white-space: nowrap;
            }

            .measure-exports .list-group {
                max-height: 195px;
                overflow: auto;
            }

            .measure-result-chart .raw-result {
                overflow: auto;
                white-space: nowrap;
                margin-bottom: 0;
            }

            .measure-result-chart .list-group-item a {
                display: block;
                height: 43px;
                position: absolute;
                top: -10px;
                line-height: 43px;
            }

            .measure-result-chart .list-group-item.active a {
                color: #FFF;
            }

            .measure-result-chart .list-group-item.active .well {
                color: #333;
            }

            .measure-result-chart .pagination {
                margin-top: 0;
                margin-bottom: 0;
            }

            .no-padding-hz {
                padding-left: 0;
                padding-right: 0;
            }

            .no-padding-vt {
                padding-top: 0;
                padding-bottom: 0;
            }

            .queue-widget {

            }

            .queue-widget .job-late {
                background: rgba(255, 0, 0, 0.3);
            }

            .queue-widget .status-running {
                display: inline-block;
                width: 10px;
                height: 10px;
                border-radius: 50%;
                background: #5cb85c;
                border: 1px #4cae4c solid;
            }

            .queue-widget .status-pending {
                display: inline-block;
                width: 10px;
                height: 10px;
                border-radius: 50%;
                background: #337ab7;
                border: 1px #2e6da4 solid;
            }

            .toolbar-right-control {
                text-align: right;
                font-size: 10px;
            }

            .horizontal-list {
                float: right;
                font-size: 10px;
            }

            .horizontal-item {
                float: right;
                margin-left: 4px;
                list-style: none;
            }

            #stationControllerStateInidicator {
                display: inline-block;
            }

            #stationControllerStateInidicator.status-running {
                color: green;
                display: inline-block;
            }

            #stationControllerStateInidicator.status-pending {
                display: none;
            }

            #stationControllerStateInidicator.status-error {
                color: red;
                display: inline-block;
            }

            #stationControllerStateInidicatorLabel.status-running {
                padding: 2px;
                background-color: lightgreen;
            }

            #stationControllerStateInidicatorLabel.status-pending {
                padding: 2px;
                background-color: yellow;
            }

            #stationControllerStateInidicatorLabel.status-error {
                padding: 2px;
                background-color: red;
            }

            .index-table {

            }

            .index-table-row {

            }

            .index-table-column {

            }

            .succes-fmeter {
                background-color: lightgreen;
            }

            .table {

                background-color: white;
            }

            .rotate {
                animation: 1.5s linear spin infinite;
            }

            select[readonly] {
                background: #eee;
                cursor: no-drop;
            }

            select[readonly] option {
                display: none;
            }

            .table-striped > tbody > tr:nth-of-type(odd) {
                background-color: #f9f9f9;
            }

            table {
                background-color: transparent;
            }

            caption {
                padding-top: 8px;
                padding-bottom: 8px;
                color: #777777;
                text-align: left;
            }

            .table th {
                text-align: left;
            }

            .table {
                width: 100%;
                max-width: 100%;
                margin-bottom: 20px;
            }

            .table > thead > tr > th,
            .table > tbody > tr > th,
            .table > tfoot > tr > th,
            .table > thead > tr > td,
            .table > tbody > tr > td,
            .table > tfoot > tr > td {
                padding: 8px;
                line-height: 1.42857143;
                vertical-align: top;
                border-top: 1px solid #ddd;
            }

            .table > thead > tr > th {
                vertical-align: bottom;
                border-bottom: 2px solid #ddd;
            }

            .table > caption + thead > tr:first-child > th,
            .table > colgroup + thead > tr:first-child > th,
            .table > thead:first-child > tr:first-child > th,
            .table > caption + thead > tr:first-child > td,
            .table > colgroup + thead > tr:first-child > td,
            .table > thead:first-child > tr:first-child > td {
                border-top: 0;
            }

            .table > tbody + tbody {
                border-top: 2px solid #ddd;
            }

            .table .table {
                background-color: #fff;
            }

            .table-condensed > thead > tr > th,
            .table-condensed > tbody > tr > th,
            .table-condensed > tfoot > tr > th,
            .table-condensed > thead > tr > td,
            .table-condensed > tbody > tr > td,
            .table-condensed > tfoot > tr > td {
                padding: 5px;
            }

            .table-bordered {
                border: 1px solid #ddd;
            }

            .table-bordered > thead > tr > th,
            .table-bordered > tbody > tr > th,
            .table-bordered > tfoot > tr > th,
            .table-bordered > thead > tr > td,
            .table-bordered > tbody > tr > td,
            .table-bordered > tfoot > tr > td {
                border: 1px solid #ddd;
            }

            .table-bordered > thead > tr > th,
            .table-bordered > thead > tr > td {
                border-bottom-width: 2px;
            }

            .table-striped > tbody > tr:nth-of-type(odd) {
                background-color: #f9f9f9;
            }

            .table-hover > tbody > tr:hover {
                background-color: #f5f5f5;
            }

            table col[class*="col-"] {
                position: static;
                float: none;
                display: table-column;
            }

            table td[class*="col-"],
            table th[class*="col-"] {
                position: static;
                float: none;
                display: table-cell;
            }

            .table > thead > tr > td.active,
            .table > tbody > tr > td.active,
            .table > tfoot > tr > td.active,
            .table > thead > tr > th.active,
            .table > tbody > tr > th.active,
            .table > tfoot > tr > th.active,
            .table > thead > tr.active > td,
            .table > tbody > tr.active > td,
            .table > tfoot > tr.active > td,
            .table > thead > tr.active > th,
            .table > tbody > tr.active > th,
            .table > tfoot > tr.active > th {
                background-color: #f5f5f5;
            }

            .table-hover > tbody > tr > td.active:hover,
            .table-hover > tbody > tr > th.active:hover,
            .table-hover > tbody > tr.active:hover > td,
            .table-hover > tbody > tr:hover > .active,
            .table-hover > tbody > tr.active:hover > th {
                background-color: #e8e8e8;
            }

            .table > thead > tr > td.success,
            .table > tbody > tr > td.success,
            .table > tfoot > tr > td.success,
            .table > thead > tr > th.success,
            .table > tbody > tr > th.success,
            .table > tfoot > tr > th.success,
            .table > thead > tr.success > td,
            .table > tbody > tr.success > td,
            .table > tfoot > tr.success > td,
            .table > thead > tr.success > th,
            .table > tbody > tr.success > th,
            .table > tfoot > tr.success > th {
                background-color: #dff0d8;
            }

            .table-hover > tbody > tr > td.success:hover,
            .table-hover > tbody > tr > th.success:hover,
            .table-hover > tbody > tr.success:hover > td,
            .table-hover > tbody > tr:hover > .success,
            .table-hover > tbody > tr.success:hover > th {
                background-color: #d0e9c6;
            }

            .table > thead > tr > td.info,
            .table > tbody > tr > td.info,
            .table > tfoot > tr > td.info,
            .table > thead > tr > th.info,
            .table > tbody > tr > th.info,
            .table > tfoot > tr > th.info,
            .table > thead > tr.info > td,
            .table > tbody > tr.info > td,
            .table > tfoot > tr.info > td,
            .table > thead > tr.info > th,
            .table > tbody > tr.info > th,
            .table > tfoot > tr.info > th {
                background-color: #d9edf7;
            }

            .table-hover > tbody > tr > td.info:hover,
            .table-hover > tbody > tr > th.info:hover,
            .table-hover > tbody > tr.info:hover > td,
            .table-hover > tbody > tr:hover > .info,
            .table-hover > tbody > tr.info:hover > th {
                background-color: #c4e3f3;
            }

            .table > thead > tr > td.warning,
            .table > tbody > tr > td.warning,
            .table > tfoot > tr > td.warning,
            .table > thead > tr > th.warning,
            .table > tbody > tr > th.warning,
            .table > tfoot > tr > th.warning,
            .table > thead > tr.warning > td,
            .table > tbody > tr.warning > td,
            .table > tfoot > tr.warning > td,
            .table > thead > tr.warning > th,
            .table > tbody > tr.warning > th,
            .table > tfoot > tr.warning > th {
                background-color: #fcf8e3;
            }

            .table-hover > tbody > tr > td.warning:hover,
            .table-hover > tbody > tr > th.warning:hover,
            .table-hover > tbody > tr.warning:hover > td,
            .table-hover > tbody > tr:hover > .warning,
            .table-hover > tbody > tr.warning:hover > th {
                background-color: #faf2cc;
            }

            .table > thead > tr > td.danger,
            .table > tbody > tr > td.danger,
            .table > tfoot > tr > td.danger,
            .table > thead > tr > th.danger,
            .table > tbody > tr > th.danger,
            .table > tfoot > tr > th.danger,
            .table > thead > tr.danger > td,
            .table > tbody > tr.danger > td,
            .table > tfoot > tr.danger > td,
            .table > thead > tr.danger > th,
            .table > tbody > tr.danger > th,
            .table > tfoot > tr.danger > th {
                background-color: #f2dede;
            }

            .table-hover > tbody > tr > td.danger:hover,
            .table-hover > tbody > tr > th.danger:hover,
            .table-hover > tbody > tr.danger:hover > td,
            .table-hover > tbody > tr:hover > .danger,
            .table-hover > tbody > tr.danger:hover > th {
                background-color: #ebcccc;
            }

            .btn {
                display: inline-block;
                padding: 6px 12px;
                margin-bottom: 0;
                font-size: 14px;
                font-weight: normal;
                line-height: 1.42857143;
                text-align: center;
                white-space: nowrap;
                vertical-align: middle;
                -ms-touch-action: manipulation;
                touch-action: manipulation;
                cursor: pointer;
                -webkit-user-select: none;
                -moz-user-select: none;
                -ms-user-select: none;
                user-select: none;
                background-image: none;
                border: 1px solid transparent;
                border-radius: 4px;
            }

            .btn:focus,
            .btn:active:focus,
            .btn.active:focus,
            .btn.focus,
            .btn:active.focus,
            .btn.active.focus {
                outline: 5px auto -webkit-focus-ring-color;
                outline-offset: -2px;
            }

            .btn:hover,
            .btn:focus,
            .btn.focus {
                color: #333;
                text-decoration: none;
            }

            .btn:active,
            .btn.active {
                background-image: none;
                outline: 0;
                -webkit-box-shadow: inset 0 3px 5px rgba(0, 0, 0, .125);
                box-shadow: inset 0 3px 5px rgba(0, 0, 0, .125);
            }

            .btn.disabled,
            .btn[disabled],
            fieldset[disabled] .btn {
                cursor: not-allowed;
                filter: alpha(opacity=65);
                -webkit-box-shadow: none;
                box-shadow: none;
                opacity: .65;
            }

            a.btn.disabled,
            fieldset[disabled] a.btn {
                pointer-events: none;
            }

            .btn-default {
                color: #333;
                background-color: #fff;
                border-color: #ccc;
            }

            .btn-default:focus,
            .btn-default.focus {
                color: #333;
                background-color: #e6e6e6;
                border-color: #8c8c8c;
            }

            .btn-default:hover {
                color: #333;
                background-color: #e6e6e6;
                border-color: #adadad;
            }

            .btn-default:active,
            .btn-default.active,
            .open > .dropdown-toggle.btn-default {
                color: #333;
                background-color: #e6e6e6;
                border-color: #adadad;
            }

            .btn-default:active:hover,
            .btn-default.active:hover,
            .open > .dropdown-toggle.btn-default:hover,
            .btn-default:active:focus,
            .btn-default.active:focus,
            .open > .dropdown-toggle.btn-default:focus,
            .btn-default:active.focus,
            .btn-default.active.focus,
            .open > .dropdown-toggle.btn-default.focus {
                color: #333;
                background-color: #d4d4d4;
                border-color: #8c8c8c;
            }

            .btn-default:active,
            .btn-default.active,
            .open > .dropdown-toggle.btn-default {
                background-image: none;
            }

            .btn-default.disabled:hover,
            .btn-default[disabled]:hover,
            fieldset[disabled] .btn-default:hover,
            .btn-default.disabled:focus,
            .btn-default[disabled]:focus,
            fieldset[disabled] .btn-default:focus,
            .btn-default.disabled.focus,
            .btn-default[disabled].focus,
            fieldset[disabled] .btn-default.focus {
                background-color: #fff;
                border-color: #ccc;
            }

            .btn-default .badge {
                color: #fff;
                background-color: #333;
            }

            .btn-primary {
                color: #fff;
                background-color: #337ab7;
                border-color: #2e6da4;
            }

            .btn-primary:focus,
            .btn-primary.focus {
                color: #fff;
                background-color: #286090;
                border-color: #122b40;
            }

            .btn-primary:hover {
                color: #fff;
                background-color: #286090;
                border-color: #204d74;
            }

            .btn-primary:active,
            .btn-primary.active,
            .open > .dropdown-toggle.btn-primary {
                color: #fff;
                background-color: #286090;
                border-color: #204d74;
            }

            .btn-primary:active:hover,
            .btn-primary.active:hover,
            .open > .dropdown-toggle.btn-primary:hover,
            .btn-primary:active:focus,
            .btn-primary.active:focus,
            .open > .dropdown-toggle.btn-primary:focus,
            .btn-primary:active.focus,
            .btn-primary.active.focus,
            .open > .dropdown-toggle.btn-primary.focus {
                color: #fff;
                background-color: #204d74;
                border-color: #122b40;
            }

            .btn-primary:active,
            .btn-primary.active,
            .open > .dropdown-toggle.btn-primary {
                background-image: none;
            }

            .btn-primary.disabled:hover,
            .btn-primary[disabled]:hover,
            fieldset[disabled] .btn-primary:hover,
            .btn-primary.disabled:focus,
            .btn-primary[disabled]:focus,
            fieldset[disabled] .btn-primary:focus,
            .btn-primary.disabled.focus,
            .btn-primary[disabled].focus,
            fieldset[disabled] .btn-primary.focus {
                background-color: #337ab7;
                border-color: #2e6da4;
            }

            .btn-primary .badge {
                color: #337ab7;
                background-color: #fff;
            }

            .btn-success {
                color: #fff;
                background-color: #5cb85c;
                border-color: #4cae4c;
            }

            .btn-success:focus,
            .btn-success.focus {
                color: #fff;
                background-color: #449d44;
                border-color: #255625;
            }

            .btn-success:hover {
                color: #fff;
                background-color: #449d44;
                border-color: #398439;
            }

            .btn-success:active,
            .btn-success.active,
            .open > .dropdown-toggle.btn-success {
                color: #fff;
                background-color: #449d44;
                border-color: #398439;
            }

            .btn-success:active:hover,
            .btn-success.active:hover,
            .open > .dropdown-toggle.btn-success:hover,
            .btn-success:active:focus,
            .btn-success.active:focus,
            .open > .dropdown-toggle.btn-success:focus,
            .btn-success:active.focus,
            .btn-success.active.focus,
            .open > .dropdown-toggle.btn-success.focus {
                color: #fff;
                background-color: #398439;
                border-color: #255625;
            }

            .btn-success:active,
            .btn-success.active,
            .open > .dropdown-toggle.btn-success {
                background-image: none;
            }

            .btn-success.disabled:hover,
            .btn-success[disabled]:hover,
            fieldset[disabled] .btn-success:hover,
            .btn-success.disabled:focus,
            .btn-success[disabled]:focus,
            fieldset[disabled] .btn-success:focus,
            .btn-success.disabled.focus,
            .btn-success[disabled].focus,
            fieldset[disabled] .btn-success.focus {
                background-color: #5cb85c;
                border-color: #4cae4c;
            }

            .btn-success .badge {
                color: #5cb85c;
                background-color: #fff;
            }

            .btn-info {
                color: #fff;
                background-color: #5bc0de;
                border-color: #46b8da;
            }

            .btn-info:focus,
            .btn-info.focus {
                color: #fff;
                background-color: #31b0d5;
                border-color: #1b6d85;
            }

            .btn-info:hover {
                color: #fff;
                background-color: #31b0d5;
                border-color: #269abc;
            }

            .btn-info:active,
            .btn-info.active,
            .open > .dropdown-toggle.btn-info {
                color: #fff;
                background-color: #31b0d5;
                border-color: #269abc;
            }

            .btn-info:active:hover,
            .btn-info.active:hover,
            .open > .dropdown-toggle.btn-info:hover,
            .btn-info:active:focus,
            .btn-info.active:focus,
            .open > .dropdown-toggle.btn-info:focus,
            .btn-info:active.focus,
            .btn-info.active.focus,
            .open > .dropdown-toggle.btn-info.focus {
                color: #fff;
                background-color: #269abc;
                border-color: #1b6d85;
            }

            .btn-info:active,
            .btn-info.active,
            .open > .dropdown-toggle.btn-info {
                background-image: none;
            }

            .btn-info.disabled:hover,
            .btn-info[disabled]:hover,
            fieldset[disabled] .btn-info:hover,
            .btn-info.disabled:focus,
            .btn-info[disabled]:focus,
            fieldset[disabled] .btn-info:focus,
            .btn-info.disabled.focus,
            .btn-info[disabled].focus,
            fieldset[disabled] .btn-info.focus {
                background-color: #5bc0de;
                border-color: #46b8da;
            }

            .btn-info .badge {
                color: #5bc0de;
                background-color: #fff;
            }

            .btn-warning {
                color: #fff;
                background-color: #f0ad4e;
                border-color: #eea236;
            }

            .btn-warning:focus,
            .btn-warning.focus {
                color: #fff;
                background-color: #ec971f;
                border-color: #985f0d;
            }

            .btn-warning:hover {
                color: #fff;
                background-color: #ec971f;
                border-color: #d58512;
            }

            .btn-warning:active,
            .btn-warning.active,
            .open > .dropdown-toggle.btn-warning {
                color: #fff;
                background-color: #ec971f;
                border-color: #d58512;
            }

            .btn-warning:active:hover,
            .btn-warning.active:hover,
            .open > .dropdown-toggle.btn-warning:hover,
            .btn-warning:active:focus,
            .btn-warning.active:focus,
            .open > .dropdown-toggle.btn-warning:focus,
            .btn-warning:active.focus,
            .btn-warning.active.focus,
            .open > .dropdown-toggle.btn-warning.focus {
                color: #fff;
                background-color: #d58512;
                border-color: #985f0d;
            }

            .btn-warning:active,
            .btn-warning.active,
            .open > .dropdown-toggle.btn-warning {
                background-image: none;
            }

            .btn-warning.disabled:hover,
            .btn-warning[disabled]:hover,
            fieldset[disabled] .btn-warning:hover,
            .btn-warning.disabled:focus,
            .btn-warning[disabled]:focus,
            fieldset[disabled] .btn-warning:focus,
            .btn-warning.disabled.focus,
            .btn-warning[disabled].focus,
            fieldset[disabled] .btn-warning.focus {
                background-color: #f0ad4e;
                border-color: #eea236;
            }

            .btn-warning .badge {
                color: #f0ad4e;
                background-color: #fff;
            }

            .btn-danger {
                color: #fff;
                background-color: #d9534f;
                border-color: #d43f3a;
            }

            .btn-danger:focus,
            .btn-danger.focus {
                color: #fff;
                background-color: #c9302c;
                border-color: #761c19;
            }

            .btn-danger:hover {
                color: #fff;
                background-color: #c9302c;
                border-color: #ac2925;
            }

            .btn-danger:active,
            .btn-danger.active,
            .open > .dropdown-toggle.btn-danger {
                color: #fff;
                background-color: #c9302c;
                border-color: #ac2925;
            }

            .btn-danger:active:hover,
            .btn-danger.active:hover,
            .open > .dropdown-toggle.btn-danger:hover,
            .btn-danger:active:focus,
            .btn-danger.active:focus,
            .open > .dropdown-toggle.btn-danger:focus,
            .btn-danger:active.focus,
            .btn-danger.active.focus,
            .open > .dropdown-toggle.btn-danger.focus {
                color: #fff;
                background-color: #ac2925;
                border-color: #761c19;
            }

            .btn-danger:active,
            .btn-danger.active,
            .open > .dropdown-toggle.btn-danger {
                background-image: none;
            }

            .btn-danger.disabled:hover,
            .btn-danger[disabled]:hover,
            fieldset[disabled] .btn-danger:hover,
            .btn-danger.disabled:focus,
            .btn-danger[disabled]:focus,
            fieldset[disabled] .btn-danger:focus,
            .btn-danger.disabled.focus,
            .btn-danger[disabled].focus,
            fieldset[disabled] .btn-danger.focus {
                background-color: #d9534f;
                border-color: #d43f3a;
            }

            .btn-danger .badge {
                color: #d9534f;
                background-color: #fff;
            }

            .btn-link {
                font-weight: normal;
                color: #337ab7;
                border-radius: 0;
            }

            .btn-link,
            .btn-link:active,
            .btn-link.active,
            .btn-link[disabled],
            fieldset[disabled] .btn-link {
                background-color: transparent;
                -webkit-box-shadow: none;
                box-shadow: none;
            }

            .btn-link,
            .btn-link:hover,
            .btn-link:focus,
            .btn-link:active {
                border-color: transparent;
            }

            .btn-link:hover,
            .btn-link:focus {
                color: #23527c;
                text-decoration: underline;
                background-color: transparent;
            }

            .btn-link[disabled]:hover,
            fieldset[disabled] .btn-link:hover,
            .btn-link[disabled]:focus,
            fieldset[disabled] .btn-link:focus {
                color: #777;
                text-decoration: none;
            }

            .btn-lg,
            .btn-group-lg > .btn {
                padding: 10px 16px;
                font-size: 18px;
                line-height: 1.3333333;
                border-radius: 6px;
            }

            .btn-sm,
            .btn-group-sm > .btn {
                padding: 5px 10px;
                font-size: 12px;
                line-height: 1.5;
                border-radius: 3px;
            }

            .btn-xs,
            .btn-group-xs > .btn {
                padding: 1px 5px;
                font-size: 12px;
                line-height: 1.5;
                border-radius: 3px;
            }

            .btn-block {
                display: block;
                width: 100%;
            }

            .btn-block + .btn-block {
                margin-top: 5px;
            }
           
             
            .table {
                table-layout: fixed;
            }   

            .badge {
                display: inline-block;
                min-width: 10px;
                font-size: 12px;
                font-weight: bold;
                line-height: 1;
                color: rgb(255, 255, 255);
                text-align: center;
                white-space: nowrap;
                vertical-align: middle;
                background-color: rgb(119, 119, 119);
                padding: 3px 7px;
                border-radius: 10px;
            }

            .card {
                border: 1px solid #e3e3e3;
                margin: 10px;
                padding: 16px;
                color: #757575;
                border-radius: 3px;
                background-color: #fff;
                box-shadow: 0 2px 2px 0 rgba(0, 0, 0, 0.14), 0 1px 5px 0 rgba(0, 0, 0, 0.12), 0 3px 1px -2px rgba(0, 0, 0, 0.2);
            }

            .card-rounded {
                border: 1px solid #e3e3e3;
                margin: 10px;
                padding: 16px;
                color: #757575;
                border-radius: 9px;
                background-color: #fff;
                box-shadow: 0 2px 2px 0 rgba(0, 0, 0, 0.14), 0 1px 5px 0 rgba(0, 0, 0, 0.12), 0 3px 1px -2px rgba(0, 0, 0, 0.2);
            }

            .card-header {
                font-size: 14px;
                text-transform: uppercase;
                padding: 5px;
                margin: 3px;
                color: #050457;
                border-bottom: 1px solid #050457;
            }

            .slim-card {
                border: 1px solid #e3e3e3;
                margin: 5px;
                color: #000000;
                border-radius: 9px;
                overflow: hidden;
                background-color: #fff;
                box-shadow: 0 2px 2px 0 rgba(0, 0, 0, 0.14), 0 1px 5px 0 rgba(0, 0, 0, 0.12), 0 3px 1px -2px rgba(0, 0, 0, 0.2);
            }

            paper-tabs {
                /* color: blue; */
                --paper-tabs-selection-bar-color: #050457;
            }

            
            a paper-icon-button,
            a:active paper-icon-button,
            a:visited paper-icon-button {
              color: #050457;
            }

            paper-icon-button.hoverable {
              color: #050457;
            }

            paper-icon-button.hoverable:hover {
              color: #337ab7;
            }

            .pd-5 {
                padding: 5px;
            }

            .pd-10 {
                padding: 10px;
            }

            .bg-gray {
                background-color: #f5f5f5;
            }

            .bg-green {
                background-color: #449d44;
            }

            .bg-red {
                background-color: #761c19;
            }

            .red-color {
                color: #761c19;
            }

            .sgx-bg {
                background-color: #050457;
            }

            .sgx-color {
                color: #050505;
            }

            .scrollbox {
                overflow-y: auto;
            }

            .sgx-scrollbar::-webkit-scrollbar {
                width: 9px;
                background-color: transparent;
            }

            /* Sagax Blue Scrollbar */
            .sgx-scrollbar::-webkit-scrollbar-track {
              border-radius: 10px;
            }
            
            .sgx-scrollbar::-webkit-scrollbar-thumb {
              border-radius: 10px;
              background: #050457;
              border: 1px solid #050457;
            }

            .sgx-scrollbar::-webkit-scrollbar-thumb:hover {
                background-color: #337ab7;
                border: 1px solid #337ab7;
            }

            .sgx-select {
                border: 1px solid #ccc;
                border-radius: 3px;
                overflow: hidden;
            }
            
            .sgx-select select {
                padding: 5px 8px;
                width: 130%;
                border: none;
                box-shadow: none;
                background: transparent;
                background-image: none;
                -webkit-appearance: none;
            }
            
            .sgx-select select:focus {
                outline: none;
            }

            paper-dialog {
                border-radius: 9px;
                padding: 9px;
            }
            
            .flex-grow-5 {
                flex-grow: 5
            }
            
            .flex-grow-6 {
                flex-grow: 6
            }
            
            .flex-grow-7 {
                flex-grow: 5
            }
    </style>
`;

export const tableStyles = html`
            .sgx-table {
                border: 0;
                border-collapse: collapse;
            }

            .sgx-table > thead > tr > th,
            .sgx-table > tbody > tr > th,
            .sgx-table > tfoot > tr > th,
            .sgx-table > thead > tr > td,
            .sgx-table > tbody > tr > td,
            .sgx-table > tfoot > tr > td {
                border: 1px solid #ddd;
            }

            .sgx-table > thead > tr > th,
            .sgx-table > thead > tr > td {
                color: #050457;
                /* border-bottom: 1px solid #050457; */
            }
            
            .sgx-table tr:first-child th {
                border-top: 0;
            }
            
            .sgx-table tr:last-child td {
                border-bottom: 0;
            }
            
            .sgx-table tr td:first-child,
            .sgx-table tr th:first-child {
                border-left: 0;
            }
            
            .sgx-table tr td:last-child,
            .sgx-table tr th:last-child {
                border-right: 0;
            }

            .center-in-cell {
                text-align: center;
                vertical-align: middle;
            }
`;

export const tableStylesCss = css`
     .sgx-table {
        border: 0;
        border-collapse: collapse;
    }

    .sgx-table > thead > tr > th,
    .sgx-table > tbody > tr > th,
    .sgx-table > tfoot > tr > th,
    .sgx-table > thead > tr > td,
    .sgx-table > tbody > tr > td,
    .sgx-table > tfoot > tr > td {
        border: 1px solid #ddd;
    }

    .sgx-table > thead > tr > th,
    .sgx-table > thead > tr > td {
        color: #050457;
        /* border-bottom: 1px solid #050457; */
    }
    
    .sgx-table tr:first-child th {
        border-top: 0;
    }
    
    .sgx-table tr:last-child td {
        border-bottom: 0;
    }
    
    .sgx-table tr td:first-child,
    .sgx-table tr th:first-child {
        border-left: 0;
    }
    
    .sgx-table tr td:last-child,
    .sgx-table tr th:last-child {
        border-right: 0;
    }

    .center-in-cell {
        text-align: center;
        vertical-align: middle;
    }
`;

export const spinnerStyle = css`
    
        @-moz-keyframes spin {
            from {
                -moz-transform: rotate(0deg);
            }
            to {
                -moz-transform: rotate(360deg);
            }
        }

        @-webkit-keyframes spin {
            from {
                -webkit-transform: rotate(0deg);
            }
            to {
                -webkit-transform: rotate(360deg);
            }
        }

        @keyframes spin {
            from {
                transform: rotate(0deg);
            }
            to {
                transform: rotate(360deg);
            }
        }

    .spinner {
        -webkit-animation-name: spin;
        -webkit-animation-duration: 4000ms;
        -webkit-animation-iteration-count: infinite;
        -webkit-animation-timing-function: linear;
        -moz-animation-name: spin;
        -moz-animation-duration: 4000ms;
        -moz-animation-iteration-count: infinite;
        -moz-animation-timing-function: linear;
        -ms-animation-name: spin;
        -ms-animation-duration: 4000ms;
        -ms-animation-iteration-count: infinite;
        -ms-animation-timing-function: linear;
        animation-name: spin;
        animation-duration: 4000ms;
        animation-iteration-count: infinite;
        animation-timing-function: linear;
    }
`;



export const cardStyles = css`
            .card {
                border: 1px solid #e3e3e3;
                margin: 10px;
                padding: 16px;
                color: #757575;
                border-radius: 9px;
                background-color: #fff;
                box-shadow: 0 2px 2px 0 rgba(0, 0, 0, 0.14), 0 1px 5px 0 rgba(0, 0, 0, 0.12), 0 3px 1px -2px rgba(0, 0, 0, 0.2);
            }

            .card-rounded {
                border: 1px solid #e3e3e3;
                margin: 10px;
                padding: 16px;
                color: #757575;
                border-radius: 9px;
                background-color: #fff;
                box-shadow: 0 2px 2px 0 rgba(0, 0, 0, 0.14), 0 1px 5px 0 rgba(0, 0, 0, 0.12), 0 3px 1px -2px rgba(0, 0, 0, 0.2);
            }

            .card-header {
                font-size: 14px;
                text-transform: uppercase;
                padding: 5px;
                margin: 3px;
                color: #050457;
                border-bottom: 1px solid #050457;
            }

            .slim-card {
                border: 1px solid #e3e3e3;
                margin: 5px;
                color: #000000;
                border-radius: 9px;
                overflow: hidden;
                background-color: #fff;
                box-shadow: 0 2px 2px 0 rgba(0, 0, 0, 0.14), 0 1px 5px 0 rgba(0, 0, 0, 0.12), 0 3px 1px -2px rgba(0, 0, 0, 0.2);
            }`;
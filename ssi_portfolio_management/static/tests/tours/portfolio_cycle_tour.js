// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_portfolio_management.portfolio_cycle_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // Shared navigation block -- corresponds to Flow 1 of every
    // portfolio_cycle work instruction: "Open the Portfolio Management >
    // Portfolio > Decision Cycles menu."
    function openCycleList() {
        return [
            tour.stepUtils.showAppsMenuItem(),
            {
                content: "Open the Portfolio Management app",
                trigger:
                    '.o_app[data-menu-xmlid="ssi_portfolio_management.menu_portfolio_management_root"]',
            },
            {
                content: "Open the Portfolio menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_portfolio_management.menu_portfolio_management_portfolio"]',
            },
            {
                content: "Open the Decision Cycles menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_portfolio_management.portfolio_cycle_menu"]',
            },
            {
                // Gate: wait until the TARGET action is mounted, not just
                // "a list is on screen".
                content: "Decision Cycles list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Decision Cycles)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ];
    }

    // Opens the row identified by its Title. A cycle that is not
    // completed has no number, so setUpClass gives every fixture a unique
    // title and that title is the only stable row key.
    function openRowByTitle(title) {
        return [
            {
                content: "Open the cycle",
                trigger: ".o_data_row:contains(" + title + ") .o_data_cell:first",
                extra_trigger: ".o_list_view",
            },
            {
                content: "Form is open",
                trigger: ".o_form_view",
                run: function () {
                    // Assertion only.
                },
            },
        ];
    }

    // Clicks a statusbar button and accepts the confirmation dialog, then
    // asserts the statusbar highlights the expected state.
    function pressAndConfirm(buttonName, buttonLabel, expectedState, stateLabel) {
        return [
            {
                content: "Click the " + buttonLabel + " button",
                trigger: ".o_statusbar_buttons button[name='" + buttonName + "']",
                extra_trigger: ".o_form_view",
            },
            {
                content: "Confirm the dialog",
                trigger: ".modal-footer button.btn-primary",
                in_modal: true,
            },
            {
                content: "Status is " + stateLabel,
                trigger:
                    ".o_statusbar_status .o_arrow_button[data-value='" +
                    expectedState +
                    "'].btn-primary",
                extra_trigger: "body:not(:has(.modal))",
                run: function () {
                    // Assertion only.
                },
            },
        ];
    }

    // IK: docs/portfolio_cycle/01-create.md
    tour.register(
        "ssi_portfolio_management_portfolio_cycle_create",
        {
            test: true,
            url: "/web",
        },
        [].concat(openCycleList(), [
            // Flow 2 -- Click the New button. (14.0: "Create")
            {
                content: "Click New",
                trigger: ".o_list_button_add",
                extra_trigger: ".o_list_view",
            },
            {
                content: "Form is open in edit mode",
                trigger: ".o_form_view.o_form_editable",
                run: function () {
                    // Assertion only.
                },
            },

            // Flow 3 -- Fill in the required fields: Portfolio and
            // Decision Date.
            {
                content: "Type the Portfolio",
                trigger: ".o_field_many2one[name='portfolio_id'] input",
                extra_trigger: ".o_form_view.o_form_editable",
                run: "text Tour Cycle Portfolio",
            },
            {
                content: "Pick the Portfolio from the dropdown",
                trigger:
                    ".ui-autocomplete .ui-menu-item a:contains(Tour Cycle Portfolio)",
                in_modal: false,
            },
            {
                content: "Fill in the Decision Date",
                trigger: ".o_field_widget[name='date_decision'] input",
                extra_trigger: ".o_form_view.o_form_editable",
                run: "text 03/01/2026",
            },

            // Flow 4 -- Fill in the optional Title.
            {
                content: "Fill in the Title",
                trigger: ".o_field_widget[name='title']",
                extra_trigger: ".o_form_view.o_form_editable",
                run: "text Tour Cycle Created",
            },

            // Flow 5 -- Add a line on the Decisions tab.
            {
                content: "Open the Decisions tab",
                trigger: ".o_notebook .nav-link:contains(Decisions)",
                extra_trigger: ".o_form_view.o_form_editable",
            },
            {
                content: "Click Add a line",
                trigger: ".tab-pane.active .o_field_x2many_list_row_add a",
                extra_trigger: ".o_notebook .nav-link.active:contains(Decisions)",
            },
            {
                content: "Type the Component",
                trigger:
                    ".tab-pane.active .o_selected_row .o_field_many2one[name='component_id'] input",
                run: "text Tour Cycle Create Component",
            },
            {
                content: "Pick the Component from the dropdown",
                trigger:
                    ".ui-autocomplete .ui-menu-item a:contains(Tour Cycle Create Component)",
                in_modal: false,
            },

            // Flow 6 -- Click Save.
            {
                content: "Save the record",
                trigger: ".o_form_button_save",
                extra_trigger: ".o_form_view.o_form_editable",
            },
            {
                content: "Record is saved",
                trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only.
                },
            },

            // Post-Condition -- a new record is created in Draft status.
            {
                content: "Status is Draft",
                trigger:
                    ".o_statusbar_status .o_arrow_button[data-value='draft'].btn-primary",
                run: function () {
                    // Assertion only.
                },
            },
        ])
    );

    // IK: docs/portfolio_cycle/03-load-candidates.md
    tour.register(
        "ssi_portfolio_management_portfolio_cycle_load_candidates",
        {
            test: true,
            url: "/web",
        },
        [].concat(openCycleList(), openRowByTitle("Tour Cycle Load"), [
            // Flow 3 -- On the Decisions tab, click Load Candidates.
            {
                content: "Open the Decisions tab",
                trigger: ".o_notebook .nav-link:contains(Decisions)",
                extra_trigger: ".o_form_view",
            },
            {
                content: "Click the Load Candidates button",
                trigger: "button[name='action_load_candidates']",
                extra_trigger: ".o_notebook .nav-link.active:contains(Decisions)",
            },
            // Post-Condition -- the button is a type="object" call inside
            // the sheet, so it is never disabled; the gate is the data
            // delta instead: the component title is never on this form
            // before the button is clicked.
            {
                content: "The component is loaded as a line",
                trigger:
                    ".tab-pane.active .o_data_row:contains(Tour Cycle Load Component)",
                run: function () {
                    // Assertion only.
                },
            },
        ])
    );

    // IK: docs/portfolio_cycle/17-load-previous-decisions.md
    tour.register(
        "ssi_portfolio_management_portfolio_cycle_load_previous_decisions",
        {
            test: true,
            url: "/web",
        },
        [].concat(openCycleList(), openRowByTitle("Tour Cycle Rebalance"), [
            // Flow 3 -- On the Decisions tab, click Load Previous Decisions.
            {
                content: "Open the Decisions tab",
                trigger: ".o_notebook .nav-link:contains(Decisions)",
                extra_trigger: ".o_form_view",
            },
            {
                content: "Click the Load Previous Decisions button",
                trigger: "button[name='action_load_previous_decisions']",
                extra_trigger: ".o_notebook .nav-link.active:contains(Decisions)",
            },
            // Post-Condition -- the button is a type="object" call inside
            // the sheet, so it is never disabled; the gate is the data
            // delta instead: the component title is never on this form
            // before the button is clicked.
            {
                content: "The decision of the earlier cycle is loaded as a line",
                trigger:
                    ".tab-pane.active .o_data_row:contains(Tour Cycle Previous Component)",
                run: function () {
                    // Assertion only.
                },
            },
            {
                content: "Status is still Draft",
                trigger:
                    ".o_statusbar_status .o_arrow_button[data-value='draft'].btn-primary",
                run: function () {
                    // Assertion only.
                },
            },
        ])
    );

    // IK: docs/portfolio_cycle/16-score-components.md
    tour.register(
        "ssi_portfolio_management_portfolio_cycle_score_components",
        {
            test: true,
            url: "/web",
        },
        [].concat(openCycleList(), openRowByTitle("Tour Cycle Scoring"), [
            // Flow 3 -- Click the Edit button.
            {
                content: "Click Edit",
                trigger: ".o_form_button_edit",
                extra_trigger: ".o_form_view.o_form_readonly",
            },
            // Flow 4 -- Open the Scoring tab.
            {
                content: "Open the Scoring tab",
                trigger: ".o_notebook .nav-link:contains(Scoring)",
                extra_trigger: ".o_form_view.o_form_editable",
            },
            // Flow 5 -- Load Scores is only needed for a line that was added
            // by hand. The fixture lines come from the same shape as Load
            // Candidates and already carry their scores, so the step is
            // skipped here; the button itself is covered by the unit tests.
            // Flow 6 -- Click the line of the component to score.
            {
                content: "Open the line of the component",
                trigger:
                    ".tab-pane.active .o_data_row:contains(Tour Cycle Score Alpha)",
                extra_trigger: ".o_notebook .nav-link.active:contains(Scoring)",
            },
            // Flow 7 -- Click the Score of the criterion and enter it. The
            // dialog lists the criteria of the portfolio.
            {
                // The score is the third column of the dialog list
                // (Criterion, Weight, Score), counted from 0.
                content: "Click the Score of the criterion",
                trigger:
                    ".o_data_row:contains(Tour Score Criterion) .o_data_cell:eq(2)",
            },
            {
                content: "Type the score",
                trigger: ".o_selected_row .o_field_widget[name='score']",
                run: "text 90",
            },
            // Flow 8 -- Click Save on the dialog.
            {
                content: "Save the dialog",
                trigger: ".modal-footer .btn-primary",
                in_modal: true,
            },
            // Flow 10 -- Click Save.
            {
                content: "Save the record",
                trigger: ".o_form_button_save",
                extra_trigger: "body:not(:has(.modal))",
            },
            {
                content: "Record is saved",
                trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only.
                },
            },
            // Post-Condition -- the component that scored 90 now ranks first
            // and fits in the envelope. Before the score it was Below the
            // envelope line, so this row text is only reachable afterwards.
            {
                content: "The component is Above the envelope line",
                trigger:
                    ".tab-pane.active .o_data_row:contains(Tour Cycle Score Alpha):contains(Above Envelope Line)",
                run: function () {
                    // Assertion only.
                },
            },
            {
                content: "Status is still Draft",
                trigger:
                    ".o_statusbar_status .o_arrow_button[data-value='draft'].btn-primary",
                run: function () {
                    // Assertion only.
                },
            },
        ])
    );

    // IK: docs/portfolio_cycle/04-confirm.md
    tour.register(
        "ssi_portfolio_management_portfolio_cycle_confirm",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openCycleList(),
            openRowByTitle("Tour Cycle Confirm"),
            pressAndConfirm(
                "action_confirm",
                "Confirm",
                "confirm",
                "Waiting for Approval"
            )
        )
    );

    // IK: docs/portfolio_cycle/05-approve.md
    tour.register(
        "ssi_portfolio_management_portfolio_cycle_approve",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openCycleList(),
            openRowByTitle("Tour Cycle Approve"),
            // Flow 3-4 -- Click Approve, then OK on the dialog.
            // Post-Condition -- the cycle is completed directly.
            pressAndConfirm("action_approve_approval", "Approve", "done", "Done")
        )
    );

    // IK: docs/portfolio_cycle/06-reject.md
    tour.register(
        "ssi_portfolio_management_portfolio_cycle_reject",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openCycleList(),
            openRowByTitle("Tour Cycle Reject"),
            pressAndConfirm("action_reject_approval", "Reject", "reject", "Rejected")
        )
    );

    // IK: docs/portfolio_cycle/10-cancel.md
    tour.register(
        "ssi_portfolio_management_portfolio_cycle_cancel",
        {
            test: true,
            url: "/web",
        },
        [].concat(openCycleList(), openRowByTitle("Tour Cycle Cancel"), [
            {
                content: "Click the Cancel button",
                trigger: ".o_statusbar_buttons button:contains(Cancel)",
                extra_trigger: ".o_form_view",
            },
            {
                // Wizard gate. In 14.0 an in-modal trigger must NOT be
                // prefixed with ".modal".
                content: "Wizard is open",
                trigger: ".o_field_widget[name='cancel_reason_id']",
                run: function () {
                    // Assertion only.
                },
            },
            {
                content: "Select the reason",
                trigger:
                    ".o_field_widget[name='cancel_reason_id'] label:contains(Tour Cycle Cancel Reason)",
            },
            {
                content: "Confirm the wizard",
                trigger: ".modal-footer button[name='action_confirm']",
            },
            {
                content: "Confirm the stacked dialog",
                trigger: ".modal-footer button.btn-primary",
                in_modal: true,
            },
            {
                content: "Status is Cancelled",
                trigger:
                    ".o_statusbar_status .o_arrow_button[data-value='cancel'].btn-primary",
                extra_trigger: "body:not(:has(.modal))",
                run: function () {
                    // Assertion only.
                },
            },
        ])
    );

    // IK: docs/portfolio_cycle/12-restart.md
    tour.register(
        "ssi_portfolio_management_portfolio_cycle_restart",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openCycleList(),
            openRowByTitle("Tour Cycle Reopen"),
            pressAndConfirm("action_restart", "Restart", "draft", "Draft")
        )
    );

    // IK: docs/portfolio_cycle/14-restart-approval.md
    tour.register(
        "ssi_portfolio_management_portfolio_cycle_restart_approval",
        {
            test: true,
            url: "/web",
        },
        [].concat(openCycleList(), openRowByTitle("Tour Cycle StuckApproval"), [
            // Flow 3 -- Click the Restart Approval Process button.
            {
                content: "Click the Restart Approval Process button",
                trigger:
                    ".o_statusbar_buttons button[name='action_reload_approval_template']",
                extra_trigger: ".o_form_view",
            },
            // Flow 4 -- Click OK on the confirmation dialog.
            {
                content: "Confirm the dialog",
                trigger: ".modal-footer button.btn-primary",
                in_modal: true,
            },
            // Post-Condition -- the approval records are rebuilt without
            // changing the status: the Approve button shows up for the
            // active approver.
            {
                content: "Approve button is available",
                trigger: ".o_statusbar_buttons button[name='action_approve_approval']",
                extra_trigger: "body:not(:has(.modal))",
                run: function () {
                    // Assertion only.
                },
            },
            {
                content: "Status is still Waiting for Approval",
                trigger:
                    ".o_statusbar_status .o_arrow_button[data-value='confirm'].btn-primary",
                run: function () {
                    // Assertion only.
                },
            },
        ])
    );

    // IK: docs/portfolio_cycle/15-reload-policy-template.md
    tour.register(
        "ssi_portfolio_management_portfolio_cycle_reload_policy_template",
        {
            test: true,
            url: "/web",
        },
        [].concat(openCycleList(), openRowByTitle("Tour Cycle PolicyReload"), [
            // Flow 3 -- On the Policies tab, click Reload Template Policy.
            {
                content: "Open the Policies tab",
                trigger: ".o_notebook .nav-link:contains(Policies)",
                extra_trigger: ".o_form_view",
            },
            {
                content: "Click the Reload Template Policy button",
                trigger: "button[name='action_reload_policy_template']",
                extra_trigger: ".o_notebook .nav-link.active:contains(Policies)",
            },
            // Post-Condition -- the button lives inside the sheet, so it
            // is never disabled; the gate is the data delta instead: the
            // fixture starts on the Standard template and only the reload
            // can bring in the template named below.
            {
                content: "Policy Template is re-assigned",
                trigger:
                    ".o_field_widget[name='policy_template_id']:contains(Tour Cycle Policy Reloaded)",
                run: function () {
                    // Assertion only.
                },
            },
        ])
    );
});

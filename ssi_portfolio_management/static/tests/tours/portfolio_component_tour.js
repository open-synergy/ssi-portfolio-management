// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_portfolio_management.portfolio_component_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // Shared navigation block -- corresponds to Flow 1 of every
    // portfolio_component work instruction: "Open the Portfolio
    // Management > Portfolio > Components menu."
    //
    // The "Portfolio" section sits at level 2 of the menu tree, so it is
    // rendered as a clickable section toggle; "Components" is the leaf
    // under it.
    function openComponentList() {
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
                content: "Open the Components menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_portfolio_management.portfolio_component_menu"]',
            },
            {
                // Gate: wait until the TARGET action is mounted, not just
                // "a list is on screen".
                content: "Components list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Components)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ];
    }

    // Same navigation for the Portfolios list (IK 16 lives on the
    // portfolio).
    function openPortfolioList() {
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
                content: "Open the Portfolios menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_portfolio_management.portfolio_menu"]',
            },
            {
                content: "Portfolios list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Portfolios)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only.
                },
            },
        ];
    }

    // Opens the row identified by its Title. Components that are not
    // started yet have no number, so setUpClass gives every fixture a
    // unique title and that title is the only stable row key.
    function openRowByTitle(title, what) {
        return [
            {
                content: "Open the " + what,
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

    // Opens the wizard of a reason button (type="action": the label is the
    // only stable handle), selects the reason, confirms the wizard and
    // the stacked dialog.
    function pressWithReason(buttonLabel, field, reason, expectedState, stateLabel) {
        return [
            {
                content: "Click the " + buttonLabel + " button",
                trigger: ".o_statusbar_buttons button:contains(" + buttonLabel + ")",
                extra_trigger: ".o_form_view",
            },
            {
                // Wizard gate. In 14.0 an in-modal trigger must NOT be
                // prefixed with ".modal".
                content: "Wizard is open",
                trigger: ".o_field_widget[name='" + field + "']",
                run: function () {
                    // Assertion only.
                },
            },
            {
                content: "Select the reason",
                trigger:
                    ".o_field_widget[name='" +
                    field +
                    "'] label:contains(" +
                    reason +
                    ")",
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

    // IK: docs/portfolio_component/01-create.md
    tour.register(
        "ssi_portfolio_management_portfolio_component_create",
        {
            test: true,
            url: "/web",
        },
        [].concat(openComponentList(), [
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

            // Flow 3 -- Fill in the required fields: Title, Portfolio,
            // Date Start, Date End. Responsible, Progress Method and Work
            // Type keep their default values.
            {
                content: "Fill in the Title",
                trigger: ".o_field_widget[name='title']",
                extra_trigger: ".o_form_view.o_form_editable",
                run: "text Tour Component Created",
            },
            {
                content: "Type the Portfolio",
                trigger: ".o_field_many2one[name='portfolio_id'] input",
                extra_trigger: ".o_form_view.o_form_editable",
                run: "text Tour Component Portfolio",
            },
            {
                content: "Pick the Portfolio from the dropdown",
                trigger:
                    ".ui-autocomplete .ui-menu-item a:contains(Tour Component Portfolio)",
                in_modal: false,
            },
            {
                content: "Fill in Date Start",
                trigger: ".o_field_widget[name='date_start'] input",
                extra_trigger: ".o_form_view.o_form_editable",
                run: "text 01/01/2026",
            },
            {
                content: "Fill in Date End",
                trigger: ".o_field_widget[name='date_end'] input",
                extra_trigger: ".o_form_view.o_form_editable",
                run: "text 12/31/2026",
            },

            // Flow 4 (Owner, Department, Classification, Logic Model) and
            // Flow 5 (milestones, manual figure, progress code) are
            // explicitly optional and are skipped.

            // Flow 6 -- Click Save.
            {
                content: "Save the record",
                trigger: ".o_form_button_save",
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

    // IK: docs/portfolio_component/02-edit.md
    tour.register(
        "ssi_portfolio_management_portfolio_component_edit",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openComponentList(),
            openRowByTitle("Tour Component Edit", "component"),
            [
                // Flow 3 -- Click the Edit button.
                {
                    content: "Click Edit",
                    trigger: ".o_form_button_edit",
                    extra_trigger: ".o_form_view.o_form_readonly",
                },
                // Flow 4 -- Open the Progress tab and report the manual figure.
                {
                    content: "Open the Progress tab",
                    trigger: ".o_notebook .nav-link:contains(Progress)",
                    extra_trigger: ".o_form_view.o_form_editable",
                },
                {
                    content: "Type the new Manual Progress",
                    trigger: ".o_field_widget[name='manual_progress']",
                    extra_trigger: ".o_notebook .nav-link.active:contains(Progress)",
                    run: "text 30",
                },
                // Flow 5 -- Click Save.
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },
                {
                    content: "Record is saved",
                    trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only. The progress figure is a field
                        // value and belongs to the unit test.
                    },
                },
            ]
        )
    );

    // IK: docs/portfolio_component/04-confirm.md
    tour.register(
        "ssi_portfolio_management_portfolio_component_confirm",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openComponentList(),
            openRowByTitle("Tour Component Confirm", "component"),
            pressAndConfirm(
                "action_confirm",
                "Confirm",
                "confirm",
                "Waiting for Approval"
            )
        )
    );

    // IK: docs/portfolio_component/05-approve.md
    tour.register(
        "ssi_portfolio_management_portfolio_component_approve",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openComponentList(),
            openRowByTitle("Tour Component Approve", "component"),
            [
                // Flow 3-4 -- Click Approve, then OK on the dialog.
                {
                    content: "Click the Approve button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_approve_approval']",
                    extra_trigger: ".o_form_view",
                },
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                // Post-Condition -- the status still shows Waiting for
                // Approval, so the statusbar cannot prove the approval.
                // What changes is the Start button: it only becomes
                // available once every approval level is approved.
                {
                    content: "Start button is available",
                    trigger: ".o_statusbar_buttons button[name='action_open']",
                    extra_trigger: "body:not(:has(.modal))",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/portfolio_component/06-reject.md
    tour.register(
        "ssi_portfolio_management_portfolio_component_reject",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openComponentList(),
            openRowByTitle("Tour Component Reject", "component"),
            pressAndConfirm("action_reject_approval", "Reject", "reject", "Rejected")
        )
    );

    // IK: docs/portfolio_component/07-start.md
    // Pre-Condition -- the fixture is decided Keep by a completed
    // decision cycle of its portfolio (see setUpClass), which is what
    // makes the Start button succeed.
    tour.register(
        "ssi_portfolio_management_portfolio_component_start",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openComponentList(),
            openRowByTitle("Tour Component Start", "component"),
            // Flow 3-4 -- Click Start, then OK on the dialog.
            // Post-Condition -- status changes to On Progress.
            pressAndConfirm("action_open", "Start", "open", "On Progress")
        )
    );

    // IK: docs/portfolio_component/09-finish.md
    tour.register(
        "ssi_portfolio_management_portfolio_component_finish",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openComponentList(),
            openRowByTitle("Tour Component Finish", "component"),
            pressAndConfirm("action_done", "Done", "done", "Done")
        )
    );

    // IK: docs/portfolio_component/10-cancel.md
    tour.register(
        "ssi_portfolio_management_portfolio_component_cancel",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openComponentList(),
            openRowByTitle("Tour Component Cancel", "component"),
            pressWithReason(
                "Cancel",
                "cancel_reason_id",
                "Tour Component Cancel Reason",
                "cancel",
                "Cancelled"
            )
        )
    );

    // IK: docs/portfolio_component/11-terminate.md
    tour.register(
        "ssi_portfolio_management_portfolio_component_terminate",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openComponentList(),
            openRowByTitle("Tour Component Terminate", "component"),
            pressWithReason(
                "Terminate",
                "terminate_reason_id",
                "Tour Component Terminate Reason",
                "terminate",
                "Terminated"
            )
        )
    );

    // IK: docs/portfolio_component/12-restart.md
    tour.register(
        "ssi_portfolio_management_portfolio_component_restart",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openComponentList(),
            openRowByTitle("Tour Component Reopen", "component"),
            pressAndConfirm("action_restart", "Restart", "draft", "Draft")
        )
    );

    // IK: docs/portfolio_component/14-restart-approval.md
    tour.register(
        "ssi_portfolio_management_portfolio_component_restart_approval",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openComponentList(),
            openRowByTitle("Tour Component StuckApproval", "component"),
            [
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
                // Post-Condition -- the approval records are rebuilt
                // without changing the status: the Approve button shows
                // up for the active approver.
                {
                    content: "Approve button is available",
                    trigger:
                        ".o_statusbar_buttons button[name='action_approve_approval']",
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
            ]
        )
    );

    // IK: docs/portfolio_component/15-reload-policy-template.md
    tour.register(
        "ssi_portfolio_management_portfolio_component_reload_policy_template",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openComponentList(),
            openRowByTitle("Tour Component PolicyReload", "component"),
            [
                // Flow 3 -- On the Policies tab, click Reload Template
                // Policy.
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
                // Post-Condition -- the button lives inside the sheet, so
                // it is never disabled and a ":enabled" gate would match
                // at once; the gate is the data delta instead: the
                // fixture starts on the Standard template and only the
                // reload can bring in the template named below.
                {
                    content: "Policy Template is re-assigned",
                    trigger:
                        ".o_field_widget[name='policy_template_id']:contains(Tour Component Policy Reloaded)",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/portfolio/16-copy-run-component.md
    tour.register(
        "ssi_portfolio_management_portfolio_copy_run_component",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1-2 -- Open the menu, then open the portfolio.
            openPortfolioList(),
            openRowByTitle("Tour Copy Next Portfolio", "portfolio"),
            [
                // Flow 3 -- Open the Components tab.
                {
                    content: "Open the Components tab",
                    trigger: ".o_notebook .nav-link:contains(Components)",
                    extra_trigger: ".o_form_view",
                },
                // Flow 4 -- Click Copy Run Components. The button is a
                // type="object" call inside the sheet, so it is never
                // disabled; the gate is the data delta instead.
                {
                    content: "Click the Copy Run Components button",
                    trigger: "button[name='action_copy_run_component']",
                    extra_trigger: ".o_notebook .nav-link.active:contains(Components)",
                },
                // Post-Condition -- the Run component of the previous
                // portfolio is listed as a new component. Its title is
                // never on this form before the button is clicked.
                {
                    content: "The Run component is copied",
                    trigger:
                        ".o_field_widget[name='component_ids'] .o_data_row:contains(Tour Copy Run Service)",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );
});

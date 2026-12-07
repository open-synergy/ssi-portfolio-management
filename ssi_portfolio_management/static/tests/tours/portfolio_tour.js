// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_portfolio_management.portfolio_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // Shared navigation block -- corresponds to Flow 1 of every
    // portfolio work instruction: "Open the Portfolio Management >
    // Portfolio > Portfolios menu."
    //
    // The "Portfolio" section sits at level 2 of the menu tree, so it is
    // rendered as a clickable section toggle (only level 3+ menus with
    // children degrade into a non-clickable dropdown header).
    // "Portfolios" is the leaf under it.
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
                // Gate: wait until the TARGET action is mounted, not just
                // "a list is on screen".
                content: "Portfolios list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Portfolios)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ];
    }

    // Opens the row identified by its Title. Portfolios that are not
    // opened yet have no number, so setUpClass gives every fixture
    // portfolio a unique title and that title is the only stable row key.
    function openPortfolioByTitle(title) {
        return [
            {
                content: "Open the portfolio",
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

    // IK: docs/portfolio/01-create.md
    tour.register(
        "ssi_portfolio_management_portfolio_create",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Portfolio Management > Portfolio > Portfolios menu.
            openPortfolioList(),
            [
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

                // Flow 3 -- Fill in the required fields: Title, Date Start,
                // Date End. Responsible keeps its default value.
                {
                    content: "Fill in the Title",
                    trigger: ".o_field_widget[name='title']",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: "text Tour Portfolio Created",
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

                // Flow 4 (optional fields) is skipped.

                // Flow 5 -- Click Save.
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

                // Post-Condition -- a new record is created in Draft
                // status. The document number still being "/" is a field
                // VALUE and belongs to the unit test, not to this tour.
                {
                    content: "Status is Draft",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='draft'].btn-primary",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/portfolio/17-set-scoring-criteria.md
    tour.register(
        "ssi_portfolio_management_portfolio_set_scoring_criteria",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Portfolio Management > Portfolio > Portfolios menu.
            openPortfolioList(),
            // Flow 2 -- Open the draft portfolio that needs criteria.
            openPortfolioByTitle("Tour Portfolio Criteria"),
            [
                // Flow 3 -- Click the Edit button.
                {
                    content: "Click Edit",
                    trigger: ".o_form_button_edit",
                    extra_trigger: ".o_form_view.o_form_readonly",
                },
                // Flow 4 -- Open the Scoring Criteria tab.
                {
                    content: "Open the Scoring Criteria tab",
                    trigger: ".o_notebook .nav-link:contains(Scoring Criteria)",
                    extra_trigger: ".o_form_view.o_form_editable",
                },
                // Flow 5 -- Click Add a line and fill in the criterion.
                {
                    content: "Click Add a line",
                    trigger: ".tab-pane.active .o_field_x2many_list_row_add a",
                    extra_trigger:
                        ".o_notebook .nav-link.active:contains(Scoring Criteria)",
                },
                {
                    content: "Type the Name",
                    trigger:
                        ".tab-pane.active .o_selected_row .o_field_widget[name='name']",
                    run: "text Tour Criterion Alpha",
                },
                {
                    content: "Type the Weight",
                    trigger:
                        ".tab-pane.active .o_selected_row .o_field_widget[name='weight']",
                    run: "text 100",
                },
                // Flow 7 -- Click Save.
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
                // Post-Condition -- the criterion is listed on the tab and
                // the status remains Draft. The criterion name is never on
                // this form before the row is added and saved.
                {
                    content: "The criterion is listed",
                    trigger:
                        ".tab-pane.active .o_data_row:contains(Tour Criterion Alpha)",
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
            ]
        )
    );

    // IK: docs/portfolio/18-set-composition-target.md
    tour.register(
        "ssi_portfolio_management_portfolio_set_composition_target",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Portfolio Management > Portfolio > Portfolios menu.
            openPortfolioList(),
            // Flow 2 -- Open the portfolio that needs a composition target.
            openPortfolioByTitle("Tour Portfolio Composition"),
            [
                // Flow 3 -- Click the Edit button.
                {
                    content: "Click Edit",
                    trigger: ".o_form_button_edit",
                    extra_trigger: ".o_form_view.o_form_readonly",
                },
                // Flow 4 -- Open the Composition tab.
                {
                    content: "Open the Composition tab",
                    trigger: ".o_notebook .nav-link:contains(Composition)",
                    extra_trigger: ".o_form_view.o_form_editable",
                },
                // Flow 5 -- Fill in the target.
                {
                    content: "Type the Target Run",
                    trigger:
                        ".tab-pane.active .o_field_widget[name='target_run_percent']",
                    extra_trigger: ".o_notebook .nav-link.active:contains(Composition)",
                    run: "text 60",
                },
                {
                    content: "Type the Target Improve",
                    trigger:
                        ".tab-pane.active .o_field_widget[name='target_improve_percent']",
                    run: "text 40",
                },
                // Flow 6 -- Fill in the periodic review.
                {
                    content: "Type the Review Interval",
                    trigger:
                        ".tab-pane.active .o_field_widget[name='review_interval_months']",
                    run: "text 6",
                },
                // Flow 7 -- Click Save.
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
                // Post-Condition -- the targets are saved and the status is
                // unchanged. A fresh portfolio shows 0.00 in both targets, so
                // the figures below are only reachable after the save.
                {
                    content: "The Run target is saved",
                    trigger:
                        ".tab-pane.active .o_field_widget[name='target_run_percent']:contains(60.00)",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "The Improve target is saved",
                    trigger:
                        ".tab-pane.active .o_field_widget[name='target_improve_percent']:contains(40.00)",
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
            ]
        )
    );

    // IK: docs/portfolio/04-confirm.md
    tour.register(
        "ssi_portfolio_management_portfolio_confirm",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openPortfolioList(),
            openPortfolioByTitle("Tour Portfolio Confirm"),
            pressAndConfirm(
                "action_confirm",
                "Confirm",
                "confirm",
                "Waiting for Approval"
            )
        )
    );

    // IK: docs/portfolio/05-approve.md
    tour.register(
        "ssi_portfolio_management_portfolio_approve",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openPortfolioList(),
            openPortfolioByTitle("Tour Portfolio Approve"),
            // Flow 3-4 -- Click Approve, then OK on the dialog.
            // Post-Condition -- the standard approval.template has a
            // single level, so the final approval opens the portfolio
            // directly: status changes to On Progress. The document number
            // is a field VALUE and belongs to the unit test.
            pressAndConfirm("action_approve_approval", "Approve", "open", "On Progress")
        )
    );

    // IK: docs/portfolio/06-reject.md
    tour.register(
        "ssi_portfolio_management_portfolio_reject",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openPortfolioList(),
            openPortfolioByTitle("Tour Portfolio Reject"),
            pressAndConfirm("action_reject_approval", "Reject", "reject", "Rejected")
        )
    );

    // IK: docs/portfolio/09-finish.md
    tour.register(
        "ssi_portfolio_management_portfolio_finish",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openPortfolioList(),
            openPortfolioByTitle("Tour Portfolio Finish"),
            pressAndConfirm("action_done", "Done", "done", "Done")
        )
    );

    // IK: docs/portfolio/10-cancel.md
    tour.register(
        "ssi_portfolio_management_portfolio_cancel",
        {
            test: true,
            url: "/web",
        },
        [].concat(openPortfolioList(), openPortfolioByTitle("Tour Portfolio Cancel"), [
            // Flow 3 -- Click the Cancel button. The button is
            // type="action", so its name= is resolved to a numeric
            // window action id at render time and can never be matched
            // by [name='action_cancel'] -- the label is the only stable
            // handle here.
            {
                content: "Click the Cancel button",
                trigger: ".o_statusbar_buttons button:contains(Cancel)",
                extra_trigger: ".o_form_view",
            },
            {
                // Wizard gate. In 14.0 an in-modal trigger must NOT be
                // prefixed with ".modal". Gating on the
                // cancel_reason_id widget rather than on
                // ".o_form_view" matters: the record's own form view
                // sits behind the wizard.
                content: "Wizard is open",
                trigger: ".o_field_widget[name='cancel_reason_id']",
                run: function () {
                    // Assertion only.
                },
            },

            // Flow 4 -- Select the Cancellation Reason (radio widget:
            // click its label).
            {
                content: "Select the cancellation reason",
                trigger:
                    ".o_field_widget[name='cancel_reason_id'] label:contains(Tour Portfolio Cancel Reason)",
            },

            // Flow 5 -- Click Confirm.
            {
                content: "Confirm the wizard",
                trigger: ".modal-footer button[name='action_confirm']",
            },

            // Flow 6 -- Click OK on the stacked confirmation dialog.
            {
                content: "Confirm the stacked dialog",
                trigger: ".modal-footer button.btn-primary",
                in_modal: true,
            },

            // Post-Condition -- status changes to Cancelled.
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

    // IK: docs/portfolio/12-restart.md
    tour.register(
        "ssi_portfolio_management_portfolio_restart",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openPortfolioList(),
            openPortfolioByTitle("Tour Portfolio Reopen"),
            pressAndConfirm("action_restart", "Restart", "draft", "Draft")
        )
    );

    // IK: docs/portfolio/14-restart-approval.md
    tour.register(
        "ssi_portfolio_management_portfolio_restart_approval",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            openPortfolioList(),
            openPortfolioByTitle("Tour Portfolio StuckApproval"),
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
                // without changing the status: the Approve button shows up
                // for the active approver.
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

    // IK: docs/portfolio/15-reload-policy-template.md
    tour.register(
        "ssi_portfolio_management_portfolio_reload_policy_template",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1-2 -- Open the menu, then open the portfolio.
            openPortfolioList(),
            openPortfolioByTitle("Tour Portfolio PolicyReload"),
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

                // Post-Condition -- the Policy Template is re-assigned to
                // the highest-sequence template that matches. The button
                // lives inside the sheet, so it is never disabled and a
                // ":enabled" gate would match at once; the gate is the
                // data delta instead: the fixture portfolio starts on the
                // Standard template and only the reload can bring in the
                // template named below.
                {
                    content: "Policy Template is re-assigned",
                    trigger:
                        ".o_field_widget[name='policy_template_id']:contains(Tour Policy Reloaded)",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );
});

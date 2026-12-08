// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_portfolio_management_strategic_management.portfolio_tour", function (
    require
) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/portfolio/01-create.md
    //
    // Delta tour: the navigation is the one of the base work instruction
    // (docs/portfolio/01-create.md of ssi_portfolio_management), and the only
    // assertion is the field this module adds to the form.
    tour.register(
        "ssi_portfolio_management_strategic_management_portfolio_create",
        {
            test: true,
            url: "/web",
        },
        [
            // -- Flow 1 (base IK) -- Open the Portfolio Management > Portfolio > Portfolios menu.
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
                    // Assertion only; do not trigger the default click.
                },
            },
            // -- Flow 2 (base IK) -- Click the New button. (14.0: "Create")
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
            // -- Delta -- the Plan field is on the form.
            {
                content: "The Plan field is displayed",
                trigger: ".o_form_view .o_field_widget[name='plan_id']",
                extra_trigger: ".o_form_view.o_form_editable",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
        ]
    );

    // IK: docs/portfolio/18-set-composition-target.md
    //
    // Delta tour: the navigation and the Composition tab are the ones of the
    // base work instruction (docs/portfolio/18-set-composition-target.md of
    // ssi_portfolio_management); the steps below are the line that this module
    // adds under the Run and Improve blocks. The actual share and the
    // deviation are covered by the unit test.
    tour.register(
        "ssi_portfolio_management_strategic_management_portfolio_set_composition_target",
        {
            test: true,
            url: "/web",
        },
        [
            // -- Flow 1 (base IK) -- Open the Portfolio Management > Portfolio > Portfolios menu.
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
                    // Assertion only; do not trigger the default click.
                },
            },
            // -- Flow 2 (base IK) -- Open the portfolio. Its number is given
            // on start, so the unique title is the only stable row key.
            {
                content: "Open the portfolio",
                trigger:
                    ".o_data_row:contains(Tour Portfolio Objective Target) .o_data_cell:first",
                extra_trigger: ".o_list_view",
            },
            // -- Flow 3 (base IK) -- Click the Edit button.
            {
                content: "Click Edit",
                trigger: ".o_form_button_edit",
                extra_trigger: ".o_form_view.o_form_readonly",
            },
            // -- Flow 4 (base IK) -- Open the Composition tab.
            {
                content: "Open the Composition tab",
                trigger: ".o_notebook .nav-link:contains(Composition)",
                extra_trigger: ".o_form_view.o_form_editable",
            },
            // -- Delta -- add the line of the objective.
            {
                content: "Click Add a line",
                trigger:
                    ".tab-pane.active .o_field_x2many[name='objective_target_ids'] .o_field_x2many_list_row_add a",
                extra_trigger: ".o_notebook .nav-link.active:contains(Composition)",
            },
            {
                content: "Type the Target",
                trigger: ".o_selected_row .o_field_widget[name='target_percent']",
                run: "text 50",
            },
            {
                content: "Type the Objective",
                trigger: ".o_selected_row .o_field_many2one[name='objective_id'] input",
                run: "text Tour Objective Target",
            },
            {
                content: "Pick the Objective from the dropdown",
                trigger:
                    ".ui-autocomplete .ui-menu-item a:contains(Tour Objective Target)",
            },
            // -- Flow 7 (base IK) -- Click Save.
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
            // -- Post-Condition -- the line is saved with its target. A fresh
            // portfolio has no line, so the row is only reachable after the
            // save.
            {
                content: "The line of the objective is saved",
                trigger:
                    ".tab-pane.active .o_field_x2many[name='objective_target_ids'] .o_data_row:contains(Tour Objective Target)",
                run: function () {
                    // Assertion only.
                },
            },
            {
                // Column 1 of the line is the Target (column 0 is the
                // Objective); Actual and Deviation are further right.
                content: "The target of the line is saved",
                trigger:
                    ".tab-pane.active .o_field_x2many[name='objective_target_ids'] .o_data_row:contains(Tour Objective Target) .o_data_cell:eq(1):contains(50.00)",
                run: function () {
                    // Assertion only.
                },
            },
        ]
    );
});

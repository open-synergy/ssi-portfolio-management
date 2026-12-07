// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_portfolio_management_analytic_budget.portfolio_tour", function (
    require
) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/portfolio/18-set-composition-target.md (E1 delta --
    // Additional Fields)
    // Navigation (open menu -> open the portfolio -> Edit -> Composition
    // tab -> Save) is taken from the base IK
    // ssi_portfolio_management/docs/portfolio/18-set-composition-target.md
    // Flow steps 1-4 and 7. The delta steps come from this module's own IK:
    // the three cost category targets are typed in the Composition tab.
    tour.register(
        "ssi_portfolio_management_analytic_budget_portfolio_set_composition_target",
        {
            test: true,
            url: "/web",
        },
        [
            // -- Base Flow 1 -- Open the Portfolio Management > Portfolio >
            // Portfolios menu.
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

            // -- Base Flow 2 -- Open the portfolio that needs a cost category
            // target.
            {
                content: "Open the portfolio",
                trigger:
                    ".o_data_row:contains(Tour Cost Portfolio Composition) .o_data_cell:first",
                extra_trigger: ".o_list_view",
            },
            {
                content: "Form is open",
                trigger: ".o_form_view",
                run: function () {
                    // Assertion only.
                },
            },

            // -- Base Flow 3 -- Click the Edit button.
            {
                content: "Click Edit",
                trigger: ".o_form_button_edit",
                extra_trigger: ".o_form_view.o_form_readonly",
            },

            // -- Base Flow 4 -- Open the Composition tab.
            {
                content: "Open the Composition tab",
                trigger: ".o_notebook .nav-link:contains(Composition)",
                extra_trigger: ".o_form_view.o_form_editable",
            },

            // -- Delta -- Fill in the cost category target.
            {
                content: "Type the Target Core Service",
                trigger:
                    ".tab-pane.active .o_field_widget[name='target_core_service_percent']",
                extra_trigger: ".o_notebook .nav-link.active:contains(Composition)",
                run: "text 60",
            },
            {
                content: "Type the Target Quality Improvement",
                trigger:
                    ".tab-pane.active .o_field_widget[name='target_quality_improvement_percent']",
                run: "text 30",
            },
            {
                content: "Type the Target New Development",
                trigger:
                    ".tab-pane.active .o_field_widget[name='target_new_development_percent']",
                run: "text 10",
            },

            // -- Base Flow 7 -- Click Save.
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

            // -- Delta Post-Condition -- a fresh portfolio shows 0.00 in the
            // targets, so the figures below are only reachable after the save.
            {
                content: "The Core Service target is saved",
                trigger:
                    ".tab-pane.active .o_field_widget[name='target_core_service_percent']:contains(60.00)",
                run: function () {
                    // Assertion only.
                },
            },
            {
                content: "The Quality Improvement target is saved",
                trigger:
                    ".tab-pane.active .o_field_widget[name='target_quality_improvement_percent']:contains(30.00)",
                run: function () {
                    // Assertion only.
                },
            },
            {
                content: "The New Development target is saved",
                trigger:
                    ".tab-pane.active .o_field_widget[name='target_new_development_percent']:contains(10.00)",
                run: function () {
                    // Assertion only.
                },
            },
            {
                content: "The cost composition deviation is shown",
                trigger:
                    ".tab-pane.active .o_field_widget[name='cost_composition_deviation']",
                run: function () {
                    // Assertion only.
                },
            },
        ]
    );
});

// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_portfolio_management_strategic_management_analytic_budget.strategy_plan_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        // IK: docs/strategy_plan/01-create.md
        //
        // Delta tour: the navigation is the one of the base work instruction
        // (docs/strategy_plan/01-create.md of ssi_strategic_management), and
        // the only assertion is the tab this module adds to the form.
        tour.register(
            "ssi_portfolio_management_strategic_management_analytic_budget_strategy_plan_create",
            {
                test: true,
                url: "/web",
            },
            [
                // -- Flow 1 (base IK) -- Open the Strategic Management >
                // Strategy > Plans menu.
                tour.stepUtils.showAppsMenuItem(),
                {
                    content: "Open the Strategic Management app",
                    trigger:
                        '.o_app[data-menu-xmlid="ssi_strategic_management.menu_strategic_management_root"]',
                },
                {
                    content: "Open the Strategy menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_strategic_management.menu_strategic_management_strategy"]',
                },
                {
                    content: "Open the Plans menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_strategic_management.strategy_plan_menu"]',
                },
                {
                    // Gate: wait until the TARGET action is mounted, not just
                    // "a list is on screen".
                    content: "Plans list is displayed",
                    trigger: ".o_control_panel .breadcrumb-item.active:contains(Plans)",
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
                // -- Delta -- the Cost tab is on the form.
                {
                    content: "Open the Cost tab",
                    trigger: ".o_notebook .nav-link:contains(Cost)",
                    extra_trigger: ".o_form_view.o_form_editable",
                },
                {
                    content: "The planned cost of the core service is displayed",
                    trigger:
                        ".tab-pane.active .o_field_widget[name='amount_planned_core_service']",
                    extra_trigger: ".o_notebook .nav-link.active:contains(Cost)",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                {
                    content: "The cost realization of the new development is displayed",
                    trigger:
                        ".tab-pane.active .o_field_widget[name='amount_realized_new_development']",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        );
    }
);

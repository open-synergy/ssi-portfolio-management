// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_portfolio_management_analytic_budget.portfolio_component_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        // IK: docs/portfolio_component/01-create.md (E1 delta -- Additional
        // Fields)
        // Navigation (open menu -> New) is taken from the base IK
        // ssi_portfolio_management/docs/portfolio_component/01-create.md
        // Flow steps 1-2 -- see skill odoo-development-ui-test,
        // scope-and-boundaries.md §1 ("Backing dua file: tour extension =
        // base IK U delta IK"). The delta assertion comes from this
        // module's own IK: the Analytic Account and Cost Category fields are on
        // the create form. The tour stops there; it does not fill, save, or confirm
        // (E1 delta-only).
        tour.register(
            "ssi_portfolio_management_analytic_budget_portfolio_component_create",
            {
                test: true,
                url: "/web",
            },
            [
                // -- Base Flow 1 -- Open the Portfolio Management > Portfolio >
                // Components menu.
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
                    content: "Components list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(Components)",
                    extra_trigger: ".o_list_view",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },

                // -- Base Flow 2 -- Click the New button. (14.0: "Create")
                {
                    content: "Click New",
                    trigger: ".o_list_button_add",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open in edit mode",
                    trigger: ".o_form_view.o_form_editable",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },

                // -- Delta assertion -- the Analytic Account field is on the
                // create form. The tour stops here (E1 delta-only).
                {
                    content: "Analytic Account field is visible on the form",
                    trigger:
                        ".o_form_view.o_form_editable .o_field_widget[name='analytic_account_id']",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },

                // -- Delta assertion -- the Cost Category field is on the
                // create form. The tour stops here (E1 delta-only).
                {
                    content: "Cost Category field is visible on the form",
                    trigger:
                        ".o_form_view.o_form_editable .o_field_widget[name='cost_category']",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        );
    }
);

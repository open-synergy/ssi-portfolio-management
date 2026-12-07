// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_portfolio_management_strategic_management.portfolio_component_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        // IK: docs/portfolio_component/01-create.md
        //
        // Delta tour: the navigation is the one of the base work instruction
        // (docs/portfolio_component/01-create.md of ssi_portfolio_management), and the
        // assertions are the field and the tab this module adds to the form.
        tour.register(
            "ssi_portfolio_management_strategic_management_portfolio_component_create",
            {
                test: true,
                url: "/web",
            },
            [
                // -- Flow 1 (base IK) -- Open the Portfolio Management > Portfolio > Components menu.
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
                // -- Delta -- the Strategy tab holds the strategy fields.
                {
                    content: "Open the Strategy tab",
                    trigger: ".o_notebook .nav-link:contains(Strategy)",
                    extra_trigger: ".o_form_view.o_form_editable",
                },
                {
                    content: "The Objectives field is displayed",
                    trigger:
                        ".o_notebook .tab-pane.active .o_field_widget[name='objective_ids']",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        );
    }
);

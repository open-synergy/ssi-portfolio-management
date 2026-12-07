// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_portfolio_management_project.portfolio_component_tour", function (
    require
) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/portfolio_component/17-create-project.md
    tour.register(
        "ssi_portfolio_management_project_portfolio_component_create_project",
        {
            test: true,
            url: "/web",
        },
        [
            // -- Flow 1 -- Open the Portfolio Management > Portfolio >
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

            // -- Flow 2 -- Open the component. Its number is assigned on
            // start, so the unique title is the only stable row key.
            {
                content: "Open the component",
                trigger:
                    ".o_data_row:contains(Tour Component CreateProject) .o_data_cell:first",
                extra_trigger: ".o_list_view",
            },
            {
                content: "Form is open",
                trigger: ".o_form_view",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },

            // -- Flow 3 -- Click Create Project. The button is a
            // type="object" call without a confirmation dialog.
            {
                content: "Click the Create Project button",
                trigger: ".o_statusbar_buttons button[name='action_create_project']",
                extra_trigger: ".o_form_view",
            },
            {
                // Gate: the project form, never the component form (the
                // task label field exists on the project form only).
                content: "The project form is open",
                trigger: ".o_form_view .o_field_widget[name='label_tasks']",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },

            // -- Flow 4 -- Open the Settings tab of the project.
            {
                content: "Open the Settings tab",
                trigger: ".o_notebook .nav-link:contains(Settings)",
                extra_trigger: ".o_form_view .o_field_widget[name='label_tasks']",
            },

            // -- Post-Condition -- the project shows the component.
            {
                content: "The project is linked to the component",
                trigger:
                    ".o_notebook .tab-pane.active .o_field_widget[name='portfolio_component_id']:contains(Tour Component CreateProject)",
                run: function () {
                    // Assertion only; do not trigger the default click.
                },
            },
        ]
    );
});

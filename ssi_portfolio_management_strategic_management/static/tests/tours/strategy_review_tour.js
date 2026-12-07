// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_portfolio_management_strategic_management.strategy_review_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        // IK: docs/strategy_review/01-create.md
        //
        // Delta tour: the navigation is the one of the base work instruction
        // (docs/strategy_review/01-create.md of ssi_strategic_management), and the
        // assertion is the column this module adds to the Snapshot tab. The snapshot
        // lines themselves are covered by the unit test.
        tour.register(
            "ssi_portfolio_management_strategic_management_strategy_review_create",
            {
                test: true,
                url: "/web",
            },
            [
                // -- Flow 1 (base IK) -- Open the Strategic Management > Monitoring > Reviews menu.
                tour.stepUtils.showAppsMenuItem(),
                {
                    content: "Open the Strategic Management app",
                    trigger:
                        '.o_app[data-menu-xmlid="ssi_strategic_management.menu_strategic_management_root"]',
                },
                {
                    content: "Open the Monitoring menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_strategic_management.menu_strategic_management_monitoring"]',
                },
                {
                    content: "Open the Reviews menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_strategic_management.strategy_review_menu"]',
                },
                {
                    // Gate: wait until the TARGET action is mounted, not just
                    // "a list is on screen".
                    content: "Reviews list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(Reviews)",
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
                // -- Delta -- the Snapshot tab lists the component of a line.
                {
                    content: "Open the Snapshot tab",
                    trigger: ".o_notebook .nav-link:contains(Snapshot)",
                    extra_trigger: ".o_form_view.o_form_editable",
                },
                {
                    content: "The Component column is displayed",
                    trigger: "th[data-name='component_id']",
                    extra_trigger: ".o_notebook .tab-pane.active",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        );
    }
);

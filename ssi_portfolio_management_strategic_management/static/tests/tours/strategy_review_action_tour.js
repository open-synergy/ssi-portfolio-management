// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_portfolio_management_strategic_management.strategy_review_action_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        // IK: docs/strategy_review_action/01-create.md
        //
        // Delta tour: the navigation is the one of the base work instruction
        // (docs/strategy_review_action/01-create.md of ssi_strategic_management), and the
        // assertion is the field this module adds to the editable row.
        tour.register(
            "ssi_portfolio_management_strategic_management_strategy_review_action_create",
            {
                test: true,
                url: "/web",
            },
            [
                // -- Flow 1 (base IK) -- Open the Strategic Management > Monitoring > Corrective Actions menu.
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
                    content: "Open the Corrective Actions menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_strategic_management.strategy_review_corrective_action_menu"]',
                },
                {
                    // Gate: wait until the TARGET action is mounted, not just
                    // "a list is on screen".
                    content: "Corrective Actions list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(Corrective Actions)",
                    extra_trigger: ".o_list_view",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
                // -- Flow 2 (base IK) -- Click the New button. The list is
                // editable, so an editable row is added instead of a form.
                {
                    content: "Click New",
                    trigger: ".o_list_button_add",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "An editable row is added to the list",
                    trigger: ".o_list_view .o_selected_row",
                    run: function () {
                        // Assertion only.
                    },
                },
                // -- Delta -- the Component field is on the row.
                {
                    content: "The Component field is displayed",
                    trigger: ".o_selected_row .o_field_widget[name='component_id']",
                    extra_trigger: ".o_list_view .o_selected_row",
                    run: function () {
                        // Assertion only; do not trigger the default click.
                    },
                },
            ]
        );
    }
);

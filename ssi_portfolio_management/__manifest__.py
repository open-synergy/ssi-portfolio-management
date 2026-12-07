# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    "name": "Portfolio Management",
    "version": "14.0.1.0.0",
    "website": "https://simetri-sinergi.id",
    "author": "OpenSynergy Indonesia, PT. Simetri Sinergi Indonesia",
    "license": "AGPL-3",
    "installable": True,
    "application": True,
    "depends": [
        "ssi_hr",
        "ssi_master_data_mixin",
        "ssi_transaction_confirm_mixin",
        "ssi_transaction_open_mixin",
        "ssi_transaction_done_mixin",
        "ssi_transaction_cancel_mixin",
        "ssi_transaction_date_duration_mixin",
        "web_tour",
    ],
    "data": [
        "security/ir_module_category_data.xml",
        "security/ir_module_category/portfolio.xml",
        "security/res_groups/portfolio.xml",
        "security/ir_model_access/portfolio.xml",
        "security/ir_rule/portfolio.xml",
        "ir_sequence/portfolio.xml",
        "sequence_template/portfolio.xml",
        "approval_template/portfolio.xml",
        "policy_template/portfolio.xml",
        "menu.xml",
        "views/portfolio.xml",
        "views/assets.xml",
    ],
}

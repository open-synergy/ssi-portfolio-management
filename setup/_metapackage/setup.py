import setuptools

with open('VERSION.txt', 'r') as f:
    version = f.read().strip()

setuptools.setup(
    name="odoo14-addons-open-synergy-ssi-portfolio-management",
    description="Meta package for open-synergy-ssi-portfolio-management Odoo addons",
    version=version,
    install_requires=[
        'odoo14-addon-ssi_portfolio_management',
        'odoo14-addon-ssi_portfolio_management_analytic_budget',
        'odoo14-addon-ssi_portfolio_management_operating_unit',
        'odoo14-addon-ssi_portfolio_management_project',
        'odoo14-addon-ssi_portfolio_management_strategic_management',
        'odoo14-addon-ssi_portfolio_management_strategic_management_analytic_budget',
    ],
    classifiers=[
        'Programming Language :: Python',
        'Framework :: Odoo',
        'Framework :: Odoo :: 14.0',
    ]
)

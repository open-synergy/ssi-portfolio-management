.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

=============================================================
Portfolio Management + Strategic Management + Analytic Budget
=============================================================

Glue module between ``ssi_portfolio_management_strategic_management`` and
``ssi_portfolio_management_analytic_budget``. The strategy plan form gains a
**Cost** tab that shows the planned cost and the cost realization of the
portfolio components that serve the plan, split by cost category (core service,
quality improvement and new development). Cancelled and rejected components are
left out, and the components of a portfolio without a plan are not counted in any
plan. No figure is stored on the plan: every figure is computed from the
components.

The module is installed automatically when both glue modules are installed.


Work Instruction
================

* `Create Strategy Plan <docs/strategy_plan/01-create.html>`_


Installation
============

To install this module, you need to:

1.  Clone the branch 14.0 of the repository https://github.com/open-synergy/ssi-portfolio-management
2.  Add the path to this repository in your configuration (addons-path)
3.  Update the module list (Must be on developer mode)
4.  Go to menu *Apps -> Apps -> Main Apps*
5.  Search For *Portfolio Management + Strategic Management + Analytic Budget*
6.  Install the module


Bug Tracker
===========

Bugs are tracked on `GitHub Issues
<https://github.com/open-synergy/ssi-portfolio-management/issues>`_. In case of trouble, please
check there if your issue has already been reported. If you spotted it first,
help us smash it by providing detailed and welcomed feedback.


Credits
=======

Contributors
------------

* Andhitia Rama <andhitia.r@gmail.com>

Maintainer
----------

.. image:: https://simetri-sinergi.id/logo.png
   :alt: PT. Simetri Sinergi Indonesia
   :target: https://simetri-sinergi.id

This module is maintained by the PT. Simetri Sinergi Indonesia.

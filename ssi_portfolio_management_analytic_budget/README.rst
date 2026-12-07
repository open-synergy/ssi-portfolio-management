.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

==================================================
Portfolio Management + Analytic Budget Integration
==================================================

Glue module between ``ssi_portfolio_management`` and ``ssi_analytic_budget``.
A portfolio component can be linked to an analytic account and then shows the
planned cost, the cost realization and the budget absorption of the open and
done analytic budgets of that account (child accounts included) whose period
overlaps the period of the component. No budget figure is stored on the
component: every figure is computed from the analytic budgets. While a
component is in progress, a budget absorption that is ahead of its progress
lowers its health. The analytic budget form lists the portfolio components that
use its analytic account. Every component also carries a cost category (core
service, quality improvement or new development), and the portfolio form shows
the planned cost and the cost realization of its components in total and per
category, leaving out the cancelled and rejected ones. The portfolio also holds a
target share of the allocation for each cost category; the three targets must add
up to 100. The Composition tab shows the actual share of each cost category in the
latest completed decision cycle, counting only the lines decided Keep or Improve,
together with its deviation from the target and a flag raised when the deviation is
above the composition tolerance.

The module is installed automatically when both applications are installed.


Work Instruction
================

* `Create Component <docs/portfolio_component/01-create.html>`_
* `Set Composition Target <docs/portfolio/18-set-composition-target.html>`_


Installation
============

To install this module, you need to:

1.  Clone the branch 14.0 of the repository https://github.com/open-synergy/ssi-portfolio-management
2.  Add the path to this repository in your configuration (addons-path)
3.  Update the module list (Must be on developer mode)
4.  Go to menu *Apps -> Apps -> Main Apps*
5.  Search For *Portfolio Management + Analytic Budget Integration*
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

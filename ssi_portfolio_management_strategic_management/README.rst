.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

===========================================
Portfolio Management + Strategic Management
===========================================

Glue module between ``ssi_portfolio_management`` and
``ssi_strategic_management``. It ties the portfolio to the strategy, so
that the portfolio module itself does not depend on the strategy.

A portfolio and a portfolio component belong to a strategy plan. The period
of a portfolio stays within the period of its plan, a sub-portfolio serves
the same plan as its parent portfolio, and a component serves the plan of its
portfolio. A component points to the objectives, KPIs and outcomes of the plan
that it is meant to move and to the capabilities that it builds. It also holds
the status and the evidence of its contribution. A logic line can point to a
KPI or to an outcome, and a milestone can state the level of its evidence.
All of them must be inside the scope of the component. The plan form lists
the portfolios and the components that serve it, and the capability form
lists the components that build it.

A component can only be started while its plan is in progress, in addition to
the decision of the portfolio cycle. The Copy Run Components button of the
portfolio gives the copy the plan of the next portfolio and, when that is
another plan, leaves the objectives, KPIs and outcomes empty. A component
without a plan is not checked, so portfolios that do not serve a plan keep
working as they do without this module.

The plan is optional by default. A company can make it mandatory through the
*Portfolio Requires Strategy Plan* setting on the company form (*Portfolio
Management* tab, visible to the *Portfolio Plan Requirement* group). When it is
on, a portfolio of that company cannot be confirmed without a plan.

The snapshot of a strategy review lists the components of the plan again,
with their progress and health at that moment, filtered by department when the
review has one. The review line and the corrective action point to the
component, and the actions *Revise Component* and *Stop Component* require
one.

The composition of a portfolio can also be aimed at the objectives of its
plan. On the *Composition* tab, the portfolio lists a target share for each
objective of its plan. The targets of a portfolio add up to 100 at most, an
objective has one target only, and the targets can be changed while the
portfolio is a draft or open. The actual share of an objective is read from the
latest completed decision cycle: the allocation of a component that is kept or
improved is divided equally over its objectives, and a component without an
objective counts in the total only. The deviation is the gap between the
target and the actual share, and the portfolio is flagged when one of the gaps
is above its composition tolerance.

A confirmed or done strategy review starts the rebalancing of its plan with the
*Start Rebalancing* button. It opens one review cycle for every portfolio of
the plan that is in progress (and, when the review has a department, for the
portfolios of that department), tied to the review and loaded with the
latest decisions of the portfolio. Pressing the button again creates nothing
new, and the *Cycles* smart button of the review lists them.

The module is installed automatically when both ``ssi_portfolio_management``
and ``ssi_strategic_management`` are installed.


Adoption of the initiatives of the strategic management module
================================================================

Up to ``ssi_strategic_management`` 14.0.1.x the initiatives lived in the
strategy module. Version 14.0.2.0.0 of that module renames them to portfolio
components and keeps the old decision and the health thresholds in legacy
columns, and this module owns their fields. When the module is installed, a
hook adopts the components that have a plan but no portfolio:

1. For every such plan, one portfolio is created with the title, the company
   and the period of the plan and the health thresholds of the plan type (the
   defaults when the plan type had none). It is written straight to *Open*,
   because the components were already running.
2. For every such portfolio, one completed cycle *Initial decisions (migrated)*
   dated on the day of the installation holds one line for every component
   that had a decision, with its decision and its decision note.
3. The decision of the components is computed again.

The hook does nothing on a database without such components and a second run
finds nothing left to adopt. The legacy columns are not dropped.

The strategy module, the portfolio module and this module must be upgraded in
one run, so that the migration of the strategy module renames the tables before
the portfolio module creates them::

   odoo -d <database> -u ssi_strategic_management,ssi_portfolio_management,ssi_portfolio_management_strategic_management --stop-after-init


Work Instruction
================

* `Create Portfolio <docs/portfolio/01-create.html>`_
* `Create Portfolio Component <docs/portfolio_component/01-create.html>`_
* `Create Strategy Review <docs/strategy_review/01-create.html>`_
* `Create Strategy Review Corrective Action <docs/strategy_review_action/01-create.html>`_
* `Set Composition Target <docs/portfolio/18-set-composition-target.html>`_
* `Start Rebalancing <docs/strategy_review/17-start-rebalancing.html>`_


Installation
============

To install this module, you need to:

1.  Clone the branch 14.0 of the repository https://github.com/open-synergy/ssi-portfolio-management
2.  Clone the branch 14.0 of the repository https://github.com/open-synergy/ssi-strategic-management
3.  Add the paths to these repositories in your configuration (addons-path)
4.  Update the module list (Must be on developer mode)
5.  Go to menu *Apps -> Apps -> Main Apps*
6.  Search For *Portfolio Management + Strategic Management*
7.  Install the module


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

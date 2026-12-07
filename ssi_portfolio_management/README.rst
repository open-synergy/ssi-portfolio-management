.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

====================
Portfolio Management
====================

Portfolio management application for companies that run on Odoo. This
module provides the application skeleton, the security categories, the main
menu and the portfolio, the container that the components of the portfolio
are placed in.

A portfolio has a period, an owner, an intake deadline after which proposals
count as late, a funding envelope and the health thresholds used to judge the
schedule of its components. Portfolios can be nested: the period of a
sub-portfolio must stay within the period of its parent, and the total
envelope of the non-cancelled sub-portfolios cannot exceed the envelope of
the parent. Cancelled sub-portfolios are left out of that total.

A portfolio goes through an approval workflow. The final approval is the
endorsement of the portfolio and opens it directly, so there is no separate
Start button. Approval is tiered: a parent portfolio can only be approved
after every non-cancelled sub-portfolio is approved or done, so a tree is
approved from the leaves up. An open portfolio can be finished, and a draft,
waiting or open portfolio can be cancelled.

A portfolio holds components, the pieces of work that are proposed to it. A
component has an owner, a department, a period, a work type and a progress
method. Progress is measured by weighted milestones, by a manual figure or by
Python code. The work type drives the portfolio mode: services and processes
are run work, every other type is improvement work. While a component is
running its health is compared with the schedule of its period, using the
yellow and red thresholds of the portfolio. A component remembers the day it
was proposed and is flagged as a late proposal when that day is after the
intake deadline of the portfolio. Components follow their own approval
workflow and, once approved, are started explicitly.

Components are decided in decision cycles. A decision cycle belongs to a
running portfolio, lists the components to decide on with one decision each
(keep, improve, merge, defer or stop), and can be regular or a review that
revises earlier decisions. The Load Candidates button fills the cycle with the
components of the portfolio that are still alive. A cycle cannot be confirmed
while a line has no decision or when the total allocation exceeds the
envelope of the portfolio. The final approval completes the cycle directly,
and from then on its lines are locked, so the history of decisions is kept.
The decision of a component is the one of the completed cycle with the latest
decision date. A component can only be started when that decision is keep or
improve.

Components are scored before they are decided. While a portfolio is a draft it
holds scoring criteria, each with a weight, and the weights must add up to 100
before the portfolio can be confirmed. A portfolio without criteria is not
scored. In a decision cycle every line gets a score from 0 to 100 for each
criterion, and the Load Candidates and Load Scores buttons create the missing
scores. The total score of a line is the sum of each score multiplied by the
weight of its criterion. The lines are ranked from the highest total score, a
tie going to the smaller requested amount, and the requested amounts are added
up down the ranking: a line whose cumulative amount fits in the envelope of the
portfolio is above the envelope line, the others are below it. A cycle of a
portfolio with criteria cannot be confirmed while a line is missing a score. The
criteria are locked once the portfolio leaves draft and the scores are locked
once the cycle leaves draft. The rank only helps to prioritise: the decision on
each line is still entered by hand.

A portfolio can point to a previous portfolio. The Copy Run Components button
then copies the run components of the previous portfolio that are still
alive, together with their milestones and logic lines, as new draft
components. Components that were already copied are skipped, so the button can
be pressed again safely.

A portfolio also holds the composition it aims at. The target says which share
of the allocation should go to Run work and which to Improve work, and the two
shares must add up to 100. The actual composition is taken from the latest
completed decision cycle: the allocation of the lines decided keep or improve
is split by the portfolio mode of their components, and a portfolio is flagged
as off its composition target when the largest gap between the target and the
actual share is above the tolerance. A review interval gives the periodic
review of the decisions a schedule: the next review date is the date of the
latest completed cycle plus the interval, and the Review Due filter lists the
open portfolios whose review has come. A decision cycle of the review type can
then be started from the latest decisions with the Load Previous Decisions
button, which copies the decisions, the amounts, the reasons and the scores of
the components that are still alive and leaves the earlier cycle untouched, so
that only the changes of the rebalancing have to be entered.

This module does not depend on the strategic management modules. The link to
strategy plans is provided by a separate glue module.


Work Instruction
================

Portfolio
---------

* `Create Portfolio <docs/portfolio/01-create.html>`_
* `Confirm Portfolio <docs/portfolio/04-confirm.html>`_
* `Approve Portfolio <docs/portfolio/05-approve.html>`_
* `Reject Portfolio <docs/portfolio/06-reject.html>`_
* `Finish Portfolio <docs/portfolio/09-finish.html>`_
* `Cancel Portfolio <docs/portfolio/10-cancel.html>`_
* `Restart Portfolio <docs/portfolio/12-restart.html>`_
* `Reset Document Number <docs/portfolio/13-reset-number.html>`_
* `Restart Approval Process <docs/portfolio/14-restart-approval.html>`_
* `Reload Template Policy <docs/portfolio/15-reload-policy-template.html>`_
* `Copy Run Components <docs/portfolio/16-copy-run-component.html>`_
* `Set Scoring Criteria <docs/portfolio/17-set-scoring-criteria.html>`_
* `Set Composition Target <docs/portfolio/18-set-composition-target.html>`_

Portfolio Decision Cycle
------------------------

* `Create Decision Cycle <docs/portfolio_cycle/01-create.html>`_
* `Load Candidates into Decision Cycle <docs/portfolio_cycle/03-load-candidates.html>`_
* `Confirm Decision Cycle <docs/portfolio_cycle/04-confirm.html>`_
* `Approve Decision Cycle <docs/portfolio_cycle/05-approve.html>`_
* `Reject Decision Cycle <docs/portfolio_cycle/06-reject.html>`_
* `Cancel Decision Cycle <docs/portfolio_cycle/10-cancel.html>`_
* `Restart Decision Cycle <docs/portfolio_cycle/12-restart.html>`_
* `Reset Document Number <docs/portfolio_cycle/13-reset-number.html>`_
* `Restart Approval Process <docs/portfolio_cycle/14-restart-approval.html>`_
* `Reload Template Policy <docs/portfolio_cycle/15-reload-policy-template.html>`_
* `Score Components <docs/portfolio_cycle/16-score-components.html>`_
* `Load Previous Decisions into Review Cycle <docs/portfolio_cycle/17-load-previous-decisions.html>`_

Portfolio Component
-------------------

* `Create Portfolio Component <docs/portfolio_component/01-create.html>`_
* `Edit Portfolio Component <docs/portfolio_component/02-edit.html>`_
* `Confirm Portfolio Component <docs/portfolio_component/04-confirm.html>`_
* `Approve Portfolio Component <docs/portfolio_component/05-approve.html>`_
* `Reject Portfolio Component <docs/portfolio_component/06-reject.html>`_
* `Start Portfolio Component <docs/portfolio_component/07-start.html>`_
* `Finish Portfolio Component <docs/portfolio_component/09-finish.html>`_
* `Cancel Portfolio Component <docs/portfolio_component/10-cancel.html>`_
* `Terminate Portfolio Component <docs/portfolio_component/11-terminate.html>`_
* `Restart Portfolio Component <docs/portfolio_component/12-restart.html>`_
* `Reset Document Number <docs/portfolio_component/13-reset-number.html>`_
* `Restart Approval Process <docs/portfolio_component/14-restart-approval.html>`_
* `Reload Template Policy <docs/portfolio_component/15-reload-policy-template.html>`_


Installation
============

To install this module, you need to:

1.  Clone the branch 14.0 of the repository https://github.com/open-synergy/ssi-portfolio-management
2.  Add the path to this repository in your configuration (addons-path)
3.  Update the module list (Must be on developer mode)
4.  Go to menu *Apps -> Apps -> Main Apps*
5.  Search For *Portfolio Management*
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

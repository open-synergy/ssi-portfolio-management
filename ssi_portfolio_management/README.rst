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

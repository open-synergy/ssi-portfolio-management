.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

===========================================
Portfolio Management + Operating Unit
===========================================

Glue module between ``ssi_portfolio_management`` and the operating unit
mixin. A portfolio and a portfolio component each belong to one operating
unit. The operating unit of a portfolio defaults to the one of the user, and a
component takes the operating unit of its portfolio: when it is created, when
another portfolio is selected on its form, and when a Run component is copied
into the next portfolio. When both the component and its portfolio have an
operating unit, the two must be the same. A sub-portfolio can belong to another
operating unit than its parent portfolio, because the scope of an organization
can cross operating units.

Each model gets a data ownership group, *Operating Unit*, with a record rule:
a user of the group only sees the portfolios and the components of the
operating units the user is assigned to. The *Company* group of the base module
implies it, so the wider scopes keep their view. The decision cycles are not
restricted by operating unit and stay visible according to the company rules of
the base module.

The module is installed on demand and does not change the lifecycle of the
portfolio, which stays with ``ssi_portfolio_management``.


Work Instruction
================

* `Create Portfolio <docs/portfolio/01-create.html>`_
* `Copy Run Components <docs/portfolio/16-copy-run-component.html>`_
* `Create Portfolio Component <docs/portfolio_component/01-create.html>`_


Installation
============

To install this module, you need to:

1.  Clone the branch 14.0 of the repository https://github.com/open-synergy/ssi-portfolio-management
2.  Add the path to this repository in your configuration (addons-path)
3.  Update the module list (Must be on developer mode)
4.  Go to menu *Apps -> Apps -> Main Apps*
5.  Search For *Portfolio Management + Operating Unit*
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

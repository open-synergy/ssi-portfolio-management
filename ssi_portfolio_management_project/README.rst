.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

==================================================
Portfolio Management + Project Integration
==================================================

Glue module between ``ssi_portfolio_management`` and the core ``project``
application. A portfolio component whose work type is a project or a program is
carried out through projects, and this module links the two. A project can be
linked to one portfolio component of its own company that is neither cancelled
nor terminated. The component shows the number of its projects in a smart button
that opens them, and a component that is on progress and has no project yet gets a
Create Project button: it creates a project named after the component, in the
company of the component and linked to it, then opens the project form.

The module is installed on demand and does not change the progress method of the
component, which stays with ``ssi_portfolio_management``.


Work Instruction
================

* `Create Project <docs/portfolio_component/17-create-project.html>`_


Installation
============

To install this module, you need to:

1.  Clone the branch 14.0 of the repository https://github.com/open-synergy/ssi-portfolio-management
2.  Add the path to this repository in your configuration (addons-path)
3.  Update the module list (Must be on developer mode)
4.  Go to menu *Apps -> Apps -> Main Apps*
5.  Search For *Portfolio Management + Project Integration*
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

Combined example
================

.. autofigure:: badge.svg
   :alt: Status badge
   :margin: 3px

.. tbl:tbl:: Deployment
   :columns: 1

   .. tbl:row::
      :id: CHECK

      .. tbl:col:: Release check

See :tbl:row:`CHECK`.

.. test:case:: Deployment checks
   :id: DEPLOY

   .. test:action:: Deploy the build.

      .. test:reaction:: The service starts.

.. gherkinfile:: external.feature

.. gherkin:feature::
   :filename: login

   Feature: Login

   Scenario: Successful login
       Given a user exists
       When the user signs in
       Then the dashboard opens

.. gherkin:feature::
   :filename: login

   Feature: Account access

   Scenario: Successful login
       Given a registered user
       When the user signs in
       Then the dashboard opens

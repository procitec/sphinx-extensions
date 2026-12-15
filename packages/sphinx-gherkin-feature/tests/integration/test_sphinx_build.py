RST = """Example
=======

.. gherkin:feature::
   :filename: login

   Feature: Login

   Scenario: Successful login
       Given a user exists
       When the user signs in
       Then the dashboard opens
"""


def test_sphinx_build_writes_feature_file(sphinx_build):
    result = sphinx_build(
        rst=RST,
        extensions=["sphinx_gherkin_feature"],
        config={"gherkin_feature_write_file": True, "gherkin_feature_output_dir": "features"},
    )
    generated_text = result.read_text("features/login.feature")
    assert generated_text.startswith("Feature: Login")
    assert generated_text.endswith("\n")


def test_sphinx_build_lints_feature_with_added_final_newline(sphinx_build):
    sphinx_build(rst=RST.rstrip(), extensions=["sphinx_gherkin_feature"], config={"gherkin_feature_lint": True})

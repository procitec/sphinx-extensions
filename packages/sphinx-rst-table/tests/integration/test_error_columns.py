import pytest
from sphinx.errors import ExtensionError


def test_doc_error_columns(sphinx_build):
    with pytest.raises(ExtensionError, match="could not determine number of columns from header or widths options"):
        sphinx_build("error-columns")

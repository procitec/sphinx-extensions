import pytest
from sphinx.errors import ExtensionError
from sphinx.util import logging

logger = logging.getLogger(__name__)


@pytest.mark.parametrize("test_app", [{"buildername": "html", "srcdir": "doc_test/doc_error_columns"}], indirect=True)
def test_doc_error_columns(test_app):
    with pytest.raises(ExtensionError, match="could not determine number of columns from header or widths options"):
        test_app.build()

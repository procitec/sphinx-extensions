import sys
from pathlib import Path

import pytest
from sphinx.util import logging

logger = logging.getLogger(__name__)


@pytest.mark.parametrize(
    "test_app",
    [{"buildername": "html", "srcdir": "doc_test/doc_role_file_filter", "warnings": sys.stderr}],
    indirect=True,
)
def test_doc_role_file_filter(test_app):
    app = test_app
    app.build()
    html = Path(app.outdir, "index.html").read_text(encoding="utf-8")

    warning = app._warning
    warnings = warning.getvalue()

    assert "ERROR" not in warnings
    assert html.count("example.wav") == 1
    assert html.count("example.zvd") == 2

    assert html.count('<li class="test-filelist-item">example.zvd</li>') == 1
    assert html.count('<li class="test-filelist-item">example.wav</li>') == 0

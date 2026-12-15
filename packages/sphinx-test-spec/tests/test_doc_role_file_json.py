import json
import sys
from pathlib import Path

import pytest
from sphinx.util import logging

logger = logging.getLogger(__name__)


@pytest.mark.parametrize(
    "test_app",
    [{"buildername": "html", "srcdir": "doc_test/doc_role_file_json", "warnings": sys.stderr}],
    indirect=True,
)
def test_doc_role_file_json(test_app):
    app = test_app
    app.build()
    html = Path(app.outdir, "index.html").read_text(encoding="utf-8")
    json_content = json.loads(Path(app.outdir, "testspec-resources.json").read_text(encoding="utf-8"))
    assert not Path(app.outdir, "testspec.json").exists()

    warning = app._warning
    warnings = warning.getvalue()

    assert "ERROR" not in warnings
    assert html.count("signal.wav") == 2
    assert html.count("test1.wav") == 2
    assert html.count("test2.snd") == 2
    assert html.count('<li class="test-filelist-item">signal.wav</li>') == 1
    assert html.count('<li class="test-filelist-item">signals/test1.wav</li>') == 1
    assert html.count('<li class="test-filelist-item">/a/b/c/filein/test2.snd</li>') == 1

    assert len(json_content["files"].keys()) == 3
    assert json_content["document"] == "index"
    assert sorted(json_content["files"].keys()) == ["/a/b/c/filein/test2.snd", "signal.wav", "signals/test1.wav"]
    for f in json_content["files"]:
        assert "suffix" in json_content["files"][f]
        assert "path" in json_content["files"][f]
        assert "name" in json_content["files"][f]

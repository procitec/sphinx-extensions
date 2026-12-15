import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize(("keyword", "code"), [("*", 0), ("And", 1)])
def test_exit_status(tmp_path, keyword, code):
    sample = Path(__file__).parents[1] / "roots/test-and-used/and.feature"
    feature = tmp_path / "sample.feature"
    feature.write_text(
        sample.read_text(encoding="utf-8").replace("And A second", keyword + " A second"), encoding="utf-8"
    )
    run = subprocess.run(
        [Path(sys.executable).with_name("gherkin-lint" + Path(sys.executable).suffix), "--indent-size", "2", feature],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert run.returncode == code, run.stderr
    assert ("AND_KEYWORD_ERROR" in run.stdout + run.stderr) == bool(code)

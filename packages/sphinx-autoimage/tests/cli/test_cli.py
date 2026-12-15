import subprocess
import sys


def test_html_build(tmp_path):
    (tmp_path / "conf.py").write_text('extensions=["sphinx_autoimage"]', encoding="utf-8")
    (tmp_path / "icon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/>', encoding="utf-8"
    )
    (tmp_path / "index.rst").write_text(".. autofigure:: icon.svg\n   :margin: 7px\n", encoding="utf-8")
    out = tmp_path / "_build"
    subprocess.run([sys.executable, "-m", "sphinx", "-W", "-q", "-b", "html", tmp_path, out], cwd=tmp_path, check=True)
    assert "7px" in (out / "index.html").read_text(encoding="utf-8")

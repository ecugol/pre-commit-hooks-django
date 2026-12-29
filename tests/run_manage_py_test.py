import os
import subprocess

SCRIPT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "hooks",
    "run_manage_py.sh",
)

MANAGE = "import sys\nprint('ran', sys.argv[0], ' '.join(sys.argv[1:]))\n"


def write_manage(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(MANAGE)


def run(cwd):
    return subprocess.run(
        ["sh", SCRIPT, "migrate", "--check"],
        cwd=str(cwd),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
    )


def test_prefers_root_manage_py_over_virtualenv_copy(tmp_path):
    write_manage(tmp_path / "manage.py")
    write_manage(tmp_path / "venv" / "lib" / "site-packages" / "manage.py")
    result = run(tmp_path)
    assert result.returncode == 0, result.stderr
    assert result.stdout.split() == ["ran", "./manage.py", "migrate", "--check"]


def test_uses_single_manage_py_in_subdirectory(tmp_path):
    write_manage(tmp_path / "project" / "manage.py")
    result = run(tmp_path)
    assert result.returncode == 0, result.stderr
    assert result.stdout.split() == [
        "ran",
        "./project/manage.py",
        "migrate",
        "--check",
    ]


def test_fails_when_multiple_manage_py_and_none_at_root(tmp_path):
    write_manage(tmp_path / "project" / "manage.py")
    write_manage(tmp_path / "venv" / "lib" / "manage.py")
    result = run(tmp_path)
    assert result.returncode == 1
    assert "Multiple manage.py" in result.stderr


def test_fails_when_manage_py_missing(tmp_path):
    result = run(tmp_path)
    assert result.returncode == 1
    assert "not found" in result.stderr

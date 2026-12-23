"""Sync through acquaint's real ``push`` to a local remote. No network, no GitHub.

``gh`` is a script that says every repository is private, and the GitHub URL reaches a
local bare repository through ``url.<bare>.insteadOf`` in an isolated git config.
"""

import os
import shutil
import subprocess
import sys

import pytest

pytest.importorskip("acquaint")

from ideadump import add
from ideadump.sync import sync, sync_init

pytestmark = pytest.mark.skipif(
    shutil.which("git") is None or sys.platform == "win32", reason="needs git and sh"
)
REPO = "example/ideas"
URL = f"git@github.com:{REPO}.git"
NOW = "2026-11-14T10:00:00+01:00"


def _git(*args, cwd=None):
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done.stdout


@pytest.fixture
def remote(tmp_path, monkeypatch):
    bare = tmp_path / "remote.git"
    config = tmp_path / "gitconfig"
    config.write_text(f'[url "{bare.as_posix()}"]\n\tinsteadOf = {URL}\n')
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "ideadump tests")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "tests" + "@" + "example.org")
    bindir = tmp_path / "bin"
    bindir.mkdir()
    gh = bindir / "gh"
    gh.write_text(f'#!/bin/sh\ncase "$*" in *sshUrl*) echo {URL};; *) echo PRIVATE;; esac\n')
    gh.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bindir}{os.pathsep}{os.environ['PATH']}")
    _git("init", "-q", "--bare", str(bare))
    return bare


def _pushed_ideas(bare):
    branch = _git("for-each-ref", "--format=%(refname:short)", "refs/heads", cwd=bare).strip()
    files = _git("ls-tree", "-r", "--name-only", branch, cwd=bare).splitlines()
    return [f for f in files if f.endswith("idea.json")]


def test_ideas_are_pushed_with_a_message_that_does_not_name_them(tmp_path, remote):
    root = tmp_path / "ideas"
    add("an idea from before", title="Before", data_dir=root, now=NOW)
    sync_init(REPO, data_dir=root)
    assert len(_pushed_ideas(remote)) == 1

    add("an idea about sync", title="Sync", data_dir=root, now=NOW)
    add("another idea", title="Other", data_dir=root, now=NOW)
    assert sync(data_dir=root)["synced"] is True
    assert len(_pushed_ideas(remote)) == 3

    add("one more", title="More", data_dir=root, now=NOW)
    assert sync(data_dir=root, message="mine")["synced"] is True
    assert len(_pushed_ideas(remote)) == 4
    assert _git("status", "--porcelain", cwd=root) == ""

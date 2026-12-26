"""One writer at a time: a lock lasts exactly as long as the writer that holds it."""

import os
import subprocess
import sys
import threading
import time

import pytest

from ideadump import IdeadumpError
from ideadump.store import writing

LOCK = ".ideadump.lock"
HOLD = """
import sys, time
from ideadump.store import writing
with writing(data_dir_=sys.argv[1]):
    print("held", flush=True)
    time.sleep(60)
"""


def test_a_writer_that_takes_long_keeps_its_lock(tmp_path):
    with writing(data_dir_=tmp_path):
        an_hour_ago = time.time() - 3600
        os.utime(tmp_path / LOCK, (an_hour_ago, an_hour_ago))
        with pytest.raises(IdeadumpError, match="another ideadump is writing"):
            with writing(data_dir_=tmp_path, timeout=0.2):
                pass
        assert (tmp_path / LOCK).exists()
    assert not (tmp_path / LOCK).exists()


def test_a_lock_file_that_nobody_holds_does_not_block(tmp_path):
    (tmp_path / LOCK).write_text("12345")
    with writing(data_dir_=tmp_path, timeout=0.2) as files:
        files["a.txt"] = "a"
    assert not (tmp_path / LOCK).exists()


def test_the_lock_of_a_killed_writer_ends_with_it(tmp_path):
    holder = subprocess.Popen(
        [sys.executable, "-c", HOLD, str(tmp_path)], stdout=subprocess.PIPE, text=True
    )
    try:
        assert holder.stdout.readline().strip() == "held"
        with pytest.raises(IdeadumpError):
            with writing(data_dir_=tmp_path, timeout=0.2):
                pass
    finally:
        holder.kill()
        holder.wait(timeout=30)
        holder.stdout.close()
    with writing(data_dir_=tmp_path, timeout=5):
        pass


def test_many_writers_take_turns(tmp_path):
    counter = tmp_path / "count.txt"
    counter.write_text("0")
    errors = []

    def count():
        try:
            for _ in range(5):
                with writing(data_dir_=tmp_path):
                    n = int(counter.read_text())
                    time.sleep(0.001)
                    counter.write_text(str(n + 1))
        except Exception as error:
            errors.append(error)

    threads = [threading.Thread(target=count) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert errors == []
    assert counter.read_text() == "40"


def test_the_lock_is_given_back_when_the_write_fails(tmp_path):
    with pytest.raises(RuntimeError):
        with writing(data_dir_=tmp_path):
            raise RuntimeError("no")
    with writing(data_dir_=tmp_path, timeout=0.2):
        pass


@pytest.mark.parametrize("next_writer_made_a_new_one", [False, True])
def test_a_lock_on_a_file_that_was_removed_does_not_count(
    tmp_path, monkeypatch, next_writer_made_a_new_one
):
    fcntl = pytest.importorskip("fcntl")
    flock, path, locked = fcntl.flock, tmp_path / LOCK, []

    def flock_after_a_removal(fd, how):
        if not locked:
            path.unlink()
            if next_writer_made_a_new_one:
                path.write_text("")
        locked.append(fd)
        flock(fd, how)

    monkeypatch.setattr(fcntl, "flock", flock_after_a_removal)
    with writing(data_dir_=tmp_path, timeout=5):
        assert len(locked) == 2
        assert path.exists()


@pytest.mark.skipif(os.name == "nt", reason="the file is removed after the lock there")
def test_the_lock_is_given_back_when_its_file_cannot_be_removed(tmp_path, monkeypatch):
    def refuse(self, missing_ok=False):
        raise PermissionError(1, "no", str(self))

    with monkeypatch.context() as patched:
        patched.setattr("pathlib.Path.unlink", refuse)
        with pytest.raises(PermissionError):
            with writing(data_dir_=tmp_path):
                pass
    with writing(data_dir_=tmp_path, timeout=0.2):
        pass

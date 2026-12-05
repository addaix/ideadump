"""The router (addaix/ideadump#1): a caller of ``find`` with three seams, no host imported."""

import sys

import pytest

from ideadump import Activity, FileListSource, add, route
from ideadump.route import ListSource, append_to_file

NOW = "2026-11-14T10:00:00+01:00"


@pytest.fixture
def files():
    store = {}
    add("Offline speech to text on the phone", title="Speech", files=store, now=NOW)
    add("A recipe app for sourdough bread", title="Bread", files=store, now=NOW)
    return store


def test_a_related_activity_becomes_a_candidate_for_judgement(files):
    out = route(ListSource([Activity("offline speech recognition on phones", ref="a")]), files=files)
    (candidate,) = out["candidates"]
    assert candidate.needs_judgement and candidate.hits[0]["title"] == "Speech"
    assert "read, then decide" in out["text"]


def test_one_shared_word_is_not_enough_by_default_but_accept_is_a_seam(files):
    source = ListSource([Activity("a new phone launched today", ref="a")])
    assert route(source, files=files)["candidates"] == []
    loose = route(source, files=files, accept=lambda hit: True)
    assert [h["title"] for h in loose["candidates"][0].hits] == ["Speech"]


def test_unrelated_and_blank_activity_gives_nothing(files):
    source = ListSource([Activity("   ", ref="blank"), Activity("quarterly tax filing", ref="tax")])
    out = route(source, files=files)
    assert out["candidates"] == [] and out["text"] == "no related ideas"


def test_the_sink_gets_candidates_only_when_there_are_some(files):
    got = []
    route(ListSource([Activity("tax", ref="t")]), files=files, sink=got.append)
    assert got == []
    route(ListSource([Activity("offline speech to text", ref="a")]), files=files, sink=got.append)
    assert len(got) == 1 and got[0][0].activity.ref == "a"


def test_seen_stops_a_repeat_and_a_failed_sink_is_retried(files):
    source = ListSource([Activity("offline speech to text", ref="a")])
    seen = set()

    def broken(_):
        raise RuntimeError("down")

    with pytest.raises(RuntimeError):
        route(source, files=files, sink=broken, seen=seen)
    assert seen == set()
    assert route(source, files=files, seen=seen)["candidates"]
    assert route(source, files=files, seen=seen)["candidates"] == []


def test_since_filters_the_source(files):
    source = ListSource(
        [Activity("offline speech to text", ref="old", at="2026-01-01"), Activity("offline speech to text", ref="new", at="2026-12-01")]
    )
    refs = [c.activity.ref for c in route(source, files=files, since="2026-06-01")["candidates"]]
    assert refs == ["new"]


def test_file_list_adapter_and_file_sink(files, tmp_path):
    page = tmp_path / "ledger.md"
    page.write_text("Worked on offline speech recognition today.")
    out_file = tmp_path / "out" / "notices.md"
    out = route(FileListSource([page]), files=files, sink=append_to_file(out_file))
    assert out["candidates"][0].activity.ref == str(page)
    assert "[" in out_file.read_text() and "Speech" in out_file.read_text()
    with pytest.raises(Exception, match="cannot read"):
        list(FileListSource([tmp_path / "missing.md"]).activity())


def test_importing_the_router_pulls_no_host():
    assert not any(name.split(".")[0] in {"crowsnest", "acquaint", "openloops"} for name in sys.modules)

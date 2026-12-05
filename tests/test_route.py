"""The router (addaix/ideadump#1): a caller of ``find`` with three seams, no host imported."""

import subprocess
import sys

import pytest

from ideadump import IdeadumpError, Activity, FileListSource, add, route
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
    assert route(source, files=files, seen=seen, sink=lambda c: None)["candidates"]
    assert route(source, files=files, seen=seen, sink=lambda c: None)["candidates"] == []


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
    assert "possibly related ideas" in out_file.read_text() and "Speech [" in out_file.read_text()
    with pytest.raises(IdeadumpError, match="cannot read"):
        list(FileListSource([tmp_path / "missing.md"]).activity())


def test_importing_the_router_pulls_no_host():
    code = "import sys, ideadump.route; bad = {m.split('.')[0] for m in sys.modules} & {'crowsnest', 'openloops'}; sys.exit(bool(bad))"
    assert subprocess.run([sys.executable, "-c", code]).returncode == 0


def test_a_run_does_not_starve_ideas_beyond_the_first_limit(files):
    for n in range(5):
        add(f"Offline speech to text variant {n}", files=files, now=NOW)
    source = ListSource([Activity("offline speech to text", ref="a")])
    seen = set()
    got = []
    for _ in range(3):
        out = route(source, files=files, limit=2, seen=seen, sink=lambda c: None)
        got += [h["id"] for c in out["candidates"] for h in c.hits]
    assert len(got) == len(set(got)) == 6  # the 6 matching ideas, two per run, none repeated


def test_a_page_that_has_grown_is_routed_again_for_the_same_idea(files):
    seen = set()
    first = ListSource([Activity("offline speech to text", ref="ledger")])
    grown = ListSource([Activity("offline speech to text, and today more speech work", ref="ledger")])
    assert route(first, files=files, seen=seen, sink=lambda c: None)["candidates"]
    assert route(first, files=files, seen=seen, sink=lambda c: None)["candidates"] == []
    assert route(grown, files=files, seen=seen, sink=lambda c: None)["candidates"]


def test_nothing_is_marked_seen_without_a_sink(files):
    seen = set()
    source = ListSource([Activity("offline speech to text", ref="a")])
    route(source, files=files, seen=seen)
    assert seen == set()


def test_since_compares_instants_not_strings_and_undated_activity_is_kept(files):
    source = ListSource(
        [
            Activity("offline speech to text", ref="utc", at="2026-12-01T09:30:00+00:00"),
            Activity("offline speech to text", ref="undated"),
            Activity("offline speech to text", ref="older", at="2026-12-01T08:30:00+00:00"),
        ]
    )
    refs = [c.activity.ref for c in route(source, files=files, since="2026-12-01T09:00:00+00:00")["candidates"]]
    assert refs == ["utc", "undated"]
    later = route(source, files=files, since="2026-12-01T10:00:00+01:00")["candidates"]  # 09:00 UTC
    assert [c.activity.ref for c in later] == ["utc", "undated"]
    with pytest.raises(IdeadumpError, match="ISO 8601"):
        route(source, files=files, since="yesterday")


def test_find_arguments_route_owns_are_refused(files):
    with pytest.raises(IdeadumpError, match="query"):
        route(ListSource([]), files=files, query="x")


def test_a_non_lexical_score_is_not_thrown_away_by_the_shared_words_default(files):
    source = ListSource([Activity("completely different words", ref="a")])
    out = route(source, files=files, score=lambda q, docs: [1.0 for _ in docs])
    assert len(out["candidates"][0].hits) == 2
    assert "meaning only" in out["text"]

"""Route ideas to relevant work as it happens: a caller of :func:`ideadump.find`.

A router asks, of each piece of recent activity (a session ledger, an issue, a commit
log), "does this touch one of my ideas?". It is three seams around ``find``, so the
package stays free of any host (no fleet, no session tool is imported here):

* **what is happening**: an :class:`ActivitySource`, supplied by the host. One adapter
  ships, :class:`FileListSource`, for pages of text on disk.
* **is it worth a look**: ``accept``, a predicate on one hit. The default asks for two
  shared words, because the lexical score alone is too weak to act on.
* **where the notice goes**: ``sink``, called with the :class:`Candidate` list.

The router never decides that an idea is relevant. It returns *candidates for an agent
to read* (every result says so), and a sink should deliver them to a reader that
judges, never interrupt a person on a score. Nothing is sent unless a sink is given.

>>> from ideadump import add
>>> files = {}
>>> _ = add("Offline speech to text on the phone", files=files)
>>> source = ListSource([Activity("working on offline speech recognition for phones", ref="ledger:a")])
>>> out = route(source, files=files)
>>> [(c.activity.ref, c.hits[0]["terms"]) for c in out["candidates"]]
[('ledger:a', ['offline', 'phone', 'speech'])]
"""

from __future__ import annotations

import datetime as _dt
import hashlib
from collections.abc import Callable, Iterable, MutableSet, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from ideadump.base import IdeadumpError
from ideadump.tools import find

__all__ = [
    "Activity",
    "ActivitySource",
    "Candidate",
    "FileListSource",
    "ListSource",
    "append_to_file",
    "shares_enough_words",
    "route",
]

#: Shared words a hit needs by default: one shared word is chance, two is a lead.
MIN_SHARED_WORDS = 2

#: Hits asked of ``find`` per activity, before ``accept`` and ``seen`` thin them to ``limit``.
_ASK = 200


@dataclass(frozen=True)
class Activity:
    """One piece of "what is happening": its text, where it came from, and when."""

    text: str
    ref: str = ""
    at: str | None = None  # ISO 8601 (no zone means UTC); used only to honour ``since``


class ActivitySource(Protocol):
    """What a host provides: recent activity, optionally only newer than ``since``."""

    def activity(self, *, since: str | None = None) -> Iterable[Activity]: ...


def _utc(when: str) -> _dt.datetime:
    """An ISO 8601 time as an aware datetime (a time without a zone is UTC)."""
    try:
        moment = _dt.datetime.fromisoformat(when)
    except ValueError as error:
        raise IdeadumpError(f"not an ISO 8601 time: {when!r}") from error
    return moment if moment.tzinfo else moment.replace(tzinfo=_dt.timezone.utc)


def _newer(at: str | None, since: str | None) -> bool:
    """Whether an activity at ``at`` is not older than ``since``; undated ones always are."""
    return since is None or at is None or _utc(at) >= _utc(since)


@dataclass
class ListSource:
    """A source over activity already in memory (also the simplest test double)."""

    items: Sequence[Activity]

    def activity(self, *, since: str | None = None) -> Iterable[Activity]:
        return [a for a in self.items if _newer(a.at, since)]


@dataclass
class FileListSource:
    """Each text file in ``paths`` is one activity: ref is the path, ``at`` its mtime."""

    paths: Sequence[str | Path]

    def activity(self, *, since: str | None = None) -> Iterable[Activity]:
        for path in map(Path, self.paths):
            path = path.expanduser()
            try:
                text = path.read_text(encoding="utf-8")
                at = _dt.datetime.fromtimestamp(
                    path.stat().st_mtime, _dt.timezone.utc
                ).isoformat()
            except OSError as error:
                raise IdeadumpError(
                    f"cannot read {path}: {error.strerror or error}"
                ) from error
            if _newer(at, since):
                yield Activity(text, ref=str(path), at=at)


@dataclass
class Candidate:
    """An activity and the ideas that might relate to it: for a reader to judge."""

    activity: Activity
    hits: list[dict] = field(default_factory=list)
    needs_judgement: bool = (
        True  # always: a lexical or embedding score is not a verdict
    )

    def render(self) -> str:
        lines = [
            f"- {self.activity.ref or '(activity)'}: possibly related ideas (read, then decide)"
        ]
        for h in self.hits:
            shared = ", ".join(h["terms"]) or "meaning only"
            lines.append(
                f"  - {h.get('title', h['id'])} [{h['id']}] score {h['score']}; shares: {shared}"
            )
        return "\n".join(lines)


def shares_enough_words(hit: dict, *, minimum: int = MIN_SHARED_WORDS) -> bool:
    """The default ``accept``: the hit shares at least ``minimum`` words with the activity."""
    return len(hit.get("terms", ())) >= minimum


def append_to_file(path: str | Path) -> Callable[[Sequence[Candidate]], None]:
    """A sink that appends the rendered candidates to a Markdown file, for an agent to read."""

    def sink(candidates: Sequence[Candidate]) -> None:
        target = Path(path).expanduser()
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("a", encoding="utf-8") as f:
            f.write("\n".join(c.render() for c in candidates) + "\n")

    return sink


def route(
    source: ActivitySource,
    *,
    since: str | None = None,
    accept: Callable[[dict], bool] | None = None,
    limit: int = 3,
    sink: Callable[[Sequence[Candidate]], Any] | None = None,
    seen: MutableSet[tuple[str, str]] | None = None,
    **find_kwargs,
) -> dict:
    """Candidates among the ideas for each activity of ``source``; nothing is sent without a ``sink``.

    ``accept`` filters each hit of :func:`ideadump.find`; by default a hit must share
    two words with the activity, unless a ``score``/``scorer`` other than the lexical
    one is given (its hits may share none), when every hit with a positive score is
    kept. At most ``limit`` hits are kept per activity, after ``accept`` and ``seen``.
    ``seen``, a set the caller keeps, holds ``(activity ref, text digest, idea id)``
    triples already delivered through a ``sink``: a repeated run does not repeat
    itself, and a page that has changed is routed again. Activities with no ``ref``
    are never deduplicated. ``find_kwargs`` (``files``, ``data_dir``, ``scorer``,
    ``score``) go to ``find``. Returns ``{"candidates", "text"}``.
    """
    clash = {"query", "file", "limit"} & find_kwargs.keys()
    if clash:
        raise IdeadumpError(
            f"route sets {sorted(clash)} itself; pass only files, data_dir, scorer, score"
        )
    if accept is None:
        lexical = find_kwargs.get("score") is None and find_kwargs.get("scorer") in (
            None,
            "bm25",
        )
        accept = shares_enough_words if lexical else (lambda hit: True)
    candidates = []
    delivered = []
    for activity in source.activity(since=since):
        if not activity.text.strip():
            continue
        digest = hashlib.sha1(activity.text.encode("utf-8")).hexdigest()[:12]
        hits = find(activity.text, limit=_ASK, **find_kwargs)["hits"]
        hits = [h for h in hits if accept(h)]
        if seen is not None and activity.ref:
            hits = [h for h in hits if (activity.ref, digest, h["id"]) not in seen]
        hits = hits[:limit]
        if not hits:
            continue
        candidates.append(Candidate(activity, hits))
        if activity.ref:
            delivered += [(activity.ref, digest, h["id"]) for h in hits]
    if candidates and sink is not None:
        sink(candidates)
        if (
            seen is not None
        ):  # only once the sink took them, so a failed delivery is retried
            seen.update(delivered)
    text = "\n".join(c.render() for c in candidates) or "no related ideas"
    return {"candidates": candidates, "text": text}

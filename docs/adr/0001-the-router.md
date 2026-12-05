# 1. The router is a caller of `find`, with three seams

Status: accepted (decided as recommended). Issue: addaix/ideadump#1.

## Context

`find(query, *, file=..., score=...)` already ranks ideas against any page of text. Pushing ideas to relevant work "as it happens" needs three things `find` does not have: a source of what is happening, a judgement of what is worth a look, and a place to send the notice. The package is public and used outside the owner's fleet, so none of it may import a host.

## Decision

A new module `ideadump.route` with one function, `route(source, *, since, accept, limit, sink, seen, **find_kwargs)`. It calls `find` for each activity and changes nothing in `find`.

- **What is happening**: a `Protocol`, `ActivitySource.activity(since=) -> Iterable[Activity]`. Shipped adapters: `FileListSource` (pages of text on disk) and `ListSource` (in memory). A host writes its own adapter in its own repository; this one holds none.
- **Threshold and judgement**: `accept`, a predicate on one hit, defaulting to "shares at least two words" (a lexical score alone is chance); with a non-lexical scorer, whose hits may share no words, every positive hit is kept. Whatever passes is returned as a `Candidate` with `needs_judgement=True` and rendered as "read, then decide". The router never concludes that an idea is relevant and never interrupts on a score.
- **Where the notice goes**: `sink`, a callable on the candidate list. None by default: `route` returns the candidates and sends nothing. `append_to_file` is the one shipped sink, so a reading agent can pick the notices up from a file. A sink should deliver to a reader that judges, not to a person.
- **Repeats**: `seen`, a set the caller keeps of `(activity ref, digest of its text, idea id)` triples, updated only after a sink took them, so a failed delivery is retried and a ledger that has grown is routed again.

## Not decided here

No command-line verb or skill text: the router has no consumer beyond a host's adapter yet, and a surface is added when one asks. The default `accept` suits the lexical scorer; with the `semantic` scorer a hit may share no words, and the caller passes its own `accept`. A persistent `seen` (a file) is left to the host.

## Consequences

Adding a host is one adapter in the host's repository plus a sink. Changing the threshold or the destination touches no caller of `route`.

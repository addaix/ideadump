> built 2026-12-26 03:21 UTC from 6d1fb5a (main) · ideadump 0.0.8. Details: build_info.json

# index.html.md

# ideadump

A place to dump ideas: capture them in your own words, research them a little, index and relate them, and find them again.

```bash
pip install ideadump
```

You tell an agent an idea in passing; it runs one command to keep it, verbatim, and a light research pass to see what it is called, what already exists and whether it is promising. Later you ask what ideas you have about something, or whether anything you have been working on relates to them.

```bash
ideadump add "a place to dump ideas, and do a bit of research on them" --title "Idea dump" --tags "tools, notes" --source my-session
ideadump note idea-dump --file light-research.md --depth light     # attach research notes
ideadump find "note taking research"                                # ranked, with the shared words
ideadump find --file recent-work.md                                 # which ideas relate to this page of recent work?
ideadump ls --status promising
ideadump show idea-dump
```

Research is done by the agent with whatever search tools it has, so it sends queries (generic terms, not your notes) to outside services; the ideas themselves stay in your store.

The primary user is an agent: the package ships a skill, `ideadump`, that tells it when and how to use these verbs (capture, light and deep research, linking, the “is my recent work related to my ideas” pass). See [Agent skill]().

## Where ideas live

Ideas are kept in a [dol](https://github.com/i2mint/dol) store, a `MutableMapping` of path to text. By default it is a local folder, `~/.local/share/ideadump` (or `$IDEADUMP_DATA_DIR`). Each idea is a folder:

```default
README.md                         # the index: newest first, then by tag (generated)
ideas/2026-11-14-idea-dump/
    idea.json                     # the record: words (verbatim), title, summary, tags, status, research, links
    README.md                     # the idea's page (generated)
    research/2026-11-14-light.md  # research notes, never overwritten
```

The pages are generated from the records on every write, so the folder reads well in a file browser or on GitHub.

### Syncing to a private git repository

```bash
pip install 'ideadump[git]'
ideadump sync-init you/my-ideas     # creates the repository PRIVATE if missing, and makes the data folder its checkout
ideadump sync                              # pull, commit everything, push
ideadump sync-status
```

The git work is [acquaint](https://github.com/thorwhalen/acquaint)’s guarded sync: it refuses a repository that is not private, and a pre-push hook re-checks the remote and its visibility on every push. `sync-init` adopts an existing ideas folder (and refuses one that is a checkout of another repository); on a second machine, clone the repository into the data folder first. Generated pages are marked in `.gitattributes` so they never conflict: `sync` rebuilds them from the merged records after each rebase. A private repository is access control, not encryption.

## Routing ideas to work as it happens

`ideadump.route` asks of each piece of recent activity (a ledger, an issue list, a commit log) whether it touches an idea, and returns *candidates for an agent to read*, never a verdict. The activity comes from an `ActivitySource` you provide (`FileListSource` reads pages of text from disk), the threshold is the `accept` predicate (two shared words by default), and the notice goes to a `sink` you give (`append_to_file` writes a Markdown file); with no sink nothing is sent. See [the decision]().

```python
from ideadump import FileListSource, route
from ideadump.route import append_to_file

route(FileListSource(["recent-work.md"]), sink=append_to_file("candidates.md"))
```

## Python

Every verb is a plain function returning a JSON-able dict, and takes the store as `files`, so any `MutableMapping` works (a `dict` in tests, another `dol` store elsewhere):

```python
from ideadump import add, find, note

files = {}
r = add("offline speech to text on the phone", tags="audio", files=files)
note(r["id"], text="# Prior art\n\nWhisper.cpp, Vosk.", files=files)
find("speech recognition", files=files)["hits"]
```

`find` ranks with BM25 (standard library: no model, no network) by default. For ideas that share meaning but not words, install the `semantic` extra (it brings the fleet’s `ir`) and pass `--scorer semantic` (BM25 blended with embedding similarity), or set `IDEADUMP_SCORER=semantic` for every call; `--scorer light` uses a model-free hashing embedder, and any other value is taken as a sentence-transformers model name. From Python, `find(..., score=...)` takes any `score(query, docs) -> list[float]`.

## Agent skill

The skill lives in the package at `ideadump/data/skills/ideadump/SKILL.md`. For Claude Code, with the package installed, link it into your skills folder:

```bash
ln -s "$(python -c 'import ideadump, pathlib; print(pathlib.Path(ideadump.__file__).parent / "data/skills/ideadump")')" ~/.claude/skills/ideadump
```

Then tell any session “idea for later: …” and it captures it. Other agent hosts read the same file; point yours at that folder (with the `gh skill` extension, `gh skill install thorwhalen/ideadump ideadump`).


# api.html.md

# API reference

| [`ideadump`](_autosummary/ideadump.html.md#module-ideadump)   | ideadump: a place to dump ideas, research them a little, and find them again.   |
|-----------------------------------------------------------------------------|---------------------------------------------------------------------------------|


# _autosummary/ideadump.html.md

# ideadump

ideadump: a place to dump ideas, research them a little, and find them again.

Capture an idea in the owner’s own words, attach research notes (a light pass at
capture, a deep one when it looks promising), tag and link ideas, and ask which ideas
relate to a query or to a page describing recent work. Ideas live in a `dol` store,
by default a local folder, optionally a checkout of a private git repository.

```pycon
>>> from ideadump import add, find
>>> files = {}
>>> _ = add("Offline speech to text on the phone", tags="audio", files=files)
>>> find("speech recognition", files=files)["hits"][0]["tags"]
['audio']
```

The command line (`ideadump --help`) and the agent skill shipped in
`ideadump/data/skills/ideadump` drive the same verbs.

### Functions

| [`add`](_autosummary/ideadump.html.md#ideadump.add)(words, \*[, title, summary, tags, ...])        | Capture an idea: the owner's words verbatim, plus an optional title, summary and tags.              |
|-----------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------|
| [`data_dir`](_autosummary/ideadump.html.md#ideadump.data_dir)([data_dir])                               | The data root: the argument, else `$IDEADUMP_DATA_DIR`, else the user data folder.                  |
| [`find`](_autosummary/ideadump.html.md#ideadump.find)([query, file, limit, files, data_dir, ...])   | Ideas related to a query, best first: a few words, or a page of text in `file`.                     |
| [`link`](_autosummary/ideadump.html.md#ideadump.link)(idea, other, \*[, why, files, data_dir, now]) | Relate two ideas, both ways, with an optional one-line reason.                                      |
| [`ls`](_autosummary/ideadump.html.md#ideadump.ls)(\*[, tag, status, limit, files, data_dir])      | The ideas, newest first, optionally only those with a tag or a status.                              |
| [`note`](_autosummary/ideadump.html.md#ideadump.note)(idea, \*[, text, file, depth, title, ...])    | Attach a research note (Markdown) to an idea, from `text` or a `file` path.                         |
| [`reindex`](_autosummary/ideadump.html.md#ideadump.reindex)(\*[, files, data_dir])                     | Regenerate every idea page and the root index from the records.                                     |
| [`route`](_autosummary/ideadump.html.md#ideadump.route)(source, \*[, since, accept, limit, ...])     | Candidates among the ideas for each activity of `source`; nothing is sent without a `sink`.         |
| [`show`](_autosummary/ideadump.html.md#ideadump.show)(idea, \*[, files, data_dir])                  | One idea: its record, and the text of its page (words, summary, research, links).                   |
| [`sync`](_autosummary/ideadump.html.md#ideadump.sync)(\*[, message, data_dir])                      | Commit every change in the data root, rebase onto the remote, push (no-op when not a git checkout). |
| [`sync_init`](_autosummary/ideadump.html.md#ideadump.sync_init)(repo, \*[, dry_run, data_dir])           | Make the data root a checkout of the private GitHub repository `repo` (owner/name).                 |
| [`sync_status`](_autosummary/ideadump.html.md#ideadump.sync_status)(\*[, data_dir])                        | Whether the data root is synced, to which repository, and what is uncommitted.                      |
| [`text_files`](_autosummary/ideadump.html.md#ideadump.text_files)(root)                                   | A `dol` files store under `root`: `/`-separated keys, UTF-8 text values.                            |
| [`update`](_autosummary/ideadump.html.md#ideadump.update)(idea, \*[, title, summary, tags, ...])      | Change an idea's title, summary, status, or tags (`tags` replaces, `add_tags` adds).                |
| [`where`](_autosummary/ideadump.html.md#ideadump.where)(\*[, data_dir])                              | Where the ideas are stored, and whether that folder is synced to a git repository.                  |

### Classes

| [`Activity`](_autosummary/ideadump.html.md#ideadump.Activity)(text[, ref, at])   | One piece of "what is happening": its text, where it came from, and when.   |
|------------------------------------------------------------------------------|-----------------------------------------------------------------------------|
| [`FileListSource`](_autosummary/ideadump.html.md#ideadump.FileListSource)(paths)       | Each text file in `paths` is one activity: ref is the path, `at` its mtime. |

### Exceptions

| [`IdeadumpError`](_autosummary/ideadump.html.md#ideadump.IdeadumpError)   | An error whose message says what to do next.   |
|------------------------------------------------------------------|------------------------------------------------|

### *class* ideadump.Activity(text, ref='', at=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One piece of “what is happening”: its text, where it came from, and when.

### *class* ideadump.FileListSource(paths)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Each text file in `paths` is one activity: ref is the path, `at` its mtime.

### *exception* ideadump.IdeadumpError

Bases: [`Exception`](https://docs.python.org/3/builtins/exceptions.html#Exception)

An error whose message says what to do next.

### ideadump.add(words, `*`, title=None, summary=None, tags=None, source=None, status='new', files=None, data_dir=None, now=None)

Capture an idea: the owner’s words verbatim, plus an optional title, summary and tags.

`words` is kept exactly as given (dictation slips included); put the cleaned-up
reading in `summary`. `tags` is comma-separated. `source` says where it was
captured (a session name, “phone”). Returns the new id.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.data_dir(data_dir=None)

The data root: the argument, else `$IDEADUMP_DATA_DIR`, else the user data folder.

* **Return type:**
  [`Path`](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

### ideadump.find(query=None, `*`, file=None, limit=10, files=None, data_dir=None, score=None, scorer=None)

Ideas related to a query, best first: a few words, or a page of text in `file`.

`scorer` picks how ideas are ranked: `bm25` (the default: words, no model, no
network), `semantic` (BM25 blended with `ir` embeddings; needs the `semantic`
extra), `light` (the same with a model-free hashing embedder), or a model name.
The `IDEADUMP_SCORER` environment variable sets it for every call; `score`
(a Python callable) wins over both.

For “is anything I’ve been working on related to my ideas?”, put a description of
recent work (ledgers, issue titles, commit subjects) in a file and pass `--file`.
Each hit lists the words it shares with the query, so a weak match is visible.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.link(idea, other, `*`, why=None, files=None, data_dir=None, now=None)

Relate two ideas, both ways, with an optional one-line reason.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.ls(`*`, tag=None, status=None, limit=50, files=None, data_dir=None)

The ideas, newest first, optionally only those with a tag or a status.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.note(idea, `*`, text=None, file=None, depth='light', title=None, files=None, data_dir=None, now=None)

Attach a research note (Markdown) to an idea, from `text` or a `file` path.

`depth` is `light` (the quick pass at capture) or `deep` (a full report).
Notes are never overwritten: a second note the same day gets its own file.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.reindex(`*`, files=None, data_dir=None)

Regenerate every idea page and the root index from the records.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.route(source, `*`, since=None, accept=None, limit=3, sink=None, seen=None, \*\*find_kwargs)

Candidates among the ideas for each activity of `source`; nothing is sent without a `sink`.

`accept` filters each hit of [`ideadump.find()`](_autosummary/ideadump.html.md#ideadump.find); by default a hit must share
two words with the activity, unless a `score`/`scorer` other than the lexical
one is given (its hits may share none), when every hit with a positive score is
kept. At most `limit` hits are kept per activity, after `accept` and `seen`.
`seen`, a set the caller keeps, holds `(activity ref, text digest, idea id)`
triples already delivered through a `sink`: a repeated run does not repeat
itself, and a page that has changed is routed again. Activities with no `ref`
are never deduplicated. `find_kwargs` (`files`, `data_dir`, `scorer`,
`score`) go to `find`. Returns `{"candidates", "text"}`.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.show(idea, `*`, files=None, data_dir=None)

One idea: its record, and the text of its page (words, summary, research, links).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.sync(`*`, message=None, data_dir=None)

Commit every change in the data root, rebase onto the remote, push (no-op when not a git checkout).

Refuses while any record does not parse. After the rebase the pages are
regenerated from the merged records and pushed again if they changed.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.sync_init(repo, `*`, dry_run=False, data_dir=None)

Make the data root a checkout of the private GitHub repository `repo` (owner/name).

Creates the repository, private, when it does not exist; refuses one that is not
private. An existing ideas folder is adopted (committed and pushed); a folder that
is already a checkout of a different repository is refused.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.sync_status(`*`, data_dir=None)

Whether the data root is synced, to which repository, and what is uncommitted.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.text_files(root)

A `dol` files store under `root`: `/`-separated keys, UTF-8 text values.

Folders are made on write and never on read; a delete is permanent.

* **Return type:**
  [`MutableMapping`](https://docs.python.org/3/library/collections.abc.html#collections.abc.MutableMapping)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### ideadump.update(idea, `*`, title=None, summary=None, tags=None, add_tags=None, status=None, files=None, data_dir=None, now=None)

Change an idea’s title, summary, status, or tags (`tags` replaces, `add_tags` adds).

The owner’s words are never edited; the id never changes.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.where(`*`, data_dir=None)

Where the ideas are stored, and whether that folder is synced to a git repository.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### Modules

| [`base`](_autosummary/ideadump.base.html.md#module-ideadump.base)         | Errors and constants shared across ideadump.                                                                                                    |
|------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------|
| [`render`](_autosummary/ideadump.render.html.md#module-ideadump.render)     | Markdown views of the records: one `README.md` per idea and an index at the root.                                                               |
| [`search`](_autosummary/ideadump.search.html.md#module-ideadump.search)     | Rank ideas against a query: BM25 over words, standard library only.                                                                             |
| [`semantic`](_autosummary/ideadump.semantic.html.md#module-ideadump.semantic) | A semantic scorer for [`ideadump.search.rank()`](_autosummary/ideadump.search.html.md#ideadump.search.rank), backed by the fleet's `ir`. |
| [`store`](_autosummary/ideadump.store.html.md#module-ideadump.store)       | Where ideas live: a `MutableMapping` of `/`-separated path to text.                                                                             |
| [`tools`](_autosummary/ideadump.tools.html.md#module-ideadump.tools)       | The verbs: plain functions, JSON-able arguments in, JSON-able dicts out.                                                                        |


# _autosummary/ideadump.base.html.md

# ideadump.base

Errors and constants shared across ideadump.

An idea is one folder in the store, `ideas/<id>/`, holding its record
(`idea.json`, the single source of truth), a rendered `README.md` that a person
reads on GitHub or a phone, and its research notes under `research/`. Nothing here
depends on any other module.

### Module Attributes

| [`STATUSES`](_autosummary/ideadump.base.html.md#ideadump.base.STATUSES)   | Where an idea stands.          |
|-------------------------------------------------------------|--------------------------------|
| [`DEPTHS`](_autosummary/ideadump.base.html.md#ideadump.base.DEPTHS)     | How deep a research note went. |

### Functions

| [`record_key`](_autosummary/ideadump.base.html.md#ideadump.base.record_key)(idea_id)   | The store key of an idea's record.   |
|------------------------------------------------------------------------|--------------------------------------|

### Exceptions

| [`IdeadumpError`](_autosummary/ideadump.base.html.md#ideadump.base.IdeadumpError)   | An error whose message says what to do next.   |
|------------------------------------------------------------------|------------------------------------------------|

### ideadump.base.DEPTHS *= ('light', 'deep')*

How deep a research note went. `light` is the pass made at capture (minutes, a
few sources); `deep` is a full `do-research`-style report.

### *exception* ideadump.base.IdeadumpError

Bases: [`Exception`](https://docs.python.org/3/builtins/exceptions.html#Exception)

An error whose message says what to do next.

### ideadump.base.STATUSES *= ('new', 'promising', 'parked', 'pursued', 'dropped')*

Where an idea stands. `new` on capture; the owner (or an agent relaying the
owner’s words) moves it on. `promising` is the cue for a deeper research pass.

### ideadump.base.record_key(idea_id)

The store key of an idea’s record.

```pycon
>>> record_key("2026-11-14-an-idea")
'ideas/2026-11-14-an-idea/idea.json'
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)


# _autosummary/ideadump.render.html.md

# ideadump.render

Markdown views of the records: one `README.md` per idea and an index at the root.

The records (`idea.json`) are the source of truth; these pages are regenerated from
them on every write, so a person browsing the store on GitHub (or a phone) sees each
idea’s folder open on its page, and the root opens on the index.

### Functions

| [`idea_page`](_autosummary/ideadump.render.html.md#ideadump.render.idea_page)(record, \*[, titles])   | The page of one idea: the owner's words, the summary, research and links.      |
|------------------------------------------------------------------------------------|--------------------------------------------------------------------------------|
| [`index_page`](_autosummary/ideadump.render.html.md#ideadump.render.index_page)(records)               | The root index: every idea, newest first, then the ideas under each tag.       |
| [`research_depth`](_autosummary/ideadump.render.html.md#ideadump.render.research_depth)(record)            | How far an idea has been researched: `deep`, `light` or `-`.                   |
| [`created_at`](_autosummary/ideadump.render.html.md#ideadump.render.created_at)(record)                | When an idea was captured, comparable across machines in different time zones. |

### ideadump.render.created_at(record)

When an idea was captured, comparable across machines in different time zones.

```pycon
>>> a = {"created": "2026-11-14T23:30:00+01:00"}
>>> b = {"created": "2026-11-14T22:45:00+00:00"}
>>> created_at(a) < created_at(b)
True
```

* **Return type:**
  [`datetime`](https://docs.python.org/3/library/datetime.html#datetime.datetime)

### ideadump.render.idea_page(record, `*`, titles=None)

The page of one idea: the owner’s words, the summary, research and links.

```pycon
>>> page = idea_page({"id": "x", "title": "T", "words": "w", "created": "2026-11-14"})
>>> page.splitlines()[0]
'# T'
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### ideadump.render.index_page(records)

The root index: every idea, newest first, then the ideas under each tag.

```pycon
>>> print(index_page([]).splitlines()[0])
# Ideas
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### ideadump.render.research_depth(record)

How far an idea has been researched: `deep`, `light` or `-`.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)


# _autosummary/ideadump.search.html.md

# ideadump.search

Rank ideas against a query: BM25 over words, standard library only.

The query can be a few words (“offline speech to text”) or a page of text describing
recent work (ledgers, issue titles, commit messages): long queries are the “is
anything I’ve been working on related to my ideas?” case. The scorer is a seam: any
`score(query, docs) -> list[float]` can be passed to [`rank()`](_autosummary/ideadump.search.html.md#ideadump.search.rank), for instance a
semantic scorer backed by the fleet’s `ir` search.

```pycon
>>> docs = {"a": "offline speech to text on a phone", "b": "a recipe for bread"}
>>> [hit["id"] for hit in rank("speech recognition offline", docs)]
['a']
```

### Functions

| [`tokens`](_autosummary/ideadump.search.html.md#ideadump.search.tokens)(text)                          | Lowercased content words of `text`, with a light plural fold.                  |
|----------------------------------------------------------------------------------------|--------------------------------------------------------------------------------|
| [`bm25`](_autosummary/ideadump.search.html.md#ideadump.search.bm25)(query, docs, \*[, k1, b])        | BM25 score of each document for `query` (query terms counted once each).       |
| [`rank`](_autosummary/ideadump.search.html.md#ideadump.search.rank)(query, docs, \*[, limit, score]) | The ids of `docs` that match `query`, best first, with score and shared terms. |

### ideadump.search.bm25(query, docs, `*`, k1=1.5, b=0.75)

BM25 score of each document for `query` (query terms counted once each).

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`float`](https://docs.python.org/3/builtins/functions.html#float)]

### ideadump.search.rank(query, docs, \*, limit=10, score=<function bm25>)

The ids of `docs` that match `query`, best first, with score and shared terms.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)]

### ideadump.search.tokens(text)

Lowercased content words of `text`, with a light plural fold.

```pycon
>>> tokens("The ideas, and an Idea!")
['idea', 'idea']
```

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]


# _autosummary/ideadump.semantic.html.md

# ideadump.semantic

A semantic scorer for [`ideadump.search.rank()`](_autosummary/ideadump.search.html.md#ideadump.search.rank), backed by the fleet’s `ir`.

BM25 (the default, standard library, no network, no model) misses ideas that share
meaning but not words. [`hybrid_scorer()`](_autosummary/ideadump.semantic.html.md#ideadump.semantic.hybrid_scorer) adds embedding similarity from `ir`’s
embedders, blended with BM25 so an exact word match still counts. It needs the
`semantic` extra (`ir`); with the `"light"` embedder it needs no model download
(a numpy hashing embedder, lexical in spirit), while the default is a local
sentence-transformers model.

```pycon
>>> scorer = hybrid_scorer("light")
>>> scores = scorer("offline speech to text", ["speech to text on a phone", "bread recipe"])
>>> scores[0] > scores[1]
True
```

[`resolve_scorer()`](_autosummary/ideadump.semantic.html.md#ideadump.semantic.resolve_scorer) maps the names a command line or environment variable can carry
(`"bm25"`, `"semantic"`, `"light"`, or any sentence-transformers model name) to a
scorer, so the CLI needs no code of its own.

### Module Attributes

| [`SCORER_ENV_VAR`](_autosummary/ideadump.semantic.html.md#ideadump.semantic.SCORER_ENV_VAR)   | The environment variable that selects the scorer when none is passed.                     |
|-------------------------------------------------------------------|-------------------------------------------------------------------------------------------|
| [`SCORER_NAMES`](_autosummary/ideadump.semantic.html.md#ideadump.semantic.SCORER_NAMES)     | Names with a fixed meaning; any other string is taken as an `ir` embedder (a model name). |

### Functions

| [`hybrid_scorer`](_autosummary/ideadump.semantic.html.md#ideadump.semantic.hybrid_scorer)([embedder, weight, cosine_floor])   | A `score(query, docs)` blending BM25 with `ir`-embedding cosine similarity.   |
|----------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------|
| [`resolve_scorer`](_autosummary/ideadump.semantic.html.md#ideadump.semantic.resolve_scorer)([name])                            | The scorer for `name`, or `None` for the BM25 default.                        |

### ideadump.semantic.SCORER_ENV_VAR *= 'IDEADUMP_SCORER'*

The environment variable that selects the scorer when none is passed.

### ideadump.semantic.SCORER_NAMES *= ('bm25', 'semantic', 'light')*

Names with a fixed meaning; any other string is taken as an `ir` embedder (a model name).

### ideadump.semantic.hybrid_scorer(embedder='default', `*`, weight=0.5, cosine_floor=0.2)

A `score(query, docs)` blending BM25 with `ir`-embedding cosine similarity.

* **Parameters:**
  * **embedder** – an `ir` embedder spec: `"default"` (local model),
    `"light"` (hashing, no download), or a model name.
  * **weight** ([`float`](https://docs.python.org/3/builtins/functions.html#float)) – share of the embedding score in the blend, in `[0, 1]`.
  * **cosine_floor** ([`float`](https://docs.python.org/3/builtins/functions.html#float)) – cosine below which a document counts as unrelated.
* **Raises:**
  [**IdeadumpError**](_autosummary/ideadump.html.md#ideadump.IdeadumpError) – if `ir` (the `semantic` extra) is not installed.
* **Return type:**
  [`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]], [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`float`](https://docs.python.org/3/builtins/functions.html#float)]]

### ideadump.semantic.resolve_scorer(name=None)

The scorer for `name`, or `None` for the BM25 default.

`name` falls back to the [`SCORER_ENV_VAR`](_autosummary/ideadump.semantic.html.md#ideadump.semantic.SCORER_ENV_VAR) environment variable, then to
`"bm25"`. `"semantic"` is the hybrid with `ir`’s default local model,
`"light"` the hybrid with the hashing embedder, and any other string the hybrid
with that embedder (a model name).

* **Return type:**
  [`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable) | [`None`](https://docs.python.org/3/builtins/constants.html#None)


# _autosummary/ideadump.store.html.md

# ideadump.store

Where ideas live: a `MutableMapping` of `/`-separated path to text.

Every verb takes a `files` store, so the default local folder can be swapped for any
other `dol` store (or a plain `dict` in tests) without touching the rest. The
default is a folder, the data root:

1. the `data_dir` argument, else
2. `$IDEADUMP_DATA_DIR`, else
3. `~/.local/share/ideadump` (`$XDG_DATA_HOME` and `%LOCALAPPDATA%` honoured).

To keep ideas in a private git repository, make the data root a checkout of it with
`ideadump sync-init <owner>/<name>` (see [`ideadump.sync`](_autosummary/ideadump.html.md#ideadump.sync)); the store
itself does not change.

```pycon
>>> data_dir("somewhere").is_absolute()
True
```

### Functions

| [`data_dir`](_autosummary/ideadump.store.html.md#ideadump.store.data_dir)([data_dir])                 | The data root: the argument, else `$IDEADUMP_DATA_DIR`, else the user data folder.   |
|---------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------|
| [`text_files`](_autosummary/ideadump.store.html.md#ideadump.store.text_files)(root)                     | A `dol` files store under `root`: `/`-separated keys, UTF-8 text values.             |
| [`resolve_files`](_autosummary/ideadump.store.html.md#ideadump.store.resolve_files)([files, data_dir_])    | `files` if given, else the text store over the data root.                            |
| [`writing`](_autosummary/ideadump.store.html.md#ideadump.store.writing)([files, data_dir_, timeout]) | The store, held exclusively while a verb reads, changes and rewrites it.             |

### ideadump.store.data_dir(data_dir=None)

The data root: the argument, else `$IDEADUMP_DATA_DIR`, else the user data folder.

* **Return type:**
  [`Path`](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

### ideadump.store.resolve_files(files=None, `*`, data_dir_=None)

`files` if given, else the text store over the data root.

* **Return type:**
  [`MutableMapping`](https://docs.python.org/3/library/collections.abc.html#collections.abc.MutableMapping)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### ideadump.store.text_files(root)

A `dol` files store under `root`: `/`-separated keys, UTF-8 text values.

Folders are made on write and never on read; a delete is permanent.

* **Return type:**
  [`MutableMapping`](https://docs.python.org/3/library/collections.abc.html#collections.abc.MutableMapping)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### ideadump.store.writing(files=None, `*`, data_dir_=None, timeout=30.0)

The store, held exclusively while a verb reads, changes and rewrites it.

Several sessions may capture ideas at the same moment; each write verb reads every
record, picks a free id, and rewrites the index, so two of them interleaving would
lose an idea. For the default folder store this takes an operating-system lock on a
file in the data root: it lasts for as long as its holder runs, however long that
is, and ends with it, so nobody has to guess whether it is still in use. It is not
re-entrant. A store passed in by the caller is the caller’s to serialise.

* **Return type:**
  [`Iterator`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterator)[[`MutableMapping`](https://docs.python.org/3/library/collections.abc.html#collections.abc.MutableMapping)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]]


# _autosummary/ideadump.tools.html.md

# ideadump.tools

The verbs: plain functions, JSON-able arguments in, JSON-able dicts out.

This module is the single source of truth for what ideadump does; the command line
(`ideadump.__main__`) and the shipped agent skill are views of the list
`TOOLS`. Every verb takes a `files` store (see [`ideadump.store`](_autosummary/ideadump.store.html.md#module-ideadump.store)), so

```pycon
>>> files = {}
>>> r = add("Maybe a tool to dump ideas into, with a bit of research", title="Idea dump",
...         tags="tools, notes", files=files, now="2026-11-14T10:00:00+01:00")
>>> r["id"]
'2026-11-14-idea-dump'
>>> sorted(files)
['README.md', 'ideas/2026-11-14-idea-dump/README.md', 'ideas/2026-11-14-idea-dump/idea.json']
>>> find("research tool for ideas", files=files)["hits"][0]["id"]
'2026-11-14-idea-dump'
```

Verbs never print and never exit; each result carries a `text` field, the human
rendering, which the command line prints.

### Functions

| [`add`](_autosummary/ideadump.tools.html.md#ideadump.tools.add)(words, \*[, title, summary, tags, ...])        | Capture an idea: the owner's words verbatim, plus an optional title, summary and tags.   |
|-----------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------|
| [`show`](_autosummary/ideadump.tools.html.md#ideadump.tools.show)(idea, \*[, files, data_dir])                  | One idea: its record, and the text of its page (words, summary, research, links).        |
| [`update`](_autosummary/ideadump.tools.html.md#ideadump.tools.update)(idea, \*[, title, summary, tags, ...])      | Change an idea's title, summary, status, or tags (`tags` replaces, `add_tags` adds).     |
| [`note`](_autosummary/ideadump.tools.html.md#ideadump.tools.note)(idea, \*[, text, file, depth, title, ...])    | Attach a research note (Markdown) to an idea, from `text` or a `file` path.              |
| [`link`](_autosummary/ideadump.tools.html.md#ideadump.tools.link)(idea, other, \*[, why, files, data_dir, now]) | Relate two ideas, both ways, with an optional one-line reason.                           |
| [`ls`](_autosummary/ideadump.tools.html.md#ideadump.tools.ls)(\*[, tag, status, limit, files, data_dir])      | The ideas, newest first, optionally only those with a tag or a status.                   |
| [`find`](_autosummary/ideadump.tools.html.md#ideadump.tools.find)([query, file, limit, files, data_dir, ...])   | Ideas related to a query, best first: a few words, or a page of text in `file`.          |
| [`reindex`](_autosummary/ideadump.tools.html.md#ideadump.tools.reindex)(\*[, files, data_dir])                     | Regenerate every idea page and the root index from the records.                          |
| [`where`](_autosummary/ideadump.tools.html.md#ideadump.tools.where)(\*[, data_dir])                              | Where the ideas are stored, and whether that folder is synced to a git repository.       |
| [`without`](_autosummary/ideadump.tools.html.md#ideadump.tools.without)(func[, hidden])                            | The same verb with `hidden` parameters removed from its signature (for the CLI).         |

### ideadump.tools.add(words, `*`, title=None, summary=None, tags=None, source=None, status='new', files=None, data_dir=None, now=None)

Capture an idea: the owner’s words verbatim, plus an optional title, summary and tags.

`words` is kept exactly as given (dictation slips included); put the cleaned-up
reading in `summary`. `tags` is comma-separated. `source` says where it was
captured (a session name, “phone”). Returns the new id.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.tools.find(query=None, `*`, file=None, limit=10, files=None, data_dir=None, score=None, scorer=None)

Ideas related to a query, best first: a few words, or a page of text in `file`.

`scorer` picks how ideas are ranked: `bm25` (the default: words, no model, no
network), `semantic` (BM25 blended with `ir` embeddings; needs the `semantic`
extra), `light` (the same with a model-free hashing embedder), or a model name.
The `IDEADUMP_SCORER` environment variable sets it for every call; `score`
(a Python callable) wins over both.

For “is anything I’ve been working on related to my ideas?”, put a description of
recent work (ledgers, issue titles, commit subjects) in a file and pass `--file`.
Each hit lists the words it shares with the query, so a weak match is visible.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.tools.link(idea, other, `*`, why=None, files=None, data_dir=None, now=None)

Relate two ideas, both ways, with an optional one-line reason.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.tools.ls(`*`, tag=None, status=None, limit=50, files=None, data_dir=None)

The ideas, newest first, optionally only those with a tag or a status.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.tools.note(idea, `*`, text=None, file=None, depth='light', title=None, files=None, data_dir=None, now=None)

Attach a research note (Markdown) to an idea, from `text` or a `file` path.

`depth` is `light` (the quick pass at capture) or `deep` (a full report).
Notes are never overwritten: a second note the same day gets its own file.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.tools.reindex(`*`, files=None, data_dir=None)

Regenerate every idea page and the root index from the records.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.tools.show(idea, `*`, files=None, data_dir=None)

One idea: its record, and the text of its page (words, summary, research, links).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.tools.update(idea, `*`, title=None, summary=None, tags=None, add_tags=None, status=None, files=None, data_dir=None, now=None)

Change an idea’s title, summary, status, or tags (`tags` replaces, `add_tags` adds).

The owner’s words are never edited; the id never changes.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.tools.where(`*`, data_dir=None)

Where the ideas are stored, and whether that folder is synced to a git repository.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ideadump.tools.without(func, hidden=('files', 'data_dir', 'now'))

The same verb with `hidden` parameters removed from its signature (for the CLI).

```pycon
>>> "files" in inspect.signature(without(show)).parameters
False
```

* **Return type:**
  [`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)


# ai-agents.html.md

# For AI agents

`ideadump` ships artifacts for coding agents alongside its code. This page lists
them, says where each lives in the repository, and points at the
machine-readable copies of this documentation.

## Skills

Skills are folders holding a `SKILL.md` (the [Agent Skills](https://agentskills.io) format): a description that tells an agent when to use it and a body with the procedure. Install one into your agent with `gh skill` (any host: `--agent claude-code`, `copilot`, `cursor`, `codex`, `gemini`), or use the copy bundled in the wheel.

### `ideadump`

Capture an idea the owner tells you, in their own words, research it a little (more if it looks promising), tag and link it, and find it again later, with the ideadump command. Use whenever the owner shares an idea unrelated to the current task or asks you to keep one (“I have an idea”, “idea:”, “jot this down”, “dump this idea”, “note this idea for later”, “remind me of this idea”), asks about their ideas (“what ideas do I have about X”, “list my ideas”, “show the idea about Y”, “research that idea deeper”, “that one is promising”, “park that idea”), or asks whether anything they have been working on relates to their ideas (“is any of my recent work related to my ideas”, “anything in my ideas worth doing now”), typically during spare token budget. Ideas are stored in a local folder or a private git repository, never in the current project.

```bash
gh skill install addaix/ideadump ideadump --agent claude-code
```

Source: [`ideadump/data/skills/ideadump`](https://github.com/addaix/ideadump/tree/HEAD/ideadump/data/skills/ideadump) (bundled with the pip package).

The bundled skills are also on disk after `pip install ideadump`, under the package’s `data/skills/` directory; link them into an agent without network access with `skill link-skills <that directory>`.

## Instruction files

Files agents read before working in this repository.

- [`.claude/CLAUDE.md`](https://github.com/addaix/ideadump/tree/HEAD/.claude/CLAUDE.md): read by Claude Code

## Machine-readable documentation

This site publishes the same documentation in forms that fit an agent’s context window:

- [`llms.txt`](https://addaix.github.io/ideadump/llms.txt): an index of every page with a one-line description ([llms.txt](https://llmstxt.org) format)
- [`ideadump.md`](https://addaix.github.io/ideadump/ideadump.md): the whole documentation as one Markdown file
- `<page>.html.md`: a rendered Markdown twin of every page, advertised from each page’s `<head>` with `<link rel="alternate" type="text/markdown">`
- [`objects.inv`](https://addaix.github.io/ideadump/objects.inv): the Sphinx inventory: a symbol-to-URL index (`sphobjinv convert plain objects.inv -`)


# about-this-build.html.md

# About this build

This documentation was built on **2026-12-26 03:21 UTC** from commit 6d1fb5a on branch main, for **ideadump 0.0.8** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 6d1fb5a88e131252d893d644049f55bb77e6ffea |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/addaix/ideadump       |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | addaix/ideadump                                                               |
| Run          | 51889588515                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 6d1fb5a88e131252d893d644049f55bb77e6ffea (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                             |
|---------------|-----------------------------|
| theme         | auto (Sphinx theme shibuya) |
| accent        | #006d45                     |
| api_generator | autosummary                 |
| ignore        | tests/, scrap/, examples/   |
| agent_outputs | true                        |
| aggregates    | md                          |
| ai_artifacts  | true                        |

## Package on PyPI

Latest release: 0.0.8, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/addaix/ideadump && cd ideadump
git checkout 6d1fb5a88e131252d893d644049f55bb77e6ffea
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).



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

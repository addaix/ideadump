# About this build

This documentation was built on **2026-12-23 17:35 UTC** from commit fdd862e on branch main, for **ideadump 0.0.7** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | fdd862ed4e46eef3a75a9f0477d3ad2c01eb2927 |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/addaix/ideadump       |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | addaix/ideadump                                                               |
| Run          | 51395219774                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | fdd862ed4e46eef3a75a9f0477d3ad2c01eb2927 (in the history of the built commit) |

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

Latest release: 0.0.7, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/addaix/ideadump && cd ideadump
git checkout fdd862ed4e46eef3a75a9f0477d3ad2c01eb2927
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).

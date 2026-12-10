# StatsPAI plugin for Claude Code

[StatsPAI](https://github.com/brycewang-stanford/StatsPAI) is an MIT-licensed
Python toolkit for econometrics and causal inference. One `import statspai as sp`
covers difference-in-differences, instrumental variables, regression
discontinuity, synthetic control, double machine learning, panel and
time-series methods, with results that export to LaTeX, Word and Excel.

This plugin gives Claude Code two things.

- **The `statspai-analysis` skill.** Pipelines for applied economics,
  epidemiology and ML-based causal inference, journal-style tables, and
  Stata / R translation. Claude loads it when a request calls for an empirical
  or causal analysis, and you can run it yourself as
  `/statspai:statspai-analysis`.
- **The StatsPAI MCP server.** Tools that load data, pick an estimator, fit it,
  audit the result and return verified citations. The curated tool list is
  advertised by default, and three discovery tools reach every registered
  function.

## Requirements

The MCP server starts through [uv](https://docs.astral.sh/uv/), which downloads
the pinned `statspai` release from PyPI on first use:

```bash
uvx statspai==1.50.1 mcp
```

Install `uv` first if `uvx` is not on your `PATH`. The skill writes Python that
imports `statspai`, so the project environment also needs the package:

```bash
pip install statspai
```

## Install

```text
/plugin marketplace add brycewang-stanford/statspai-plugin
/plugin install statspai@statspai
```

## Configuration

Two optional environment variables are read by the server.

| Variable | Meaning |
| --- | --- |
| `STATSPAI_MCP_DATA_ROOTS` | Directories the server may read data files from, separated by the OS path separator. Unset means any readable path. |
| `STATSPAI_MCP_PROFILE` | Size of the advertised tool list: `core`, `curated` (default) or `full`. |

## Data handling

The server runs locally over stdio. It reads the data files you point it at and
sends nothing to a remote service.

## Links

- Documentation: <https://brycewang-stanford.github.io/StatsPAI/>
- Issues: <https://github.com/brycewang-stanford/StatsPAI/issues>
- License: MIT

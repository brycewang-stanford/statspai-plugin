# statspai-plugin

The Claude Code plugin for [StatsPAI](https://github.com/brycewang-stanford/StatsPAI),
an MIT-licensed Python library for econometrics and causal inference.

```text
/plugin marketplace add brycewang-stanford/statspai-plugin
/plugin install statspai@statspai
```

The plugin bundles two things: the `statspai-analysis` skill and the StatsPAI
MCP server. See [plugins/statspai/README.md](plugins/statspai/README.md) for
requirements, configuration and data handling.

## How this repository is kept current

Nothing here is written by hand. The skill is a copy of the one that ships
inside the `statspai` package, and the MCP server is pinned to the same
release. A daily workflow runs `scripts/sync.py`, which reads the latest
version from PyPI, copies the skill from the matching `v<version>` tag of the
StatsPAI repository and updates the pinned version. To change the skill, change
it in StatsPAI.

The plugin lives in its own repository because plugin directories must be
self-contained and small, and the StatsPAI repository carries its full test
and parity suite.

## License

MIT. See [LICENSE](LICENSE).

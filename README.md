# statspai-plugin

The Claude Code plugin for [StatsPAI](https://github.com/brycewang-stanford/StatsPAI),
an MIT-licensed Python library for econometrics and causal inference.

```text
/plugin marketplace add brycewang-stanford/statspai-plugin
/plugin install statspai@statspai
```

The plugin checks each estimator call Claude makes on your data while its
script runs (`sp.guard`: `sp.preflight` before the fit, `sp.audit` after it,
from StatsPAI 1.57.0). It also bundles the `statspai-analysis` skill and the
StatsPAI MCP server. See [plugins/statspai/README.md](plugins/statspai/README.md) for
requirements, configuration and data handling.

## How this repository is kept current

Nothing under `plugins/` is written by hand. From StatsPAI 1.57.0 the
plugin's source is `plugins/statspai` in the StatsPAI repository. A daily
workflow runs `scripts/sync.py`, which reads the latest version from PyPI and
copies that directory from the matching `v<version>` tag, version pins
included. (For older tags it copied the packaged skill and pinned the
version itself.) To change the plugin, change it in StatsPAI.

The plugin lives in its own repository because plugin directories must be
self-contained and small, and the StatsPAI repository carries its full test
and parity suite.

## License

MIT. See [LICENSE](LICENSE).

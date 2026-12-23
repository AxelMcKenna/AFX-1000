# Tests

| Directory | Contents | Run from the repository root |
| --- | --- | --- |
| `hardware/` | CAD integration, budget, bypass, carrier and firmware checks | `uv run --locked python -m unittest discover -s tests/hardware -p '*_tests.py'` |
| `packaging/` | Portable release-package checks | `uv run --locked python -m unittest discover -s tests/packaging -p '*_tests.py'` |
| `tooling/` | Board-specific generation, routing and qualification regressions | `uv run --locked python -m unittest discover -s tests/tooling` |

The engine and reference-audio tests live in the [engine repository](https://github.com/AxelMcKenna/afx-engine). The `a09`, `a10` and `a11` hardware integration suites can also be selected with `-p 'a*_integration_tests.py'`.

See [tools](../tools/README.md) for tool locations and [artifact policy](../docs/artifacts.md) for retained evidence.

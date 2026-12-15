# Hardware history and experiments

The [candidate index](INDEX.md) lists retained searches, rejected alternatives
and earlier checkpoints separately from the [board projects under review](../active/README.md).
An unselected candidate may still be an input to a current audit; unselected
does not mean disposable or independently validated.

The saved projects stay under `staging/`. Identical library trees in earlier
trials use [shared snapshots](../../libraries/README.md). For the original
directory structure or a writable reproduction, follow the [archive guide](../../archive/README.md).

Selection in the catalog refers to TBP50. Later trials can appear in the
history list even if a newer review references them.

Regenerate or check the navigation catalog from the repository root:

```sh
uv run --locked python -m tools.artifacts.catalog_hardware
uv run --locked python -m tools.artifacts.catalog_hardware --check
```

The catalog inventories tracked files, including staged candidates. New untracked work stays outside this saved index.
It records selection and file sizes, without running native DRC, rerouting a
board or granting fabrication approval.

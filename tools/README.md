# Development tools

Run Python tools from the repository root with `uv run --locked python -m <module>`. For example:

```sh
uv run --locked python -m tools.packaging.package_macos --help
```

| Directory | Contents |
| --- | --- |
| `probes/` | Plugin and Ableton Link diagnostics, built through root CMake targets |
| `assets/` | Panel and README artwork generators |
| `packaging/` | macOS release packaging |
| `artifacts/` | Recovery of archived release bundles |

Audio analysis tools, engine probes, the reference host and the command-line renderer live in the [engine repository](https://github.com/AxelMcKenna/afx-engine).

The hardware generation, board-check and firmware setup scripts at this level retain their established paths because hardware review records bind their source hashes. Board-specific tools live with their owning designs under `hardware/`.

The [path migration index](../docs/path-migrations.json) maps former paths to current locations. Historical measurement records retain their original paths and hashes; relocating current code does not revalidate those measurements.

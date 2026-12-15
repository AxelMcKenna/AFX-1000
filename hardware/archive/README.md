# Fabrication archive

[Board projects under review](../fabrication/active/README.md) · [Experiment index](../fabrication/experiments/INDEX.md) · [Artifact policy](../../docs/artifacts.md)

## Snapshot v1

The [manifest](fabrication-v1.json) pins the original fabrication directory at [7877b99ef](https://github.com/AxelMcKenna/AFX-1000/tree/7877b99efe1c7e1c701f890ecc6efde49b2e20ab/hardware/fabrication). Its Git tree ID covers every path, file mode and blob. The snapshot contains 265,647 tracked files and expands to about 27.8 GB before filesystem overhead.

The working tree shares [identical library directories](../libraries/README.md) across historical experiments. Open an individual project through its existing path. Use a private copy before changing a footprint or running a generator that writes to its own inputs. For historical checks that recursively enumerate files without following directory links, use the pinned version.

## Create or verify the offline bundle

Run from a clone containing the pinned commit with Python 3.12 and Git. A shallow clone may need `git fetch origin 7877b99efe1c7e1c701f890ecc6efde49b2e20ab` first.

```sh
python3 -m tools.artifacts.archive_fabrication
```

The command creates `build/artifacts/releases/fabrication-v1.bundle`, imports it into an empty repository, compares its tree ID and runs a full Git integrity check. It rechecks an existing bundle without replacing it. The printed SHA-256 identifies that particular bundle. Different compression settings can change the bundle bytes while preserving the tree.

## Restore without expanding the entire archive

The root of the bundle corresponds to `hardware/fabrication/`. Start in a new directory and expand only the required experiment.

```sh
git clone --no-checkout --branch fabrication-v1 build/artifacts/releases/fabrication-v1.bundle build/fabrication-v1
git -C build/fabrication-v1 rev-parse 'HEAD^{tree}'
git -C build/fabrication-v1 sparse-checkout set staging/digital-armed-native-01
git -C build/fabrication-v1 checkout
```

Compare the printed tree ID with the manifest. For scripts that import code outside the fabrication folder, use a separate worktree of the complete source revision. This example selects just one project and the shared electronics tools.

```sh
git worktree add --detach --no-checkout ../afx-original 7877b99efe1c7e1c701f890ecc6efde49b2e20ab
git -C ../afx-original sparse-checkout set hardware/fabrication/staging/digital-armed-native-01 hardware/electronics/common
git -C ../afx-original checkout
```

Add further inputs with `git sparse-checkout add` in that worktree as required by the owning review. The [release catalog](../releases/README.md) covers separate historical release bundles.

"""Create and independently verify a history-free bundle of the original fabrication tree."""

import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT / "hardware/archive/fabrication-v1.json"
OUTPUT = ROOT / "build/artifacts/releases/fabrication-v1.bundle"


def git(cwd, *args, env=None):
    result = subprocess.run(
        ["git", *args], cwd=cwd, env=env, check=True, stdout=subprocess.PIPE, text=True
    )
    return result.stdout.strip()


def verify(bundle, expected):
    # A fresh, independent repository proves that the bundle needs no local objects.
    with tempfile.TemporaryDirectory() as directory:
        git(directory, "init", "--bare", "--quiet")
        git(directory, "bundle", "verify", str(bundle))
        git(directory, "fetch", "--quiet", str(bundle), "refs/heads/fabrication-v1")
        if git(directory, "rev-parse", "FETCH_HEAD^{tree}") != expected:
            raise ValueError("Fabrication tree differs from the pinned source")
        git(directory, "fsck", "--full", "--no-dangling", "FETCH_HEAD")


def main():
    record = json.loads(RECORD.read_text())
    tree = record["tree"]
    if git(ROOT, "rev-parse", record["commit"] + ":hardware/fabrication") != tree:
        raise ValueError("Unexpected source revision")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    if not OUTPUT.exists():
        objects = git(ROOT, "rev-parse", "--path-format=absolute", "--git-path", "objects")
        env = dict(os.environ, GIT_ALTERNATE_OBJECT_DIRECTORIES=objects)
        for role in ("AUTHOR", "COMMITTER"):
            env[f"GIT_{role}_NAME"] = "AFX-1000 archive"
            env[f"GIT_{role}_EMAIL"] = "archive@example.invalid"
            env[f"GIT_{role}_DATE"] = git(ROOT, "show", "-s", "--format=%cI", record["commit"])
        with tempfile.TemporaryDirectory(dir=OUTPUT.parent) as directory:
            git(directory, "init", "--bare", "--quiet")
            snapshot = git(directory, "commit-tree", tree, "-m", record["commit"] + ":hardware/fabrication", env=env)
            git(directory, "update-ref", "refs/heads/fabrication-v1", snapshot, env=env)
            bundle = Path(directory) / OUTPUT.name
            git(directory, "-c", "pack.threads=2", "bundle", "create", str(bundle),
                "refs/heads/fabrication-v1", env=env)
            verify(bundle, tree)
            bundle.rename(OUTPUT)
    else:
        verify(OUTPUT, tree)
    with OUTPUT.open("rb") as stream:
        print(hashlib.file_digest(stream, "sha256").hexdigest(), OUTPUT)


if __name__ == "__main__":
    main()

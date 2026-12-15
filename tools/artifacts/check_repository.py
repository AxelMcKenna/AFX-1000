"""Check navigation and historical library links against the staged Git tree."""

import functools
import json
import posixpath
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
TABS = {"README.md", "hardware/README.md", "firmware/README.md", "docs/software.md"}
GUIDES = TABS | {
    "AFX-1000.md", "docs/README.md", "docs/artifacts.md", "hardware/models/README.md",
    "hardware/archive/README.md", "hardware/libraries/README.md", "hardware/fabrication/README.md",
    "hardware/fabrication/active/README.md", "hardware/fabrication/TOOLS.md",
    "hardware/fabrication/experiments/README.md", "hardware/fabrication/experiments/INDEX.md",
    "hardware/cad/engineering-07/README.md",
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True)


@functools.cache
def read(path):
    return git("show", ":" + path)


@functools.cache
def anchors(path):
    text = read(path)
    names = set(re.findall(r'<a name="([^"]+)"', text))
    for heading in re.findall(r"^#+ (.+)$", text, re.MULTILINE):
        names.add(re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-"))
    return names


def check_links(files):
    directories = {posixpath.dirname(path) for path in files}
    for folder in list(directories):
        while folder:
            folder = posixpath.dirname(folder)
            directories.add(folder)
    guides = GUIDES | {p for p in files if p.startswith("hardware/models/afx-1000c/") and p.endswith(".md")}
    count = 0
    errors = []
    for page in sorted(guides):
        text = read(page)
        folder = posixpath.dirname(page)
        if page in TABS:
            links = re.findall(r'href="([^"]+)"', text.partition("</table>")[0])
            if {posixpath.normpath(posixpath.join(folder, t)) for t in links} != TABS - {page}:
                errors.append(f"{page} has incomplete tab navigation")
        for link in re.findall(r'\]\(([^)]+)\)|href="([^"]+)"', text):
            url = urlsplit(link[0] or link[1])
            if url.scheme or url.netloc:
                continue
            path = posixpath.normpath(posixpath.join(folder, unquote(url.path))) if url.path else page
            if (path not in files and path not in directories) or (url.path.endswith("/") and path in files):
                errors.append(f"{page} links to missing {path}")
            elif url.fragment and path.endswith(".md") and unquote(url.fragment) not in anchors(path):
                errors.append(f"{page} links to missing {path}#{url.fragment}")
            count += 1
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Checked {count} local links in {len(guides)} guides")


def check_libraries(tree):
    groups = json.loads(read("hardware/archive/fabrication-v1.json"))["library_trees"]
    libraries = git("ls-tree", "-d", tree + ":hardware/libraries").splitlines()
    if sorted((line.split()[2], line.split()[3]) for line in libraries) != sorted((key, key) for key in groups):
        raise SystemExit("Shared library tree IDs differ from the archive manifest")
    targets = {}
    for oid, names in groups.items():
        for name in names:
            path = f"hardware/fabrication/staging/{name}/libraries"
            if path in targets:
                raise SystemExit(f"Multiple archived libraries for {name}")
            targets[path] = "../../../libraries/" + oid
    links = git("ls-tree", "-r", tree, "hardware/fabrication/staging").splitlines()
    for entry in links:
        meta, path = entry.split("\t", 1)
        if path in targets:
            mode, _, blob = meta.split()
            if mode != "120000" or blob_text(blob) != targets[path]:
                raise SystemExit(f"Wrong library target at {path}")
            del targets[path]
    if targets:
        raise SystemExit(f"Missing archived link at {next(iter(targets))}")
    print(f"Checked {sum(map(len, groups.values()))} links to {len(groups)} shared library trees")


@functools.cache
def blob_text(oid):
    return git("cat-file", "blob", oid)


if __name__ == "__main__":
    staged = git("write-tree").strip()
    check_libraries(staged)
    check_links(set(git("ls-files", "-z").rstrip("\0").split("\0")))

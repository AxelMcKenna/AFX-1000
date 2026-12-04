"""Apply the PRE_ANALOG_OK route to a separate copy of a supported native board."""

import argparse
import hashlib
import json
import re
from pathlib import Path


def apply_route(source, output):
    edits = json.loads(Path(__file__).with_name("geometry.json").read_text())
    native = source.read_bytes()
    digest = hashlib.sha256(native).hexdigest()
    if digest not in edits["parent_sha256"]:
        raise ValueError(f"Unrecognized power board {digest}")
    text = native.decode()
    for original in edits["removed"]:
        if text.count(original) != 1:
            raise ValueError("The original WINDOWS_OK segment differs from the recorded geometry")
        text = text.replace(original, "", 1)
    for addition in edits["added"]:
        if re.search(r'\(uuid "([^"]+)"\)', addition)[1] in text:
            raise ValueError("An added copper object already exists")
    if not text.rstrip().endswith(")"):
        raise ValueError("Missing the native board terminator")
    text = text.rstrip()[:-1] + "\n" + "\n".join(edits["added"]) + "\n)\n"
    with output.open("xb") as destination:
        destination.write(text.encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    apply_route(args.parent, args.output)

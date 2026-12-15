"""Route the second U33 sense input on the insert, then refill both inner planes."""

import re
import sys
import uuid
from pathlib import Path

import pcbnew as k

path = Path(sys.argv[1])
s = path.read_text()


def uid(name):
    return uuid.uuid5(uuid.NAMESPACE_URL, "afx-c14/" + name)


i = s.rindex("\n\t(footprint ", 0, s.index('(property "Reference" "R53"'))
j = s.index("\n\t)\n", i) + 3
fp = (
    s[i:j]
    .replace("(at 59 76)", "(at 62 73.75)")
    .replace('"R53"', '"R59"')
    .replace('"604k 0.1%"', '"845k 0.1%"')
    .replace('(net 59 "/VMID")', '(net 3 "/A24")')
)
fp = re.sub(r'\(uuid "([^"]+)"\)', lambda m: f'(uuid "{uid(m[1])}")', fp)
s = s[:j] + fp + s[j:]
extra = ""
for y in [65, 72.5]:
    extra += f'\n\t(via (at 61.175 {y}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net 3) (uuid "{uid(str(y))}"))'
for layer, net, start, end in [
    ("B", 3, "60.375 40.75", "61.175 41.55"),
    ("B", 3, "61.175 41.55", "61.175 65"),
    ("In2", 3, "61.175 65", "61.175 72.5"),
    ("F", 3, "61.175 72.5", "61.175 73.75"),
    ("F", 56, "62.825 73.75", "62.825 75.5"),
]:
    extra += f'\n\t(segment (start {start}) (end {end}) (width 0.2) (layer "{layer}.Cu") (net {net}) (uuid "{uid(start)}"))'
i = s.index("\n\t(zone\n")
path.write_text(s[:i] + extra + s[i:])
board = k.LoadBoard(str(path))
k.ZONE_FILLER(board).Fill(board.Zones())
k.SaveBoard(str(path), board)

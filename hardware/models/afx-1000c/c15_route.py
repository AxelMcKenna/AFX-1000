"""Place C55 beside U33.4 with a direct connection to the inner ground plane."""

import re
import uuid

import pcbnew as k
from c15_design import AUDIO, VALUE, old


def uid(name):
    return uuid.uuid5(uuid.NAMESPACE_URL, "afx-c15/" + name)


s = (old.ROOT / "audio/insert.kicad_pcb").read_text()
assert s.count('71 "unconnected-(U33-CT-Pad4)"') == 2
s = s.replace('71 "unconnected-(U33-CT-Pad4)"', '71 "/CT_LINE"').replace(
    "AFX-1000C  /  C14", "AFX-1000C  /  C15"
)
for prior in ("100uF 25V", "100uF 10V (+ to 5V)"):
    assert s.count('"' + prior + '"') == 1
    s = s.replace('"' + prior + '"', '"100uF 35V"')
i = s.rindex("\n\t(footprint ", 0, s.index('(property "Reference" "C53"'))
j = s.index("\n\t)\n", i) + 3
fp = (
    s[i:j]
    .replace("(at 69 74)", "(at 69 79)")
    .replace('"C53"', '"C55"')
    .replace('"100nF X7R 25V"', f'"{VALUE}"')
    .replace('(net 1 "/+3V3")', '(net 71 "/CT_LINE")')
)
fp = re.sub(r'\(uuid "([^"]+)"\)', lambda m: f'(uuid "{uid(m[1])}")', fp)
s = s[:j] + fp + s[j:]
extra = (
    f'\n\t(via (at 71.25 79) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net 29) (uuid "{uid("via")}"))'
)
for net, start, end in [(71, "66.1375 78.95", "68.05 78.95"), (29, "69.95 79", "71.25 79")]:
    extra += f'\n\t(segment (start {start}) (end {end}) (width 0.2) (layer "F.Cu") (net {net}) (uuid "{uid(start)}"))'
i = s.index("\n\t(zone\n")
path = AUDIO / "insert.kicad_pcb"
path.write_text(s[:i] + extra + s[i:])
board = k.LoadBoard(str(path))
k.ZONE_FILLER(board).Fill(board.Zones())
k.SaveBoard(str(path), board)

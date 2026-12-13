"""Run using the KiCad 9 Python interpreter to fill only the copper zones."""

import shutil
import tempfile
from pathlib import Path

import pcbnew

root = Path(__file__).resolve().parent / "power"
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp) / "afx1000c.kicad_pcb"
    for ext in ("kicad_pro", "kicad_dru", "kicad_pcb"):
        shutil.copy(root / ("afx1000c." + ext), temp)
    b = pcbnew.LoadBoard(str(path))
    assert b.GetCopperLayerCount() == 4
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(str(path), b)
    # Preserve the compact, reviewable generated format for tracks and pads.
    source = root / path.name
    text = source.read_text()
    filled = path.read_text()
    begin = filled.index("\n\t(zone\n")
    end = filled.rindex("\n\t(embedded_fonts")
    if "\n\t(zone\n" in text:
        text = text[: text.index("\n\t(zone\n")] + "\n)\n"
    lines = [l for l in text.splitlines() if not l.startswith("(zone ")]
    assert lines[-1] == ")"
    source.write_text("\n".join(lines[:-1]) + filled[begin:end] + "\n)\n")

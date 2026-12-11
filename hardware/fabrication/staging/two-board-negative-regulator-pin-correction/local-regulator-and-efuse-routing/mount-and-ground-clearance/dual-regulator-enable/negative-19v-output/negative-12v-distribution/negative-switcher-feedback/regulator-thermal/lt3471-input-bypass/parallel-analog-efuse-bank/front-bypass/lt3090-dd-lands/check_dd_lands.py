"""Compare the two assembled LT3090 footprints with Analog Devices drawing 05-08-1699 Rev C."""

import argparse
from pathlib import Path
import pcbnew


def pad_geometry(pad):
    return (
        pad.GetNumber(),
        tuple(pad.GetFPRelativePosition()),
        tuple(pad.GetSize()),
        pad.GetShape(),
        tuple(pad.GetLayerSet().Seq()),
        pad.GetFrontRoundRectRadiusRatio(),
        pad.GetLocalSolderMaskMargin(),
        pad.GetLocalSolderPasteMargin(),
    )


def verify_project(project):
    board = pcbnew.LoadBoard(str(project / "power_protection.kicad_pcb"))
    for reference in ("P_U10", "P_U11"):
        footprint = board.FindFootprintByReference(reference)
        identifier = footprint.GetFPID()
        library_name = str(identifier.GetLibNickname())
        item_name = str(identifier.GetLibItemName())
        if library_name != "TB05_P_RMX_P03" or "05-08-1699" not in item_name:
            raise ValueError(f"{reference} uses {library_name}:{item_name}")
        library = project / "libraries" / f"{library_name}.pretty"
        definition = pcbnew.FootprintLoad(str(library), item_name)
        if not definition:
            raise ValueError(f"Missing {item_name} in {library}")
        installed = sorted(pad_geometry(pad) for pad in footprint.Pads())
        expected = sorted(pad_geometry(pad) for pad in definition.Pads())
        if installed != expected:
            raise ValueError(f"The board copy of {reference} differs from its library")

        for number in range(1, 11):
            pad = footprint.FindPadByNumber(str(number))
            center_x_nm = -1425000 if number <= 5 else 1425000
            row_index = number - 3 if number <= 5 else 8 - number
            center_nm = (center_x_nm, row_index * 500000)
            if (tuple(pad.GetFPRelativePosition()) != center_nm
                    or tuple(pad.GetSize()) != (700000, 250000)
                    or pad.GetShape() != pcbnew.PAD_SHAPE_RECT):
                raise ValueError(f"{reference} pad {number} differs from the DD drawing")
        exposed = footprint.FindPadByNumber("11")
        if tuple(exposed.GetSize()) != (1650000, 2380000) or tuple(exposed.GetFPRelativePosition()) != (0, 0):
            raise ValueError(f"{reference} exposed pad differs from the DD drawing")
        stencil_windows = [pad for pad in footprint.Pads() if not pad.GetNumber() and pad.IsOnLayer(pcbnew.F_Paste)]
        if len(stencil_windows) != 4:
            raise ValueError(f"{reference} has {len(stencil_windows)} exposed-pad stencil windows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, nargs="?", default=Path(__file__).resolve().parent)
    verify_project(parser.parse_args().project)
    print("Both mounted LT3090 footprints match the DD-10 drawing and the project library.")

"""Check the two fan-tachometer branches in the saved power PCB with KiCad."""

from argparse import ArgumentParser
from pathlib import Path

import pcbnew


def verify(board_path):
    board = pcbnew.LoadBoard(str(board_path))
    board.BuildConnectivity()
    footprints = {footprint.GetReference(): footprint for footprint in board.GetFootprints()}
    resistor = footprints["F_R16"]
    if resistor.GetLayer() != pcbnew.B_Cu:
        raise ValueError("F_R16 must be on the back of the power board")

    for pin, reference, remote_pin, net in (
        ("1", "F_U3", "6", "TACH_L_BUF"),
        ("2", "F_U1", "10", "MCU_TACH_L"),
    ):
        local = resistor.FindPadByNumber(pin)
        remote = footprints[reference].FindPadByNumber(remote_pin)
        expected = "/F_fan_health_protection/" + net
        if local.GetNetname() != expected or remote.GetNetname() != expected:
            raise ValueError(f"Unexpected pad net for {net}")

        connected = board.GetConnectivity().GetConnectedItems(local)
        if not any(item.m_Uuid == remote.m_Uuid for item in connected):
            raise ValueError(f"F_R16 pin {pin} is disconnected from {reference} pin {remote_pin}")

        length = sum(
            pcbnew.ToMM(track.GetLength())
            for track in board.GetTracks()
            if track.GetNetCode() == local.GetNetCode() and not isinstance(track, pcbnew.PCB_VIA)
        )
        if net == "MCU_TACH_L" and length >= 4:
            raise ValueError(f"Receiver branch exceeds its 4 mm layout target ({length:.2f} mm)")
        print(f"F_R16 pin {pin} to {reference} pin {remote_pin}   {net}   {length:.2f} mm")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("board", nargs="?", type=Path,
                        default=Path(__file__).with_name("power_protection.kicad_pcb"))
    verify(parser.parse_args().board)

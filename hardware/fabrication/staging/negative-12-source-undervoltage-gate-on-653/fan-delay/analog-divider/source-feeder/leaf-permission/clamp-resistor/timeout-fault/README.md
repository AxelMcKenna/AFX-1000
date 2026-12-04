# E-rail timeout fault

The timeout signal now connects E_U26 pin 6 to E_U23 pin 13. KiCad 10.0.8 reopened the editable board with 240 open connections, down from 241 on the clamp-resistor parent. Every other physical pad group matched. The 48.929 mm control trace uses four 0.60 mm vias with 0.30 mm drills. The smallest included bend angle is 134.0 degrees.

One ground via moved 0.582 mm. The ground trace from P_U201 pin 2 now measures 3.565 mm at 0.30 mm wide, previously 3.733 mm at 0.25 mm wide. Every timeout layer transition has a ground stitch contacting its reference planes within 2.482 mm. A projection against the parent ground fill found continuous coverage outside the new via terminations and zero newly uncovered centerline on retained traces.

On the combined board, the timeout edits clear other fixed copper by at least 0.200838 mm and pad openings by 0.610007 mm from the nearest edited drill edge. The clamp edits clear other fixed copper by 0.208427 mm and pad openings by 0.378477 mm from the edited drill edges. All 2,095 through vias clear the surface-mount lands. Full native zone refill and board-wide DRC are pending.

[Editable project](power_protection.kicad_pro) · [Connectivity](connectivity.json) · [Return paths](return-paths.json) · [Timeout clearances](timeout-clearance.json) · [Clamp clearances](clamp-clearance.json)

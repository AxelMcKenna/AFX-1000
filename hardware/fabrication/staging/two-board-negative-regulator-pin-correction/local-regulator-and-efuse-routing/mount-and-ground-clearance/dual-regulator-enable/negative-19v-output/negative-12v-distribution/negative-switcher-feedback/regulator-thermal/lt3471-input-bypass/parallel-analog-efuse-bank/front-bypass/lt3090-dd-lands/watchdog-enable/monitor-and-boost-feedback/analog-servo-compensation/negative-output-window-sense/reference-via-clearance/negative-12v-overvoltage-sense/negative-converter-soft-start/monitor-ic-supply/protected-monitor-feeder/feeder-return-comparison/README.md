# Monitor 5 V feeder return comparison

A replacement connection between the comparator supply group and E_J3 pin 6 preserves adjacent ground beneath every retained trace assessed in the routing region, including the 21 trace sections that lost coverage in the earlier feeder. KiCad refilled all 600 zones and reopened the board with the same 199 open connections. Cutting and restoring one new via verifies the intended supply connection.

The alternative adds 82.40 mm of track across five routing layers and uses seven through vias. Its bottom-layer trace crosses the existing ANA_PG2 route on In6 near (61.96, 149.49) mm. At the crossing, 0.663 mm of centerline and 0.1723 mm² of trace area lack adjacent ground. This comparison records a routing trial. The active power layout continues to use the earlier feeder while a fully backed crossing is under review.

[Route coordinates and source fingerprint](candidate.json) · [Full-board refill](native-refill.json) · [Adjacent ground measurements](refill-fields.json) · [Cut and restore](design-groups.json) · [Fixed copper and aperture clearance](clearance.json)

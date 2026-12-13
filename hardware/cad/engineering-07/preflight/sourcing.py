"""Group unapproved sourcing suggestions, preserving the original field evidence."""

import csv
import re
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Only these exact 1% values and standard packages. Both series require application review.
RESISTORS = {
    "33R": ("33R", "33R0"),
    "33": ("33R", "33R0"),
    "100": ("100R", "1000"),
    "1k": ("1K", "1001"),
    "4.7k": ("4K7", "4701"),
    "6.8k": ("6K8", "6801"),
    "10k": ("10K", "1002"),
    "15k": ("15K", "1502"),
    "20k": ("20K", "2002"),
    "22k": ("22K", "2202"),
    "47k": ("47K", "4702"),
    "100k": ("100K", "1003"),
    "1M": ("1M", "1004"),
}
SIZES = {"R_0805_2012Metric": ("0805", "6ENF"), "R_0603_1608Metric": ("0603", "3EKF")}


def plt0805(value):
    """Vishay 60030, pp. 1–2, revision 11 May 2026. Footnote 2 excludes 250 ohms and below."""
    match = re.fullmatch(r"(\d+(?:\.\d+)?)(k?) 0[.]01% 5ppm", value)
    if not match:
        return ""
    ohms = Decimal(match[1]) * (1000 if match[2] else 1)
    if not 250 < ohms <= 260000 or ohms != int(ohms):
        return ""
    digits = str(int(ohms))
    if any(c != "0" for c in digits[3:]):
        return ""
    return f"PLT0805Z{digits[:3]}{len(digits) - 3}LST1"


def suggest(row):
    ref, pkg, value = row["ref"], row["footprint"].split(":")[-1], row["value"]
    if row["status"] == "pcb-only" and re.fullmatch(r"([ADN]_H|H_NEW|H_TOUCH)\d+", ref):
        return "mechanical", "", ""
    if row["status"] != "review":
        return row["status"], "", ""
    if "TestPoint_Pad" in pkg or ref == "G_NT1":
        return "PCB feature", "", ""
    for field in ("sch_mpn", "pcb_mpn", "value"):
        item = row[field]
        if (
            re.fullmatch(r"[A-Za-z0-9()\-./]{5,}", item)
            and re.search("[0-9]", item)
            and not item.startswith(("Header", "DaisySeed"))
        ):
            return field, item, ""
        # Require the documented part family in free text. Preserve any application hold.
        embedded = [
            word
            for word in item.split()
            if re.fullmatch(
                r"(?:C(?:0402|0603|1206|1210)C|CRCW|TNPU|TNPW|ERA6AEB|MKS2C|LT[3C1]|SRP[17]|XAL7|RG2012L|EEUFR|PSMN|TLP175|BA[ST]5|BAS116)[A-Za-z0-9.,#()/-]{3,}",
                word,
            )
        ]
        if len(embedded) == 1:
            return "embedded", embedded[0], ""
        match = re.search(r" TDK (C\d{4}[A-Z0-9]{10,})$", item)
        if match:
            return "embedded TDK", match[1], ""
    if pkg == "R_0805_2012Metric" and "_R" in ref and (code := plt0805(value)):
        return "PLT table", code, ""
    if pkg == "C_0805_2012Metric":
        if value in ("100nF 16V X7R", "100nF 25V X7R", "100nF 50V X7R"):
            return "proposed", "C0805C104K5RACTU", "GRM21BR71H104KA01L"
        if value == "100pF C0G 5%":
            return "proposed", "C0805C101J5GACTU", ""
    ohms, _, spec = value.partition(" ")
    if pkg in SIZES and spec == "1%" and ohms in RESISTORS and "_R" in ref:
        size, series = SIZES[pkg]
        rc, erj = RESISTORS[ohms]
        return "proposed", f"RC{size}FR-07{rc}L", f"ERJ-{series}{erj}V"
    return "unresolved", "", ""


def groups(rows):
    grouped = defaultdict(list)
    for row in rows:
        key = (*suggest(row), row["board"], row["value"], row["footprint"])
        grouped[key].append(row["ref"])
    for key, refs in sorted(grouped.items()):
        yield [*key, len(refs), " ".join(sorted(refs))]


if __name__ == "__main__":
    with (HERE / "parts.csv").open() as src, (HERE / "sourcing.csv").open("w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(
            [
                "evidence",
                "candidate_only",
                "alternate_only",
                "board",
                "value",
                "footprint",
                "quantity",
                "refs",
            ]
        )
        w.writerows(groups(csv.DictReader(src)))

"""Illustrate U19 and J4 from top-side board data, with separate magnifications."""


def diagram(parts):
    doc = [
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 501" width="1000" height="501" role="img" aria-labelledby="title">
<title id="title">C54 power board from above. U19 pin 1 is upper right. J4 pin 1 is leftmost.</title>
<style>text{font-family:DejaVu Sans,sans-serif;fill:#12314a;font-size:16px}.h{font-size:24px;font-weight:bold}.s{font-size:14px}.b{font-weight:bold}.white{fill:white}</style>
<rect width="1000" height="501" fill="#f1f6fa"/>
<path fill="#12314a" d="M0 0H1000V65H0Z"/>
<text x="28" y="42" class="h white">C54   /   Power board</text><text x="968" y="40" class="white" text-anchor="end">Top view   ·   two details at different scales</text>
<rect x="20" y="84" width="492" height="397" rx="12" fill="white"/>
<rect x="530" y="84" width="450" height="397" rx="12" fill="white"/>
<text x="44" y="124" class="h">U19   /   Processor switch</text>
<text x="44" y="154">TPS22953DQCR   ·   pin 1 at upper right</text>
<text x="554" y="124" class="h">J4   /   Controller power</text>
<text x="554" y="154">Board header viewed from above</text>"""
    ]
    colors = dict(
        GND="#7992a7",
        STAR5="#e89d32",
        VIN_SEED="#008575",
        PROTECTED="#aa75bc",
        REG_EN="#4281db",
        SEED_CT="#d77883",
    )

    def rect(x, y, w, h, color, r=2):
        doc.append(
            f'<rect x="{x - w / 2:.2f}" y="{y - h / 2:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{color}"/>'
        )

    def note(x, y, label, style="s"):
        doc.append(f'<text x="{x:.2f}" y="{y:.2f}" class="{style}" text-anchor="middle">{label}</text>')

    for ref in ("U19", "C40", "C41", "C42", "J4"):
        header = ref == "J4"
        scale = 36 if header else 40
        for pin, px, py, w, h, net in parts[ref]["pads"]:
            x, y = (
                (755 + (px - 40.75) * scale, 235)
                if header
                else (266 + (px - 40.85) * scale, 399 + (py - 25.65) * scale)
            )
            rect(
                x,
                y,
                w * scale,
                h * scale,
                colors.get(net, "#c6d6e1"),
                (5 if pin == "1" else 32) if header else 3,
            )
            if header:
                note(x, y + 6, pin, "b white")
                note(x, y + 64, net, "s b")
            elif ref == "U19":
                if pin == "11":
                    for offset in (-25.6, 25.6):
                        rect(x + offset, y, 43.2, 32, "#ccdae5")
                    note(x, y + 5, "GND", "s b")
                else:
                    note(x, y + (-20 if int(pin) < 6 else 31), pin)
    for x, y, label in [(144, 462, "C41 · 1 nF"), (408, 422, "C40 · 1 µF"), (170, 220, "C42 · 100 nF")]:
        note(x, y, label, "s b")
    doc.append("""<circle cx="327.6" cy="360.6" r="8" fill="#12314a"/>
<text x="554" y="352" class="b">1   Switched supply to the Seed</text>
<text x="554" y="385" class="b">3   Display supply upstream of U19</text>
<rect x="552" y="414" width="406" height="46" rx="6" fill="#fff0d7"/>
<text x="755" y="443" text-anchor="middle" class="b">Keep pins 1 and 3 separate.</text>
</svg>""")
    return ("\n".join(doc) + "\n").encode()

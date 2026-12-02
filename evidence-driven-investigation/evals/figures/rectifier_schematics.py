"""Draw simple rectifier schematics as SVG (case 9 of the evals and the circuit-from-figure example)."""
import sys

STYLE = 'stroke="#111" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"'


class Svg:
    def __init__(self, w, h):
        self.w, self.h, self.parts = w, h, []

    def line(self, *pts):
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        self.parts.append(f'<path d="{d}" {STYLE}/>')

    def text(self, x, y, s, size=17, anchor="start", weight="normal", italic=False):
        style = ' font-style="italic"' if italic else ""
        self.parts.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, Arial, sans-serif" font-size="{size}" '
                          f'text-anchor="{anchor}" font-weight="{weight}" fill="#111"{style}>{s}</text>')

    def dot(self, x, y):
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#111"/>')

    def coil(self, x, y0, turns, r, bulge):
        sweep = 1 if bulge > 0 else 0
        d = f"M{x},{y0}" + "".join(f" a{r},{r} 0 0 {sweep} 0,{2 * r}" for _ in range(turns))
        self.parts.append(f'<path d="{d}" {STYLE}/>')

    def core(self, x, y0, y1):
        self.line((x, y0), (x, y1))
        self.line((x + 7, y0), (x + 7, y1))

    def source(self, x, y, r=26):
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" {STYLE}/>')
        self.parts.append(f'<path d="M{x - 14},{y} q7,-14 14,0 q7,14 14,0" {STYLE}/>')

    def diode_right(self, x, y, label=None, below=False):
        """Anode at x, cathode at x+20, current to the right."""
        self.parts.append(f'<path d="M{x},{y - 11} L{x},{y + 11} L{x + 20},{y} Z" fill="#111" stroke="#111" stroke-width="2"/>')
        self.line((x + 20, y - 11), (x + 20, y + 11))
        if label:
            self.text(x + 10, y + (32 if below else -18), label, anchor="middle")

    def capacitor_v(self, x, ytop, ybot, label):
        mid = (ytop + ybot) / 2
        self.line((x, ytop), (x, mid - 6))
        self.line((x - 18, mid - 6), (x + 18, mid - 6))
        self.line((x - 18, mid + 6), (x + 18, mid + 6))
        self.line((x, mid + 6), (x, ybot))
        self.text(x - 26, mid - 10, "+", size=16, anchor="middle")
        self.text(x + 26, mid + 6, label)

    def resistor_v(self, x, ytop, ybot, label):
        mid = (ytop + ybot) / 2
        a, b = mid - 28, mid + 28
        self.line((x, ytop), (x, a))
        pts, n = [(x, a)], 6
        for i in range(n):
            pts.append((x + (10 if i % 2 == 0 else -10), a + (i + 0.5) * (b - a) / n))
        pts.append((x, b))
        self.line(*pts)
        self.line((x, b), (x, ybot))
        self.text(x + 18, mid + 6, label)

    def ground(self, x, y):
        self.line((x, y), (x, y + 16))
        for i, w in enumerate((16, 10, 4)):
            self.line((x - w, y + 16 + 6 * i), (x + w, y + 16 + 6 * i))

    def svg(self):
        body = "\n".join(self.parts)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}">\n<rect width="100%" height="100%" fill="#fff"/>\n{body}\n</svg>\n')


def transformer(s, top, bottom, primary_label, sec_top, sec_bottom):
    s.source(70, (top + bottom) / 2)
    s.line((70, (top + bottom) / 2 - 26), (70, top), (170, top))
    s.line((70, (top + bottom) / 2 + 26), (70, bottom), (170, bottom))
    s.coil(170, top, (bottom - top) // 20, 10, +1)
    s.core(196, sec_top - 6, sec_bottom + 6)
    s.text(18, bottom + 44, primary_label, size=15)


def center_tap(vab, f, c, rl, title):
    s = Svg(900, 390)
    s.text(18, 30, title, size=19, weight="bold")
    transformer(s, 115, 275, f"120 V rms, {f} Hz", 90, 290)
    s.coil(232, 90, 10, 10, -1)
    s.text(242, 82, "a", italic=True)
    s.text(242, 186, "c", italic=True)
    s.text(242, 316, "b", italic=True)
    s.text(258, 146, f"V<tspan baseline-shift=\"sub\" font-size=\"12\">ab</tspan> = {vab} V rms")
    s.line((232, 90), (340, 90))
    s.diode_right(340, 90, "D1")
    s.line((360, 90), (850, 90))
    s.line((232, 290), (340, 290))
    s.diode_right(340, 290, "D2", below=True)
    s.line((360, 290), (850, 290), (850, 90))
    s.dot(850, 90)
    s.line((232, 190), (640, 190))
    s.dot(480, 90); s.dot(640, 90); s.dot(480, 190); s.dot(560, 190)
    s.capacitor_v(480, 90, 190, c)
    s.resistor_v(640, 90, 190, rl)
    s.ground(560, 190)
    s.text(802, 120, "+", size=18)
    s.text(798, 146, "V<tspan baseline-shift=\"sub\" font-size=\"12\">o</tspan>")
    s.text(804, 180, "\u2212", size=18)
    return s.svg()


def half_wave(vs, f, c, rl, title):
    s = Svg(800, 340)
    s.text(18, 30, title, size=19, weight="bold")
    transformer(s, 95, 255, f"120 V rms, {f} Hz", 85, 265)
    s.coil(232, 85, 9, 10, -1)
    s.text(258, 180, f"V<tspan baseline-shift=\"sub\" font-size=\"12\">s</tspan> = {vs} V rms")
    s.line((232, 85), (340, 85))
    s.diode_right(340, 85, "D1")
    s.line((360, 85), (660, 85))
    s.line((232, 265), (660, 265))
    s.dot(480, 85); s.dot(480, 265)
    s.capacitor_v(480, 85, 265, c)
    s.resistor_v(660, 85, 265, rl)
    s.ground(400, 265)
    s.dot(400, 265)
    return s.svg()


if __name__ == "__main__":
    out = sys.argv[1]
    kind = sys.argv[2]
    args = sys.argv[3:]
    svg = center_tap(*args) if kind == "ct" else half_wave(*args)
    open(out, "w", encoding="utf-8", newline="\n").write(svg)

# Figure sources

`rectifier_schematics.py` draws the schematics of case 9 as SVG;
`render_png.js` renders them to PNG with Playwright. Only the PNG files are in
the case folder: an agent under test reads the figure, not the SVG text.

```
python rectifier_schematics.py circuit-1.svg ct 24 60 "C = 1000 µF" "R<tspan baseline-shift=\"sub\" font-size=\"12\">L</tspan> = 330 Ω" "Circuit 1"
python rectifier_schematics.py circuit-2.svg hw 18 60 "C = 470 µF" "R<tspan baseline-shift=\"sub\" font-size=\"12\">L</tspan> = 1 kΩ" "Circuit 2"
node render_png.js circuit-1 circuit-2
```

Do not copy this folder into a run folder.

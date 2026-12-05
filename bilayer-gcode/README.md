# Bilayer strip G-code for the CELLINK BIO X

G-code for two-material 4D hydrogel bilayer samples on the BIO X pneumatic printheads: strips
or cylinders (round discs), with straight-line or gyroid infill, one sample or a grid of copies.
Each material prints as one uninterrupted extrusion: lead-in lines on the bed, then its layers
with the Z step taken while still extruding, then a tail off the end. The valve opens and
closes only outside the sample, and the only interruption inside a two-material sample is the
printhead switch.

The page also prints a **speed ladder**: lines at different speeds at one fixed pressure. You
enter the measured widths and it works out the speed for your target line width.

**Sample options**

- **Shape:** a rectangular strip (length × width) or a cylinder: a round disc of a given
  diameter, as tall as the layer stack. On a disc the move from one layer to the next follows
  the rim, and each tail leaves the disc straight outward.
- **Infill pattern:** straight lines in the 0°/90° direction set for each layer, or **gyroid**.
  Gyroid lines follow the surface sin x cos y + sin y cos z + sin z cos x = 0 at each layer's
  height, with a period of two line spacings, so the infill setting still sets their average
  spacing. Their direction turns from along X to along Y through the height, so the per-layer
  directions are not used. Gyroid is meant for open infill (about 30–70 %); at 100 % the waves
  overlap where they come close.
- **Copies:** identical samples in a grid (copies along X × copies along Y), with a set gap
  between everything one copy prints, lead-ins and tails included. Each material goes into
  every copy before the printhead switches, in the same order each time, so there is still one
  switch per material change and every copy waits about the same time between materials. The
  preview numbers the copies in print order.
- **3D preview:** the 2D/3D switch above the preview shows the toolpath as shaded beads you
  can turn (drag), move (Shift+drag) and zoom (wheel), with heights stretched ×2–×10 if you
  like, so thin layers are easy to see. Playback and the layer filter work in both views.

![The page with the default 0/90/90/0 strip](screenshot.png)

## Using it

- **Online:** at your own address once it is set up (see below).
- **Offline:** open `index.html` in any browser. It is one self-contained file and loads nothing
  from the internet.
- **Keeping settings:** the page address always holds the current settings, so a bookmark or a
  shared link brings them back. The browser also remembers the last settings, and
  *Save settings file* writes them to a JSON file for your lab notebook.

## Files

| File | What it is |
|---|---|
| `index.html` | The whole web page: generator, preview, numbers. No build step, no dependencies. |
| `bilayer_strip_biox.py` | The same generator as a [FullControl](https://github.com/FullControlXYZ/fullcontrol) Python script (`pip install fullcontrol`). Same G-code for the same settings. |
| `tests/` | Checks that the page and the script still write identical G-code (needs Node.js). |
| `screenshot.png` | The picture above. |
| `.nojekyll` | Tells GitHub Pages to publish the files as they are. Optional. |

## Putting it on GitHub Pages under your domain

It is a static page: everything is computed in the visitor's browser. You need **no server and
no dynamic DNS**. Dynamic DNS is only for serving a site from your own computer when its IP
address changes.

1. Create a **public** repository on GitHub, for example `bilayer-gcode`. A free account can
   publish Pages only from public repositories; a private one needs GitHub Pro.
2. Upload the files: *Add file → Upload files*, drag them in, *Commit changes*.
3. *Settings → Pages → Build and deployment*: Source **Deploy from a branch**, branch `main`,
   folder `/ (root)`, *Save*. After a minute or two the page is at
   `https://<your-user>.github.io/bilayer-gcode/`.
4. Point your domain at it, at your domain registrar's DNS settings:
   - **A subdomain** such as `gcode.example.cz` (simplest): add a `CNAME` record, name `gcode`,
     value `<your-user>.github.io`.
   - **The bare domain** `example.cz`: add four `A` records with the values `185.199.108.153`,
     `185.199.109.153`, `185.199.110.153` and `185.199.111.153`. For IPv6, add `AAAA` records
     `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153` and `2606:50c0:8003::153`.
5. Back in *Settings → Pages*, type the domain under *Custom domain* and save. GitHub adds a
   `CNAME` file to the repository; keep it. Once the DNS check passes, tick *Enforce HTTPS*.
   DNS changes can take up to a day to spread.

GitHub recommends verifying the domain in your account settings (*Settings → Pages → Add a
domain*) before adding it to the repository, so nobody else can claim it.

If your domain already has ordinary web hosting, you can skip GitHub and upload `index.html`
there instead, for example as `/gcode/index.html`.

## What the G-code assumes

- `G1 … E1` opens the valve of a pneumatic printhead for that move; `G1` without `E` is a travel
  move. `T0`, `T1` and `T2` select printheads 1, 2 and 3. Units are mm, coordinates absolute.
- X0 Y0 is the point calibrated on the BIO X, and the strip is centred there unless you set an
  offset. Z0 is the nozzle touching the surface.
- Pressure is not in the G-code; it is set on the printer.
- Dry-run once without a cartridge before the first real print.

## Changing the code

The generator in `index.html` sits between `// <generator>` and `// </generator>` and is a line
by line port of `bilayer_strip_biox.py`, down to Python's rounding. If you change the toolpath
in one, change the other the same way and run:

```
python tests/check_same_gcode.py
```

It compares both on a few hundred settings, including rounding edge cases, and exits with an
error if any G-code differs. If you only ever use one of the two, you can delete the other and
the `tests` folder.

| Page setting | Python parameter |
|---|---|
| Shape, Length, Width, Diameter | `SHAPE` (`"rect"` or `"disc"`), `LENGTH`, `WIDTH`, `DIAMETER` |
| Copies along X and Y, Gap between copies | `COPIES_X`, `COPIES_Y`, `COPY_GAP` |
| Line width, Infill pattern, Infill, Shift every other layer | `LINE_WIDTH`, `PATTERN` (`"lines"` or `"gyroid"`), `INFILL`, `STAGGER` |
| Layer height, First layer nozzle height | `LAYER_HEIGHT`, `FIRST_LAYER_Z` |
| Layer stack | `LAYERS` |
| Materials: printhead, speed, lead-in | `MATERIALS` (`tool`, `speed`, `lead_in`) |
| Gap from sample to lead-in, Lead-in pass spacing | `LEAD_IN_OFFSET`, `LEAD_IN_PITCH` |
| Tail past the last line, Move after the valve closes | `LEAD_OUT`, `WIPE` |
| Sample centre, Travel speed, Safe height | `CENTER`, `TRAVEL_SPEED`, `Z_SAFE` |
| Start and end G-code, Keep comments | `START_GCODE`, `END_GCODE`, `COMMENTS` |
| Speed ladder settings | `LADDER_MATERIAL`, `LADDER_SPEEDS`, `LADDER_LINE_LENGTH`, `LADDER_PITCH` |
| Swelling strain difference, Modulus ratio | `MISMATCH_STRAIN`, `E_RATIO` |

## Licence

MIT, see [LICENSE](LICENSE).

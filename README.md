# boredcoat.cz

Osobní web Matěje Janků. Úvodní stránka domény [boredcoat.cz](https://boredcoat.cz), hostovaná na GitHub Pages.

## Obsah

- [Struktura](#struktura)
- [Projekty](#projekty)
  1. [Fázové rovnováhy](#p-fazove-diagramy) · [otevřít](https://boredcoat.cz/fazove-diagramy/) · [složka](fazove-diagramy/)
  2. [Kovy II](#p-kovy-ii) · [otevřít](https://boredcoat.cz/kovy-ii/) · [složka](kovy-ii/)
  3. [4D generátor](#p-bilayer-gcode) · [otevřít](https://boredcoat.cz/bilayer-gcode/) · [složka](bilayer-gcode/)
     - [Using it](#p-bilayer-gcode-using)
     - [Files](#p-bilayer-gcode-files)
     - [What the G-code assumes](#p-bilayer-gcode-assumes)
     - [Changing the code](#p-bilayer-gcode-code)
     - [Licence](#p-bilayer-gcode-licence)

## Struktura

| Soubor | Účel |
|---|---|
| `index.html` | úvodní stránka (jeden soubor, bez závislostí) |
| `CNAME` | vlastní doména pro GitHub Pages, **nemazat** |
| `README.md` | tento popis |
| [`fazove-diagramy/`](fazove-diagramy/) | [Fázové rovnováhy](#p-fazove-diagramy): interaktivní 3D fázové diagramy podle kurzu FCH VUT v Brně, zveřejněné se svolením garanta, běží na `boredcoat.cz/fazove-diagramy/` (**mimo licenci MIT**) |
| [`kovy-ii/`](kovy-ii/) | [Kovy II](#p-kovy-ii): kartičky a písemka nanečisto na zkoušku z předmětu Kovy II (FCH VUT v Brně), postup se ukládá v prohlížeči, běží na `boredcoat.cz/kovy-ii/` (texty a obrázky **mimo licenci MIT**) |
| [`bilayer-gcode/`](bilayer-gcode/) | [4D generátor](#p-bilayer-gcode): G-code pro dvouvrstvé hydrogelové vzorky, pásky i válce, s výplní z čar nebo gyroidu, i víc kopií najednou (CELLINK BIO X), běží na `boredcoat.cz/bilayer-gcode/` |

Další projekty se přidávají jako podsložky, např. `boredcoat.cz/nazev-projektu/`. Každý nový projekt dostane řádek v tabulce, položku v obsahu a vlastní sekci pod [Projekty](#projekty).

## Projekty

Popisy převzaté z README jednotlivých projektů, v pořadí jako na úvodní stránce.

<a name="p-fazove-diagramy"></a>

### 1. Fázové rovnováhy

[Otevřít na webu](https://boredcoat.cz/fazove-diagramy/) · složka [`fazove-diagramy/`](fazove-diagramy/) · [licence](fazove-diagramy/LICENCE) · verze 1.2 (16. 12. 2026)

Interaktivní výuková stránka o fázových diagramech podle kurzu **Fázové rovnováhy anorganických
materiálů (MC_FRAM 26/27Z)** na Fakultě chemické VUT v Brně. Autoři kurzu: prof. Ing. Petr Ptáček, Ph.D.,
doc. Ing. František Šoukal, Ph.D. (garant) a Ing. Tomáš Solný, Ph.D. Zveřejněno se svolením garanta.
Interaktivní zpracování: Matěj Janků s pomocí nástroje Claude.

**Témata**

- binární eutektikum, binární sloučeniny a tuhé roztoky
- složení v ternárním diagramu, ternární systémy (2D, izotermní řezy, 3D hranol), ternární sloučenina
- krystalizace krok za krokem, čáry a body v diagramu, Dahlův trojúhelník
- ternární tuhé roztoky, Van't Hoffovy diagramy
- kvaternární systémy (tetraedr, rozložená síť)
- reálný systém MgO–Al₂O₃–SiO₂
- teorie ke zkoušce: chemický potenciál a fázové pravidlo, Clapeyronova a Clausiova–Clapeyronova rovnice,
  přeměny 1. a 2. řádu, modifikační přeměny, tepelný rozklad, transportní reakce,
  Le Chatelierova–Schröderova rovnice
- Ellinghamovy (Richardsonovy) diagramy: stálost oxidů, tlak kyslíku p*(O₂), redukce vodíkem, CO,
  uhlíkem (Boudouardova reakce) i kovem, stupnice H₂/H₂O a CO/CO₂ s pravítkem; čáry ze skutečných
  termodynamických dat (NIST-JANAF, NBS)
- mód učení: průvodce pro začátečníky s úkoly, teorií ke zkoušce a zkouškou nanečisto

Každá sekce má vlastní adresu, např. `boredcoat.cz/fazove-diagramy/#ternarni-systemy`.

**Soubory**

| Soubor | Účel |
|---|---|
| `index.html` | celá stránka v jednom souboru (2D diagramy na canvasu, 3D přes three.js) |
| `hero.jpg`, `hero.mp4` | pozadí úvodu (obrázek a video) |
| `vendor/three-r128.min.js` | knihovna three.js r128, licence MIT |
| `vendor/fonts.css`, `vendor/fonts/` | písma Inter a Space Grotesk, SIL Open Font License |
| `LICENCE` | podmínky použití obsahu |

Stránka nenačítá nic z cizích serverů a funguje i offline, včetně 3D (potřebuje WebGL). Vyžaduje
aktuální prohlížeč: Chrome nebo Edge 123+, Firefox 120+, Safari 17.5+.

**Licence:** obsah složky **nespadá pod licenci MIT** z kořene repozitáře. Vychází z výukových
materiálů kurzu a nesmí se kopírovat, upravovat ani dále šířit bez písemného svolení garanta,
viz [`fazove-diagramy/LICENCE`](fazove-diagramy/LICENCE). Výjimkou jsou knihovny ve `vendor/`,
které mají vlastní licence.

[↑ zpět na obsah](#obsah)

<a name="p-kovy-ii"></a>

### 2. Kovy II

[Otevřít na webu](https://boredcoat.cz/kovy-ii/) · složka [`kovy-ii/`](kovy-ii/) · verze 1.0 (26. 12. 2026)

Učení na písemnou zkoušku z předmětu **Kovy II** na Fakultě chemické VUT v Brně. Vychází ze slovníku
pojmů k předmětu (131 hesel). Texty jsou přeformulované a obrázky nově nakreslené, není to oficiální
materiál předmětu. Vytvořil Matěj Janků s pomocí nástroje Claude.

**Části stránky**

- **Učení:** kartičky se všemi pojmy v 11 tématech. Po odkrytí odpovědi se odškrtává, co v ní zaznělo,
  a podle známky (nevím, zhruba, umím) se pojem vrátí ještě týž den, nebo až za 1 až 30 dní. Po zadání
  data zkoušky se nové pojmy rozloží tak, aby se všechno naposledy zopakovalo v posledních třech dnech.
- **Písemka:** vylosuje 3, 5 nebo 10 pojmů, odpovědi se píšou na stránku nebo na papír a opravují se
  podle seznamu bodů.
- **Test:** otázky s výběrem odpovědi, u každé je hned vysvětlení.
- **Diagramy:** Fe–Fe₃C s popisem po klepnutí a slepou mapou, TTT diagram a další obrázky.
- **Slovník:** všechny pojmy s vyhledáváním, funguje i bez diakritiky.

Kde se podklady rozcházejí mezi sebou nebo s literaturou (třeba teplota A₄), je u pojmu poznámka.

**Ukládání postupu**

Postup je jen v `localStorage` prohlížeče, každý má svůj a nikam se neposílá. Na jiné zařízení se
přenáší odkazem nebo QR kódem (Učení, část „uložený postup“).

**Soubory**

| Soubor | Účel |
|---|---|
| `index.html` | celá stránka v jednom souboru včetně písem, bez závislostí |
| `sw.js` | uloží stránku po prvním otevření, aby fungovala i bez signálu; se signálem se vždy načte nová verze |

**Úpravy obsahu**

Pojmy jsou v `index.html` pod komentářem `POJMY`, otázky do testu pod `OTÁZKY DO RYCHLÉHO TESTU`.
Číslo pojmu `n` se nesmí měnit ani použít znovu, je na něj navázaný uložený postup všech uživatelů.

**Licence:** kód stránky MIT. Texty a obrázky vycházejí z výukového materiálu předmětu a pod MIT
**nespadají**. Vložená písma Commissioner a JetBrains Mono mají licenci SIL OFL 1.1.

[↑ zpět na obsah](#obsah)

<a name="p-bilayer-gcode"></a>

### 3. 4D generátor

[Otevřít na webu](https://boredcoat.cz/bilayer-gcode/) · složka [`bilayer-gcode/`](bilayer-gcode/) · [původní README](bilayer-gcode/README.md)

**Bilayer strip G-code for the CELLINK BIO X**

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

![The page with the default 0/90/90/0 strip](bilayer-gcode/screenshot.png)

<a name="p-bilayer-gcode-using"></a>

#### Using it

- **Online:** [boredcoat.cz/bilayer-gcode/](https://boredcoat.cz/bilayer-gcode/).
- **Offline:** open `bilayer-gcode/index.html` in any browser. It is one self-contained file and
  loads nothing from the internet.
- **Keeping settings:** the page address always holds the current settings, so a bookmark or a
  shared link brings them back. The browser also remembers the last settings, and
  *Save settings file* writes them to a JSON file for your lab notebook.

<a name="p-bilayer-gcode-files"></a>

#### Files

| File | What it is |
|---|---|
| [`index.html`](bilayer-gcode/index.html) | The whole web page: generator, preview, numbers. No build step, no dependencies. |
| [`bilayer_strip_biox.py`](bilayer-gcode/bilayer_strip_biox.py) | The same generator as a [FullControl](https://github.com/FullControlXYZ/fullcontrol) Python script (`pip install fullcontrol`). Same G-code for the same settings. |
| [`tests/`](bilayer-gcode/tests/) | Checks that the page and the script still write identical G-code (needs Node.js). |
| [`screenshot.png`](bilayer-gcode/screenshot.png) | The picture above. |

*Na boredcoat.cz běží jako podsložka tohoto repozitáře, takže vlastní repozitář ani nastavení DNS nepotřebuje. Obecný návod na zveřejnění pod jinou doménou je v [původním README](bilayer-gcode/README.md).*

<a name="p-bilayer-gcode-assumes"></a>

#### What the G-code assumes

- `G1 … E1` opens the valve of a pneumatic printhead for that move; `G1` without `E` is a travel
  move. `T0`, `T1` and `T2` select printheads 1, 2 and 3. Units are mm, coordinates absolute.
- X0 Y0 is the point calibrated on the BIO X, and the strip is centred there unless you set an
  offset. Z0 is the nozzle touching the surface.
- Pressure is not in the G-code; it is set on the printer.
- Dry-run once without a cartridge before the first real print.

<a name="p-bilayer-gcode-code"></a>

#### Changing the code

The generator in `index.html` sits between `// <generator>` and `// </generator>` and is a line
by line port of `bilayer_strip_biox.py`, down to Python's rounding. If you change the toolpath
in one, change the other the same way and run:

```
python bilayer-gcode/tests/check_same_gcode.py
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

<a name="p-bilayer-gcode-licence"></a>

## Licence
- Kód webu a `bilayer-gcode/`: MIT, viz [LICENSE](LICENSE).
- `fazove-diagramy/`: **mimo licenci MIT.** Obsah vychází z materiálů kurzu FCH VUT
  a je použit se svolením garanta, viz [fazove-diagramy/LICENCE](fazove-diagramy/LICENCE).
  Knihovny ve `fazove-diagramy/vendor/` mají vlastní licence (three.js: MIT, písma: SIL OFL).
- `kovy-ii/`: kód stránky MIT. Texty a obrázky **mimo licenci MIT**, vycházejí ze slovníku pojmů
  k předmětu Kovy II (FCH VUT). Vložená písma Commissioner a JetBrains Mono: SIL OFL 1.1.

[↑ zpět na obsah](#obsah)

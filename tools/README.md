# tools

Scripts that generated this design (run in Linux with KiCad 7.0.11 and its Python module `pcbnew`).
Paths inside the scripts point to the build folder used when the design was made.

1. `conv_stamp.py` — copies the Stamp-P4 pads from M5Stack's footprint into a KiCad 7 footprint
2. `assign.py` — picks which Stamp-P4 pin drives which signal, from the part positions in `place.py`
3. `make_sch2.py` — writes the schematic from `design.py`: an overview page and one page per block
4. `make_pcb.py` — places the footprints (`place.py`) and sets the nets
5. `route_loop.py` → `route.py` + `astar.c` — routes the board on a 0.1 mm grid (A* search), adds GND vias
6. `finalize2.py` — GND copper pours, silkscreen (pixel font, dither strip, icon, QR code), design rule check
7. `stackup.py` — board stackup: matte black solder mask, white silkscreen, ENIG
8. `touchup.py` — moves the J1 label and points the 3D models to the KiCad 10 library names
9. `render.py` — flat board pictures, from layer SVGs:
   `kicad-cli pcb export svg --layers <layer>,Edge.Cuts --exclude-drawing-sheet --page-size-mode 2 --black-and-white`
10. `layout.py` — board drawings, from `--layers F.Cu,F.SilkS,Edge.Cuts` and `--layers B.Cu,B.SilkS,Edge.Cuts --mirror` (same options, in color)
11. `logo/mk.py` — turns the icon into 1-bit dots (Floyd–Steinberg); the results are `logo/*.npy`

Gerbers: `kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts`
and `kicad-cli pcb export drill --excellon-separate-th`.

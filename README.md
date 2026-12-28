# haruka_apps RETRO GAME POCKET (rev 0.3)

**An unofficial handheld game board for [Pyxel](https://github.com/kitao/pyxel), the retro game engine for Python.**

**[Try it in the browser](https://harukaappscreate.github.io/retro-game-pocket/)** (English / 日本語): press the buttons of the board with your fingers or the keyboard.

![Drawing a hero, making a tune, playing it, turning the board over, taking it apart](images/play.gif)

The page is a picture of what the board is for. Draw a hero of 16 x 16 dots, make a tune of 16 notes, and the tune becomes the path you
run on: high notes are high blocks, rests are gaps. **These three programs exist only in the page.** They are written in JavaScript, they do
not use Pyxel, and they are not firmware for the board.

![front and back](images/render_both.png)

Built around the **M5Stack Stamp-P4** (ESP32-P4) module — the same chip family as the M5Stack Tab5,
where Pyxel's Rust core already runs ([pyxel-tab5](https://github.com/harukaappscreate/pyxel-tab5)).
Entry for **Retro Board Jam 2026** (fabPlane).

> **This is an unofficial project. It is not affiliated with Pyxel, its author, M5Stack, or fabPlane.**
> **This board has not been manufactured or tested yet.** Use at your own risk. No warranty.

## Pictures

| 3D (top) | 3D (bottom) |
|---|---|
| ![3D top](images/3d_top.png) | ![3D bottom](images/3d_bottom.png) |

![3D view](images/3d_angle.png)

The 3D pictures were rendered with KiCad 10 (`kicad-cli pcb render --use-board-stackup-colors`) without the LCD module.
The microSD socket, the JST connectors, the inductor and the amplifier are shown without 3D bodies:
their 3D models were not found in the KiCad 10 library that was used.

| Board drawing (front copper) | Board drawing (back copper) |
|---|---|
| ![layout front](images/layout_front.png) | ![layout back](images/layout_back.png) |

Schematic overview (the first page of [the schematic](retro-game-pocket-schematic.pdf)):

![schematic overview](images/schematic_overview.png)

## What is on the board

| Part | What it does |
|---|---|
| M5Stack Stamp-P4 (U1) | ESP32-P4, 16 MB flash, 32 MB PSRAM. Its own USB-C is used for programming and charging |
| 2.8" SPI LCD socket (J2) | 1x14 pin socket for the common ILI9341 240x320 module (MSP2807 size). Four M3 holes match the module, so it can sit on spacers. Q2 switches the backlight |
| 10 buttons | D-pad, A / B / X / Y, START, SELECT (6 x 6 mm tact switches) |
| MAX98357A (U5) | I2S class-D amplifier. An 8 Ω 1 W speaker plugs into J3 (JST-PH 2-pin) |
| microSD (J4) | 4-bit SD bus with card detect, for games and data |
| 1S LiPo battery (J1) | JST-PH 2-pin. Charged by MCP73831 (500 mA) from the Stamp-P4's USB-C. **Without USB, Q3 protects the board if the battery connector is wired the other way. With USB plugged in, it does not** (see [Building one](#building-one), step 7) |
| Power | POWER switch → MT3608 boost (5.1 V) → Stamp-P4 VIN. AP2112K 3.3 V for the LCD and microSD |
| Test points (TP1–TP5) | BAT, 5V1, SYS 5V, 3V3, GND — for checking the power rails on a new board |
| EXT (J5) | 3V3, GND, I2C (SCL/SDA), UART (TX/RX) |

Board: 92 x 140 mm, 2 layers, 1.6 mm. Suggested finish: **matte black solder mask, white silkscreen, ENIG** (set in the board stackup).

Silkscreen: a pixel-font title, a 16-step dither strip, and dithered pictures of haruka_apps's icon (small on the front, large on the back).
The back also has a QR code to this repository and a marked place for the battery.

### Power path

- The Stamp-P4 joins **VIN** (pin 14) and its own USB 5 V with two ideal diodes (CH213K) into **SYS_5V** (pin 39).
  This is from M5Stack's schematic of the Stamp-P4.
- USB plugged in: 5V_USB_IN (pin 15) charges the battery. Q1 turns the boost converter off, so the board runs from USB.
- USB unplugged, POWER on: battery → Q3 → POWER switch → MT3608 (5.1 V) → VIN.
- When USB is plugged in, the board turns on even if the POWER switch is off.

## Building one

Nobody has built it yet, so take this as the plan. No soldering by hand is planned: the factory places the parts, and the rest is
plugged in. All parts are on the front.

1. **Order the board with assembly.** Upload `fab/retro-game-pocket-gerbers.zip`: 2 layers, 92 x 140 mm, 1.6 mm, matte black
   solder mask, white silkscreen, ENIG. The parts list is `fab/retro-game-pocket-bom.csv`, the places are in
   `fab/retro-game-pocket-cpl.csv`. Check in the preview that the polarized parts are turned the right way: D1 to D3 and the chips.
2. **The Stamp-P4 (U1)** is M5Stack's S013. Ask the factory to buy it, or send them one. The parts list calls it "consigned".
3. **Buy what the factory does not place:** a 2.8" SPI LCD module (ILI9341, MSP2807 size, with its pins already soldered),
   4 M3 spacers of about 11 mm with screws, a 1S LiPo battery **with a protection circuit** and a 2-pin JST-PH plug, an 8 Ω 1 W
   speaker with the same plug, a microSD card.
4. **Check the power first**, without display and battery: plug USB-C into the Stamp-P4. The green PWR light goes on. Measure at the
   test points against GND: SYS is about 5 V, 3V3 is 3.3 V.
5. **Display:** unplug USB. Compare the names of the module's pins with the list below, push it into J2 with pin 1 at the mark
   "PIN 1", and fix it with the spacers. Measure your module before you buy them.
6. **Speaker:** plug it into J3 (SPK).
7. **Battery:** unplug USB and set POWER to off. The plug must have + at pin 1 of J1; not all batteries on sale do. Check it with a
   meter before you plug it in.
   - Then measure BAT against GND, still without USB: 3 to 4.2 V is right. If there is nothing, the battery is empty or the
     wrong way round: take it out.
   - **Do not plug in USB before BAT is right.** Without USB, Q3 keeps a battery that is the wrong way round away from the board. With
     USB, the voltage of the charger opens Q3, and the battery is connected the wrong way round.
   - Stick the battery on the marked place on the back. Set POWER to ON: 5V1 is about 5.1 V. With USB plugged in, the battery is
     charged and the red CHG light is on.
8. **Firmware:** there is none yet. The board's pins are in the next chapter, and its base will be
   [pyxel-tab5](https://github.com/harukaappscreate/pyxel-tab5). For programming, use the USB-C of the Stamp-P4: hold BOOT, press
   RESET, let go of BOOT.

J2 expects, from pin 1: VCC, GND, CS, RESET, DC, SDI (MOSI), SCK, LED. The other pins of the module are not needed.

## Pin map (for firmware)

| Stamp-P4 pin | Name | Net |
|---|---|---|
| 1 | LPG15 | LCD_BL_N |
| 2 | LPG14 | LCD_CS |
| 3 | LPG12 | BTN_UP |
| 4 | LPG11 | LCD_RST |
| 5 | LPG10 | LCD_DC |
| 6 | LPG9 | LCD_MOSI |
| 7 | LPG8 | LCD_SCK |
| 8 | LPG7 | BTN_DOWN |
| 9 | LPG1 | BTN_LEFT |
| 10 | G50 | BAT_ADC |
| 13 | GND | GND |
| 14 | VIN | VBOOST |
| 15 | 5V_USB_IN | VBUS_5V |
| 20 | G23 | SD_D1 |
| 21 | G22 | SD_DET |
| 22 | G21 | BTN_X |
| 23 | G20 | SD_CLK |
| 24 | G19 | BTN_B |
| 25 | G18 | BTN_A |
| 26 | G17 | EXT_SCL |
| 27 | G16 | EXT_SDA |
| 29 | LPG13 | I2S_BCLK |
| 30 | G37_U0TX | U0_TX |
| 31 | G39 | I2S_DOUT |
| 32 | G38_U0RX | U0_RX |
| 34 | CHIP_EN | CHIP_EN |
| 35 | LPG5 | AMP_SD |
| 36 | G35_BOOT | BOOT |
| 37 | LPG2 | I2S_LRCK |
| 38 | GND | GND |
| 39 | SYS_5V | SYS_5V |
| 42 | GND | GND |
| 46 | G32 | BTN_RIGHT |
| 49 | G41 | BTN_START |
| 50 | G33 | SD_CMD |
| 51 | G31 | SD_D2 |
| 52 | G28 | SD_D0 |
| 53 | G30 | SD_D3 |
| 54 | G29 | BTN_Y |
| 55 | G52 | BTN_SELECT |

The pin map was assigned by a script so that the wires are short. All GPIOs go through the ESP32-P4 GPIO matrix.
Strapping pins G34 and G36 are not used. G35 is only used for the BOOT button.

## Files

| File | Contents |
|---|---|
| `retro-game-pocket.kicad_pro`, `*.kicad_sch`, `.kicad_pcb` | KiCad project. The schematic has 8 pages: an overview and one page per block |
| `lib/` | Stamp-P4 symbol and footprint |
| `retro-game-pocket-schematic.pdf` | Schematic (PDF) |
| `fab/retro-game-pocket-gerbers.zip` | Gerber and drill files |
| `fab/retro-game-pocket-bom.csv`, `fab/retro-game-pocket-cpl.csv` | Parts list and part positions for assembly |
| `docs/`, `web/` | The page to try in the browser, and what it is made from ([web/README.md](web/README.md)) |
| `images/` | Pictures |
| `checks/` | ERC and DRC reports from KiCad 10 |
| `tools/` | The scripts that generated this design |

## How AI was used

haruka_apps chose the idea ("a Pyxel handheld with a battery, using the ESP32-P4 that already runs Pyxel"), the name, the look,
the requirements and the tools, and checked the results in KiCad 10. An AI assistant (Claude) did the design work:

- Read the Stamp-P4 pin map and schematic from M5Stack's documents, and the LCD module drawing, and picked the parts.
- Wrote Python scripts that generate the schematic and the board (`tools/`).
- Routed the board with a small A* router it wrote for this project (`tools/astar.c`, `tools/route.py`),
  then ran KiCad's design rule check from a script.
- Wrote the page in `web/`, and tested it with a browser run by a script.
- Turned the icon into 1-bit dots (Floyd–Steinberg) and drew the pixel font, the dither strip and the QR code as silkscreen.

What we learned:

- A schematic made only from net labels is easy to generate and check, but hard to read.
  Splitting it into one page per block, with short wires, ground symbols and an overview page, made it much easier to follow.
- The first routing attempts failed around the 0.5 mm pitch amplifier. Two things fixed it:
  placing the part so its pads sit on the routing grid, and routing the nets that failed first on the next try.
- Assigning the module's pins from the part positions (instead of by hand) removed most of the wire crossings.
- KiCad 10 renamed one footprint (`SW_SPST_PTS645` → `SW_SPST_PTS645Sx43SMTR92`) and was stricter about thermal spokes.
  Opening the design in the newest KiCad early found both.
- `kicad-cli pcb render` uses the colors of its preset, not the board's black solder mask,
  unless `--use-board-stackup-colors` is given.

## Checks done so far

- Netlist from the schematic matches every pad on the board (271 pads).
- KiCad 7.0.11 DRC (script): 0 clearance errors, 0 unconnected pads. Remaining warning: the POWER switch lever goes past the board edge (on purpose).
- KiCad 10 (rev 0.3, run by haruka_apps): ERC 0 errors, DRC 0 errors and 0 unconnected pads.
  The warnings are listed in `checks/`: symbols and footprints that differ from the KiCad 10 library copies,
  the amplifier's center pad type, and the POWER switch lever.
- Not done yet: a printed prototype, firmware.

## Things to check before ordering

- The pin order of your 2.8" LCD module (this board expects VCC, GND, CS, RESET, DC, SDI, SCK, LED, ...).
- The card entry side of the microSD socket (Molex 104031-0811).
- That the Stamp-P4 pads match your module (taken from M5Stack's footprint).

## License

MIT License, Copyright (c) 2026 haruka_apps. See `LICENSE`.
Third-party notices are in `THIRD_PARTY_NOTICES.md`.

---

## 日本語

**haruka_apps RETRO GAME POCKET** は、Python のレトロゲームエンジン [Pyxel](https://github.com/kitao/pyxel) 用の、**非公式**の携帯ゲーム機の基板です。
M5Stack の **Stamp-P4**（ESP32-P4）を使います。Tab5 と同じ ESP32-P4 なので、Pyxel の Rust コアの移植（[pyxel-tab5](https://github.com/harukaappscreate/pyxel-tab5)）を土台にファームを作る予定です。

**[ブラウザで触れるページ](https://harukaappscreate.github.io/retro-game-pocket/)**（日本語ボタンつき）：主人公を描いて、16 音の曲を作ると、その曲がそのまま走る道になります。
この 3 つの遊びはページの中だけのもので（JavaScript、Pyxel は使っていません）、基板のファームウェアではありません。

> Pyxel・作者・M5Stack・fabPlane とは関係のない、非公式のものです。**まだ製造も動作確認もしていません。** 無保証です。

- 液晶：2.8 インチ SPI（ILI9341、MSP2807 の大きさ）のモジュールを差して、M3 のスペーサー 4 本で固定
- ボタン 10 個、スピーカー用アンプ、microSD、1S LiPo 電池と充電
- 電池のコネクタが逆向きのときの保護つき（Q3）。**ただし、USB をつないでいるときは守れない**ので、電池の向きを確かめるまで USB をつながない（上の「Building one」の 7）。電源を確かめる点（TP1〜TP5）つき
- はんだ付けなしで組み立てられるようにした（基板屋さんの組み立てを使う）。手順は上の英語の「Building one」にある。ファームウェアはまだ無い
- 見た目：マットブラックの基板に白いシルク。ドット文字のタイトル、16 段の網目、haruka_apps のアイコン、裏にこのページへの QR コード
- 回路図と基板は AI（Claude）がスクリプトで作り、配線も自作の配線プログラムで引きました。アイデア・名前・見た目・条件は haruka_apps が決めて、KiCad 10 で確認しました

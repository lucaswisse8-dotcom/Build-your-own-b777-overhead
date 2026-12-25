# Build Your Own Boeing 777 Overhead Panel

![Boeing 777 overhead panel](images/b777fulloverhead.jpg)

A complete, open, fan-made project to build a replica of the Boeing 777 overhead panel.
This repository contains all the 3D print files, PCB designs, CAD source files, build manuals, part lists and shopping lists that you need to make your own.

> **Status:** complete. All parts are designed, documented and ready to build.

---

## What is this project?

The overhead panel is one of the most iconic parts of a Boeing 777 cockpit.
This project recreates it as a table-top or simulator panel with real switches, real illuminated Korry buttons and real indicator lamps.

The project is built around three ideas:

- **Printable:** all mechanical parts are designed for 3D printing.
- **Modular:** every panel, button and lamp is a separate part. You can print, build and repair them one by one.
- **Documented:** every part has a CAD source file, manufacturing files and a place in the build manual.

This is what one panel looks like:

![One overhead panel](images/one_panel.jpeg)

---

## Features

- **12 overhead panels** with 3D print files, including ADIRU/PFC, air conditioning, anti-ice/lights, bleed/press, cargo fire/engine, electrical, emergency window heat, fuel, hydraulic, passenger signs/lights and both wipers.
- **Frame** made from 31 numbered frame parts, plus a combined print plate for the complete frame.
- **Korry buttons** with 3D printed housings and caps (ON, ON/OFF, striped ON and lighting options) and a dedicated PCB per button.
- **Indicator lamp boards** for the annunciator lights.
- **Korry driver board** that connects the buttons to your controller (16 buttons per board).
- **Ready-to-use manufacturing files:** Gerber files for PCB fabrication, pick-and-place and BOM files for assembly, and 3MF project files for printing.
- **Build manual** for the overhead frame, with step-by-step drawings and frame numbering.
- **Complete sourcing lists:** an electronic parts order list with prices and links, and a shopping list for switches, wire, filament, tools and consumables.

---

## Repository structure

```
Boeing 777 project/
├── Overhead/
│   ├── overhead_design.sc            # SolidCraft CAD source of the overhead panel and frame
│   ├── build-manual-frame.pdf        # Build manual for the overhead frame
│   ├── frame-numbering.svg           # Numbering drawing of all frame parts
│   ├── manual-source/                # Source scripts and data for the build manual
│   └── print/
│       ├── *_panel.3mf               # 3D print files for the 12 overhead panels
│       ├── all_panels_*.3mf          # Complete panel set (per sheet or front/bottom)
│       └── frame/                    # 3D print files for the 31 frame parts
├── Korry button/
│   ├── cad/                          # SolidCraft CAD and STEP files
│   ├── kicad/                        # KiCad PCB project
│   ├── fabrication/                  # Gerbers and fabrication files
│   └── print/                        # 3D print files for housings and caps
├── Indicator lamp/
│   ├── cad/                          # STEP files
│   ├── kicad/                        # KiCad PCB project
│   └── fabrication/                  # Gerbers
├── Korry driver/
│   ├── kicad/                        # KiCad PCB project
│   └── fabrication/                  # Gerbers, BOM and pick-and-place files (also JLCPCB)
├── knobs/                            # STL and 3MF files for the rotary knobs
├── Parts order list.xlsx             # Electronic component order list with prices and links
└── Shopping list.xlsx                # Switches, wire, filament, tools and consumables
```

---

## 3D printing

All parts are designed to be printed on a common desktop FDM printer.
The included 3MF files are prepared for a Bambu Lab A1 build volume, but the STL/3MF geometry can be used on other printers.

| Part | Material | Colour |
|---|---|---|
| Frame parts | PETG | Black |
| Overhead panels | PLA | White and Boeing brown |
| Korry buttons, caps and knobs | PLA | Black, white and Boeing brown |

**Tip:** use a smooth build plate (for example smooth PEI or glass) to get flat, even panel surfaces.
A rough or textured plate leaves a visible pattern on the front of the panels.

---

## Electronics and PCBs

- **Korry button PCB:** one small board per button with an LED and switch connection.
- **Indicator lamp PCB:** board for the annunciator lamps.
- **Korry driver PCB:** connects 16 buttons per board to your controller.

Each KiCad project contains the schematic, PCB layout, footprints and 3D models.
The `fabrication` folders contain Gerber files, drill files, BOM and pick-and-place data ready for PCB manufacturers such as JLCPCB.

The `Parts order list.xlsx` contains the components, prices and order links.
The `Shopping list.xlsx` contains the remaining hardware: toggle switches (11× 2-position, 5× 3-position), 6 potentiometers, rotary encoders with push button, switch guards, 26 AWG wire in four colours, PETG/PLA filament, soldering tools, heat shrink, solder paste and connectors.
Estimated cost of the non-printed parts is around **€400**, excluding a 3D printer.

---

## Build manual

The build manual for the overhead frame is available as [`Overhead/build-manual-frame.pdf`](Overhead/build-manual-frame.pdf).
It contains 19 pages with step-by-step drawings, part positions and frame numbering.
The source files are in `Overhead/manual-source/` (Python scripts, bolt data and rendering helpers).

---

## CAD source files

The main overhead panel and frame design is made in **SolidCraft** and saved as `Overhead/overhead_design.sc`.
The Korry button parts are also available as SolidCraft files and as STEP files.
STEP files can be opened in most CAD programs such as Fusion 360, FreeCAD, Onshape and SolidWorks.

---

## Getting started

1. Read `Shopping list.xlsx` and order the tools, filament, wire and switches.
2. Read `Parts order list.xlsx` and order the electronic components for the PCBs.
3. Order the PCBs with the Gerber files in the `fabrication` folders.
4. Print the frame parts from `Overhead/print/frame/` in black PETG.
5. Print the 12 panels from `Overhead/print/` in white and Boeing brown PLA.
6. Print the Korry button parts and knobs.
7. Follow `Overhead/build-manual-frame.pdf` to assemble the frame.
8. Solder the PCBs, mount the switches and wire everything with 26 AWG wire.

---

## Flight simulator connection

You can connect the overhead panel to your flight simulator with **MobiFlight**.
If you use a Mac, you can use **SimVimX** instead.

---

## Contributing

This is a personal hobby project, but suggestions and improvements are welcome.
Open an issue if you find a mistake, have a question or want to share your build.

---

## Disclaimer

This is an unofficial fan project. It is not affiliated with, endorsed by or connected to The Boeing Company.
"Boeing 777" is a trademark of The Boeing Company and is used here only to describe the aircraft that inspired this project.
This project is for personal, educational and simulator use only. Do not use these parts in a real aircraft or in any safety-critical system.

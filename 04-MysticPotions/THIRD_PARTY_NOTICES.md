# Third-Party Notices — Mystic Potions

This folder **does not bundle or redistribute** any third-party software, library, font, image, texture, model, HDRI, audio or sample file.

The third-party items below were used as **tools only**.

| Item | How it was used | License / terms | Redistributed here? |
| --- | --- | --- | --- |
| Blender 5.2.2 LTS (Blender Foundation) | Modelling, shading, animation, EEVEE rendering, viewport capture, and saving the `.blend` | GNU GPL (see Blender's bundled `copyright.txt` and `license/`). Blender's license notice applies to the program. | No |
| FFmpeg libraries inside Blender | H.264 encoding of the process video (not published in this folder) through Blender's video output | LGPL/GPL, as distributed with Blender (`license/license.md` in the Blender install) | No |
| Python standard library (Python 3.15) | `Source/mp4_tool.py`, `Source/strip_metadata.py`, and building the PDF guide | PSF License | No |
| NumPy (bundled with Blender) | Image compositing in helper scripts run inside Blender | BSD-3-Clause | No |
| Microsoft Edge (headless) | Printing the HTML guide to PDF | Microsoft software license | No |
| PyMuPDF | Setting and clearing PDF metadata, and checking pages | AGPL-3.0 / commercial | No |

**Fonts.** The PDF guide was printed with Windows system fonts (Segoe UI, Consolas). PDF printing may embed font subsets so the text displays. These fonts belong to Microsoft and are not licensed by this project. The `.blend` and the video contain no text.

**Blender interface screenshots.** Images in `Screenshots/` named `nodes_*`, `geonodes_*` and `props_*` show the Blender user interface. They are included only to document how the scene is built. Blender's interface and artwork belong to their respective rights holders.

**GPL text.** `Source/COPYING-GPL-3.0.txt` is the verbatim GNU GPL v3 text, copied from the Blender install. It applies to the scripts in `Source/`.

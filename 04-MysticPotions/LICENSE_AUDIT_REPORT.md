# License and Rights Audit — Mystic Potions

Audit date: 2026-12-14
Scope: every file in `04-MysticPotions/` as published.

This is a technical provenance check made by the project's AI assistant. It is **not legal advice**. Result levels:
- **PASS**: no issue found.
- **REVIEW REQUIRED**: a point the creator should confirm; it does not block publication.
- **FAIL**: must be fixed before publication.

## Summary

| Area | Result |
| --- | --- |
| Original geometry, materials, node setups, animation (`MysticPotions.blend`) | PASS |
| Embedded or packed resources in `.blend` | PASS |
| Source scripts (`Source/*.py`) | PASS |
| External libraries | PASS |
| Images, textures, HDRIs | PASS |
| Fonts | PASS |
| Video (process video; audited, not published in this folder) | PASS |
| Guides (MD and PDF) and screenshots | PASS |
| AI-assisted content: service terms | REVIEW REQUIRED (account-specific terms) |
| AI-assisted content: third-party resemblance | PASS (no known source copied) |
| Personal data and local paths | PASS (after remediation; see `VALIDATION_REPORT.md`) |
| **FAIL items** | **None** |

## Findings

### 1. `MysticPotions.blend` — PASS

- An inspection of the published file in Blender 5.2.2 found:

  | Data-block | Count |
  | --- | --- |
  | Images | 0 |
  | Packed files | 0 |
  | Linked libraries | 0 |
  | Fonts | 0 |
  | Text blocks | 0 |
  | Sounds | 0 |
  | Movie clips | 0 |
  | Objects | 74 |
  | Materials | 27 |
  | Node groups | 4 |

- All meshes, materials and node groups are generated from parameters by `Source/build_potions.py`. No external models, scans, textures or asset-library items were used.
- The designs (round flask, teardrop, angular bottle, crystal bottle, sphere on a pedestal) are generic potion-bottle forms. No specific existing game, film or product design was reproduced.

### 2. Source scripts — PASS

- All 16 scripts were written for this project. They contain no code copied from third-party projects, and they use only the Blender Python API, NumPy (bundled with Blender) and the Python standard library.
- Licensing decision: scripts that call the Blender Python API are published under **GPL-3.0-or-later**, the license of Blender itself. Each file has an SPDX header, and the GPL text is included as `Source/COPYING-GPL-3.0.txt`. This is a conservative choice. Blender's online license FAQ could not be retrieved during the audit (HTTP 403); the decision relies on Blender's bundled `copyright.txt`.
- This means the custom asset license's resale restriction does **not** apply to the scripts. The creator should be aware of this.

### 3. External libraries and tools — PASS

None are redistributed. Tools used are listed in `THIRD_PARTY_NOTICES.md`.

### 4. Images and video — PASS

- `Preview.jpg` and the render and stage images in `Screenshots/` are frames rendered from this scene.
- Viewport, wireframe and topology images are real Blender OpenGL viewport captures of this scene.
- `slosh_curve_vitality.svg` was plotted from the scene's own baked animation curves.
- The video is assembled only from this scene's rendered and viewport-captured frames. It has **no audio track**, and no music or sound effects were used.
- Images in `Screenshots/` named `nodes_*`, `geonodes_*` and `props_*` show the Blender user interface, used only to document the workflow. They are not claimed under the asset license.

### 5. Fonts — PASS

- No fonts are in the `.blend` or the video.
- The PDF embeds subsets of Segoe UI and Consolas, Microsoft system fonts. Their OS/2 `fsType` is 8, which permits editable embedding in documents. They are not redistributed as font files.

### 6. AI-assisted content — REVIEW REQUIRED

- An AI assistant (Anthropic Claude) wrote the scripts, built the shader and node setups, and drafted the documentation, under the creator's direction and review.
- Anthropic's Consumer Terms (effective 8 Oct 2025; https://www.anthropic.com/legal/consumer-terms) say:
  - Anthropic assigns to the user whatever rights it has in Outputs, subject to compliance with the terms.
  - Outputs are provided "as is", with **no warranty of non-infringement**.
- Commercial or organisation plans may be governed by different terms. **The creator should confirm which terms apply to their account.**
- AI involvement does not by itself clear third-party rights. Mitigation: no third-party assets were used, and all content was generated procedurally from parameters written for this project.
- Copyright may not protect purely AI-generated portions in some jurisdictions. `LICENSE.md` §5 therefore claims no exclusive rights in unprotected material.

### 7. Personal data — PASS (after remediation)

- The working `.blend` stored a local user folder path in its UI data. **Fixed** by exporting data-blocks only.
- The rendered PNG frames stored the local file path in PNG text metadata. **Fixed** by stripping all metadata chunks from published images.
- Details and re-scan results are in `VALIDATION_REPORT.md`.

## Limits of this audit

- This audit covers only the files in this folder.
- Trademark and design-right clearance in specific countries was not performed.
- The account-specific AI service terms could not be verified by the assistant (see §6).

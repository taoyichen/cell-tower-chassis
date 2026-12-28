# Accessibility Statement (`WCAG 2.2 AA/AAA`) — `cell-tower-chassis`

`cell-tower-chassis` builds accessibility in from the ground up so blind, deaf, hard-of-hearing, and motor-disabled operators and auditors can inspect and operate every part of the Cell-Tower supervisor:

1. **Screen-Reader & Braille Accessible Architecture Diagrams:**
   - Includes high-contrast (`>= 12:1` WCAG AAA) `<svg role="img">` diagrams with `<title>` and `<desc>` narratives plus a standalone keyboard-navigable HTML5 port matrix in [docs/architecture/accessible_port_adjacency_matrix.html](docs/architecture/accessible_port_adjacency_matrix.html) (`100/100` Lighthouse Accessibility).
2. **Zero Audio-Only Alerts & Deterministic Plain-Text Diagnostics:**
   - `100%` of promotion, quarantine, and failover outcomes are emitted as deterministic structured data and plain text (`0` audio-only cues).
3. **Cross-Slot UI Accessibility Continuity:**
   - Hot-swapping between `mainframe-ops-python` and `mainframe-ops-beam` preserves identical `WCAG 2.2 AA/AAA` landmarks, `>= 48x48 CSS px` targets, native `<dialog>` focus traps, and ARIA live status/alert regions.

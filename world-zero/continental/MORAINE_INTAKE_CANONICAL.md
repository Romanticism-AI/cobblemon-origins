# Moraine Intake — canonical Level 3 geometry

A physically authored side branch of the continental Moraine endpoint (−1792,91,−1120). It is not the Lab copy and has no quest triggers, guardian, treasure, or return teleport.

- **Screen Gallery** (−1791,84,−1092): narrow filter hall under timber ribs, dry working lane. Screen Lever stance (−1794,84,−1091).
- **Settling House** (−1790,82,−1075): splayed vault over a ceramic dry meltwater trace; real side decks and crossing ribs. Settling Gauge stance (−1783,82,−1076).
- **Runner Vault** (−1772,81,−1056): transverse lower runner room; copper accents on the margins, three-block headroom on the lane. Runner Ledge stance (−1770,81,−1057).
- **Return**: outer inspection causeway joins a separate dry contact, not a teleport or dead end.

Exact exterior interfaces (feet): entry old (−1791,84,−1105) → new (−1791,84,−1104), return new (−1785,81,−1110) → old (−1786,81,−1110). The existing continental END remains unchanged; 20 earlier dry steps to entry contact, 30 to return contact. Interior-only walk measures 140 dry blocks each direction. Colored glazed blocks signify working features without spawning or moving water.

Run from repo root:

    python3 world-zero/continental/moraine_intake_canonical.py --mask /path/to/Continental-Masks.json.gz --out build/moraine-intake-canonical

The builder regenerates the exact old Moraine and Iceglass approaches. Native parser round-trips two disjoint main/return sparse jobs. It never writes an older X/Z column, touches Lab geometry, or installs anything. Unwritten cells aren't excavated into generated substrate. Preflight matching empty volumes before activation. Control stances are review-only geometry, not an activated dungeon. The run and return are offline reachability, not a validated user pace, combat implementation, or client lighting review.

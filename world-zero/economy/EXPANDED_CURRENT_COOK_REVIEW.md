# Expanded V1 + current regional Cook 29 review (OFF)

The current source's exact expanded V1 `d67a7924…` uses geometry
`860dad88…` and all 18 current canonical pack bytes. Its canonical source
metadata and level.dat remain untouched. The separate 29-pack compatibility
review `def6adb9…` preserves the latest current Room Authority, but is not
installed into the expanded save.

`audit_current_regional_cook_geometry.py` audits all 29 actual nested
pack functions against their historical source-specific exact maps:
canonical `7d97418d…`, habitat `dc8ccb54…`, later resource expansion
`14d84b99…`. Both preferred V1 `860dad88…` and separately reviewed V2
`d4a19fd8…` preserve exactly 1,983 absolute literal-predicate occurrences
(1,482 unique by source, all exact material and truth, zero unloaded).
Five Shore wet-only water-level guards are checked on dry native material;
fluid property inference from a bare name is refused. 1,162 unique
predicates are initially false, as expected for guarded dormant or
materialized-state functions. That is **not** evidence that those future
conditions are currently true. Twenty-two relative predicates and dynamic
materialization are not resolved by this fixed audit. The V2 result does
not imply visual or mobility approval; V1 remains preferred separately.

`compose_expanded_current_cook_review.py` verifies the exact V1 region
payloads for all 55 regions and the exact current 18 source pack payloads,
then produces deterministic review archive `268a7fe2…`. Its two opaque ZIP
members are in SOURCE_REVIEW and OPTIONAL_REVIEW directories outside one
another; no datapacks or level.dat are extracted or rewritten. Independent
canonical source metadata and all-29 absolute audit are present under
PROOFS. Four tests passed: exact opaque retention, both fixed-block audits,
V2 substitution refusal, and safe wet-state interpretation. This is a
review assembly, not a candidate installer or playable release.

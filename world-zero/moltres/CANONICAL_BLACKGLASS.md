# Scoria Foothills · Blackglass Copper

Three existing, surveyed Scoria work faces connect the starter Moltres Miner loop to Emberwell: Basalt Shoulder, Calcite Rib, and Dry Fan. Verified dry movement remains bidirectional from Ashford to Ember Scrape (99 steps across the new field), and no exposed vein lies in the route spine. This module implements those three faces only, not bulk material availability or natural vanilla ore breaking.

- At Emberwell, issue the existing `Ashford Pick` (423232) through the canonical supply desk. It starts with 12 working uses.
- Work a face from its surveyed dry stance. Two accepted swings reserve it for up to five seconds; a third commits extraction. Time the follow-up swings to the particle cue for Q2/Q3. Mining accepts only the genuine issued tool and authentic class/realm progress, produces exactly one existing `Blackglass Copper` (423233), and never removes the ore block. Full inventory, abandonment, or interruption before extraction does not debit wear. Accepted extraction costs three uses; each face recovers after 700 game ticks.
- The existing Emberwell workshop makes one `Blackglass Rivet` from two copper and one `Cistern Fitting` (423244) from one rivet plus one copper. Inputs must match grade; the existing workshop can sort Q2/Q3 down to Q1 without increasing quantity. Four initial extractions let a player pay for the fitting and make room for a first-service repair of ten uses (Q1) or twelve (Q2/Q3). Ten restored uses sustain a minimum of three extractions per basic fitting; higher-grade fittings retain their existing twelve-use repair. No alternate repair rewards, rank XP, or direct material grants are added here.

```sh
python3 world-zero/moltres/canonical_blackglass.py ORIGINS-Moltres-Blackglass-OFF.zip --evidence-root world-zero/build
```

With no evidence argument the generated pack is inert. The evidence build accepts the pinned Scoria field, territorial mask, original Moltres material identity, and existing recipe costs. There are no automatic world edits. If the approved preview does not already contain the three exposed ore blocks, an operator alone in the loaded Overworld can call `origins_canonical_blackglass:operator/place_hosts` while mining is off and with no players connected. Its preflight requires the exact support and clear stance at all three sites, with the target air or already identical copper. Placement uses only `setblock … keep`, never overwrites, and assigns no resources to players. Chunk loading is not performed by this pack.

The operator may arm mining only after all three ore faces are loaded/verified and canonical arrival, class, and tool gates are armed. Reload disarms mining and clears in-progress reservations, but does not reset recovery timers. Production installation and authenticated in-game play are not verified.

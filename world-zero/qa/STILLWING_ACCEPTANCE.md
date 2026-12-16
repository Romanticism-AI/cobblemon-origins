# Stillwing Sanctuary | independent acceptance gates

## Geometry and camera
- Export the exact Articuno-first terrain revision under test; never substitute a handcrafted screenshot for the runtime world. Padding is checked against composed blocks, not heightmap only.
- The spawn/respawn feet are [158,112,116], with a flat 5×5 dry full-block pad and 3 clear blocks overhead. West and south exits must remain traversable without sprint, jump, flying, spectator, teleport or command edits. Run the geometry gate with checkpoints at the **actual final feet heights** rather than approximate terrain heights.
- Record one continuous walking observation from first camera frame, showing English place labels, a 360° turn at eye level and both exit approaches. Keep the ridge/glacial tongue in sight as a landmark, not an imaginary exit. Exercise walking into a wall and toward an exposed edge; art and real collision are separate tests. Browser-only locomotion cannot certify Minecraft stepping, fall damage, joining, or keyboard/gamepad behavior.

## Real Minecraft gates (not run without an authorized fixture)
Use a fresh save with exact pack/mod versions in private and two ordinary Adventure players, plus an operator observing logs. Record commit, pack SHA-256 and video/log. No test grants approval to accept a new EULA.
1. Fresh jump-free join arrives at the safe pad exclusively in Articuno; camera points toward a legible safe route. No pending ritual, old spawn, floating start, fall damage, sky/stone trap or mobs attacking the pad during 30 s of idle.
2. Leave the protected court, quit from safe Articuno terrain, rejoin twice. A safe position must be preserved or intentionally documented as relocated; court/protected profile remains unchanged. Disconnect on a ledge and near a hazard; verify the documented fallback, never observe a void/air displacement.
3. Die by a normal in-world cause outside the sanctuary, then respawn with the default Respawn button. Confirm correct pad, full unobstructed body, no intake hazard or immediate chain death. Repeat after restart, without using an operator teleport.
4. Try bed, anchor, portal and existing profile with unrelated old realm. Document exact allowed policy (no silent cross-kingdom binding or spawn); verify recovery cannot place or reset the other player. Check entity/spawn/block-edit rules at the protected boundary. A tick-only suppression requires observation; source text alone is insufficient.
5. Walk west and south in Survival-equivalent movement; inspect path, roof/headroom, physical steps and railings, with sustained fall tests limited to unprotected terrain.

Report four distinct states: authored coordinates validated / offline camera observed / Minecraft pack structurally inspected / Minecraft client actually passed. A release gate fails closed when evidence is missing.
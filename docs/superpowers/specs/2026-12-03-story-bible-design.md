# Story bible + cinematic direction (design, approved 2026-12-03)

## Intent
Every Clip Factory video should look like a directed animated short, with a cast, sets and props made for that
story instead of one reusable host pool and a handful of shared backgrounds. Retention data (1.8–8.5 s average
watch on ~100 s videos) says the hook and length must change too.

## Constraints
- Free only: the procedural Python renderer (Pillow + numpy + FFmpeg) and procedural audio. No paid AI generation.
- Must keep working inside the cloud render worker (fresh session, no connectors).
- Original fiction rules, sourcing rules and the Variety rule stay.

## Approaches
1. **Extend the procedural renderer (picked).** Free, deterministic, runs in the worker. Stylized, not photoreal.
2. AI video per scene (Higgsfield). Premium look, but the account is free with 10 credits; 4 videos/day would cost
   hundreds per month. Rejected for now by the owner ("free for now").
3. AI stills animated by our renderer. Cheaper than 2 but still paid credits per scene. Rejected for the same reason.

## Design
1. **Story bible in the script** (`Script.cast`, `Script.sets`):
   - cast: name, role, personality, skin, hair colour + style, outfit type (hoodie, suit, dress, uniform, jacket,
     tee) + colour, accent colour, build, accessory. Used verbatim in every scene. Fallback: `cast_spec(name)`.
   - sets: id, kind (apartment, bedroom, restaurant, school, office, mall, street, parking_lot, car_interior,
     police_station, hospital, plus the existing outdoor kinds), palette (wall, floor, accent), time of day
     (day, dusk, night, neon), props (phone, laptop, door, window, bed, desk, table, car, shelf, lamp, money,
     documents, keys, backpack, food, tv, plant).
   - Scenes reference `set` by id. Old scripts without a bible still render (environment → default set).
   - A character sheet PNG (front, three-quarter, expression row, palette) is rendered per story.
2. **Directed scenes**: per scene `shot` (establishing, wide, medium, close, ots), camera move, `props` in hand or
   in focus, `sfx` list, transition (adds door, flash, focus, match). Lighting: key/rim/practical glows, background
   blur on close and ots shots, breathing + blinking. Captions in a mobile-safe band away from faces.
3. **Sound**: per-scene SFX events (footsteps, door, phone, impact, riser, whoosh, silence) synced to scene start;
   music ducks under narration (existing).
4. **Pacing**: 45–65 s (110–160 words, 9–16 scenes); visual hook in the first 3 s; ends on a twist or question.
5. **QA**: continuity (every speaker has a cast entry, every scene prop exists in its set), caption timing,
   1080×1920, loudness, flicker. The worker repairs and re-renders a failed scene once, else holds the video.

## Ops changes
- Autopilot: 3 videos/day (2 at 11:37, 1 at 17:37 CT) to match YouTube's 3/day and Buffer's free cap.

## Non-goals
Real 3D lighting, cloth simulation, true lip-sync, photoreal textures.

## Left to the builder
Exact drawing of each set kind and prop; palette defaults; SFX synthesis details.

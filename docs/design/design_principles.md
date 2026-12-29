# Design principles

What the geometry of the original tells us about its design, and how each idea shaped this build. Numbers come from the manufacturer's 3D model unless another source is named. Statements about intent are our reading, except where Rasmus B. Fex is quoted.

## How the illusion works

People judge whether something is falling by two cues: are its lines upright, and is its weight above its base. This chair breaks the first cue and keeps the second.

- **Everything leans by the same angle.** All four uprights, the front rail, the rear rail and the top rail turn together by 10°. So the eye reads one stiff object that is tipping, not a chair with odd parts.
- **One line stays level.** The seat is within 0.9° of level. It gives the eye a reference that makes the lean obvious, and it lets you sit.
- **Nothing visible holds it up.** There is no bar between the left and right feet, only empty space.
- **The feet are cut square.** They stand on their lower edge, so each foot seems to be lifting off the floor.
- **In fact it stands safely when you sit in the middle.** A centred sitter's weight falls 125 mm inside the right-hand feet and 250 mm inside the left-hand ones.
- **The illusion is not entirely an illusion.** The right side really has little reserve. See `docs/engineering/stability.md`.

## Principles

| Principle | What we see in the chair | What it meant for this build |
|---|---|---|
| Visual balance | One shared lean, one level seat | Hold the lean within 0.2° and let a jig set it |
| Negative space | No left-right stretcher, open wedge between seat and front rail | We did not add a stretcher, although it would relieve the joints |
| Proportion | One 30 x 30 mm section. The frame is 400 x 400 mm in plan. Low stretcher centre at 280 mm, seat rail centre at 430 mm along the leg | No member was thickened |
| Structural efficiency | Raising one seat end adds no part. In our calculations it makes the chair stiffer sideways: 9 % with perfectly stiff glued joints, 44 % with softer joints | Keep the seat glued to both side rails at its middle, so that the triangle really works |
| Material honesty | Solid ash, open grain, plain butt joints, end grain visible on leg tops | Solid wood throughout, no veneer, and a seat that is free to swell |
| Ergonomics | Seat 340 x 340 mm, 440 mm high, back is one rail with no recline | Unchanged. It is an upright chair for short sitting |
| Manufacturability | Every bar is cut square and every frame joint is 90°. Only the seat is a wedge | The lean is set by one number: 65.24 mm between left and right joint heights |
| Order of assembly | Two flat side frames, joined by parts that all run in one direction | Two glue-ups, one clamping direction each |

## The designer's own explanation, tested

"By tilting the chair and then elevating one end of the seat back to a straight angle, a triangle was created. This actually made the construction stronger and reduced the need for a stabilising cross rod."

We calculated the same frame twice, once with the seat tying both sides together and once without (`src/triangle_test.py`).

| Lean | Sideways stiffness without the seat tie | With the seat tie | Gain |
|---|---|---|---|
| 0° | 22.2 N/mm | 22.2 N/mm | none |
| 9.5° | 22.6 N/mm | 31.9 N/mm | 41 % |
| 10° | 22.8 N/mm | 32.8 N/mm | 44 % |
| 19° | 29.9 N/mm | 48.2 N/mm | 61 % |

This table comes from a simple beam model with joints that give a little. A second, more detailed solid model with perfectly stiff glue shows only 9 % (36.0 against 33.2 N/mm). The direction of the claim holds in both. The size depends on how stiff the glued joints and the seat fixing really are. A fair range is 10 to 50 %.

In the beam model, with 1300 N on the seat, the tie cuts the sideways sway from 3.3 to 2.0 mm. The moment in the right-hand front rail joint drops from 17.5 to 9.9 N·m. One limit remains: only the middle loose tenon on each side is glued to the rail, so it has to carry the tie force of about 290 N.

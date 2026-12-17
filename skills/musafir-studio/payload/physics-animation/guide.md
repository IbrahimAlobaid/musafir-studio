---
name: physics-animation
description: "Animate collisions, rigid bodies and constraints with repeatable timing. محاكاة حركة الأجسام وتصادمها."
---

# Physics Animation

Choose a length unit and use one gravity constant. In a web job use a fixed step in Rapier, or use a small analytical simulation for simple motion. Set mass, friction and restitution separately. Size colliders from visible geometry and keep scale transforms consistent. Apply each impulse once at a specified simulation tick.

For 30 fps advance two steps of 1/60 second per frame. For other rates use an accumulator driven by output frame time. Recreate the world from a known seed when seeking backwards. Store transforms and render from the stored trajectory.

Run `python bounce.py` beside this guide for a dependency-free trajectory example. Capture stdout to a job JSON. Compare runs at the same frame, check contact height and rebound energy, and inspect penetration at impact. Deliver trajectory or scene code with the editable capture setup.

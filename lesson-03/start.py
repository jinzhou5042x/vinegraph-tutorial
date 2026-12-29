"""At which angle does a ball fly farthest? Turn the loop at the end into a graph."""

import math

# line 5 is for the import of Vine Graph


def throw(angle):
    """Throw a ball at 40 meters per second. Return how many meters it flies through the air, and the angle."""
    vx, vy = 40 * math.cos(math.radians(angle)), 40 * math.sin(math.radians(angle))
    x = y = 0.0
    dt = 2e-6
    while y >= 0:
        drag = 0.006 * math.hypot(vx, vy)
        vx, vy = vx - drag * vx * dt, vy - (9.81 + drag * vy) * dt
        x, y = x + vx * dt, y + vy * dt
    return x, angle


def farthest(throws):
    meters, angle = max(throws)
    return f"{angle} degrees, {meters:.1f} meters"


angles = range(30, 46)

throws = []
for angle in angles:
    throws.append(throw(angle))
print(farthest(throws))

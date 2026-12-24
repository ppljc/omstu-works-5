from pathlib import Path
import math

out = Path(__file__).resolve().parent / "A4_Amplifier" / "3dmodels" / "TO-99-12.wrl"

def cylinder(cx, cy, z0, z1, radius, color, n=48):
    pts = []
    for z in (z0, z1):
        for i in range(n):
            a = 2 * math.pi * i / n
            pts.append((cx + radius * math.cos(a), cy + radius * math.sin(a), z))
    faces = [list(reversed(range(n))), list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, j, j + n, i + n])
    coords = "\n".join(f"          {x:.6f} {y:.6f} {z:.6f}," for x, y, z in pts)
    indices = "\n".join("        " + " ".join(map(str, f)) + " -1," for f in faces)
    return f"""Shape {{
  appearance Appearance {{ material Material {{ diffuseColor {color} specularColor 0.85 0.85 0.85 shininess 0.55 }} }}
  geometry IndexedFaceSet {{
    solid FALSE
    coord Coordinate {{ point [
{coords}
    ] }}
    coordIndex [
{indices}
    ]
  }}
}}
"""

parts = ["#VRML V2.0 utf8\n\n"]
parts.append(cylinder(0, 0, 0.35, 8.0, 7.0, "0.62 0.64 0.66"))
parts.append(cylinder(0, 0, 0, 0.7, 7.35, "0.40 0.42 0.44"))
for i in range(12):
    a = math.radians(-90 + i * 30)
    x, y = 7.5 * math.cos(a), 7.5 * math.sin(a)
    parts.append(cylinder(x, y, -5.0, 0.1, 0.32, "0.72 0.55 0.20", 16))
out.write_text("".join(parts), encoding="utf-8")
print(out)

import math

segments = 128
radius = 1
height = 2

vertices = []
faces = []

# centers
vertices.append((0, height / 2, 0))   # top center
vertices.append((0, -height / 2, 0))  # bottom center

# top ring
for i in range(segments):
    angle = 2 * math.pi * i / segments

    x = radius * math.cos(angle)
    z = radius * math.sin(angle)

    vertices.append((x, height / 2, z))

# bottom ring
for i in range(segments):
    angle = 2 * math.pi * i / segments

    x = radius * math.cos(angle)
    z = radius * math.sin(angle)

    vertices.append((x, -height / 2, z))

# ---------- top cap ----------

for i in range(segments):
    a = 3 + i
    b = 3 + ((i + 1) % segments)

    faces.append((1, a, b))

# ---------- bottom cap ----------

offset = 2 + segments

for i in range(segments):
    a = offset + i + 1
    b = offset + ((i + 1) % segments) + 1

    faces.append((2, b, a))

# ---------- sides ----------

for i in range(segments):
    top1 = 3 + i
    top2 = 3 + ((i + 1) % segments)

    bottom1 = offset + i + 1
    bottom2 = offset + ((i + 1) % segments) + 1

    # triangle 1
    faces.append((top1, bottom1, bottom2))

    # triangle 2
    faces.append((top1, bottom2, top2))

with open("smoother_cylinder.obj", "w") as f:

    for v in vertices:
        f.write(f"v {v[0]} {v[1]} {v[2]}\n")

    f.write("\n")

    for face in faces:
        f.write(f"f {face[0]} {face[1]} {face[2]}\n")
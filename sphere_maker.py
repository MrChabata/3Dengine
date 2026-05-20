import math

radius = 1
lat_steps = 32
lon_steps = 64

vertices = []
faces = []

# ---------- vertices ----------

for lat in range(lat_steps + 1):

    theta = math.pi * lat / lat_steps

    y = radius * math.cos(theta)
    r = radius * math.sin(theta)

    for lon in range(lon_steps):

        phi = 2 * math.pi * lon / lon_steps

        x = r * math.cos(phi)
        z = r * math.sin(phi)

        vertices.append((x, y, z))

# ---------- faces ----------

for lat in range(lat_steps):

    for lon in range(lon_steps):

        current = lat * lon_steps + lon
        next_lon = lat * lon_steps + ((lon + 1) % lon_steps)

        below = (lat + 1) * lon_steps + lon
        below_next = (lat + 1) * lon_steps + ((lon + 1) % lon_steps)

        # triangle 1
        faces.append((
            current + 1,
            below + 1,
            below_next + 1
        ))

        # triangle 2
        faces.append((
            current + 1,
            below_next + 1,
            next_lon + 1
        ))

# ---------- save obj ----------

with open("sphere.obj", "w") as f:

    f.write("# procedural UV sphere\n\n")

    # vertices
    for v in vertices:
        f.write(f"v {v[0]} {v[1]} {v[2]}\n")

    f.write("\n")

    # faces
    for face in faces:
        f.write(f"f {face[0]} {face[1]} {face[2]}\n")
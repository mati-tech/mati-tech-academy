---
title: Meshes and geometry
module: 2
position: 2
minutes: 35
objectives:
  - Represent meshes with vertices and indices
  - Compute normals
  - Load and inspect mesh files
skills: [rendering-fundamentals]
sources:
  - title: "Wavefront OBJ file format (Paul Bourke)"
    url: https://paulbourke.net/dataformats/obj/
  - title: "Khronos: glTF 2.0 specification"
    url: https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html
  - title: "Botsch et al.: Polygon Mesh Processing"
    url: https://www.pmp-book.org/
---

## Why this matters

Almost everything rendered in real time is made of triangles: characters, terrain, buildings, cars, even text in 3-D interfaces. How meshes are stored determines memory use, loading speed and how well the GPU can process them; normals determine how lighting looks; broken meshes (holes, flipped faces, duplicate vertices) cause visible artefacts. Artists' tools export meshes in formats your renderer must read correctly.

## Representing a mesh

- **Vertices**: positions plus attributes (normal, texture coordinates (UV), tangent, colour, skinning weights).
- **Indices**: triangles as triples of vertex indices, so shared vertices are stored once (**indexed meshes**).
- **Winding order**: counter-clockwise (by convention) when seen from the front; used for **back-face culling**.
- Vertices that look shared may need to be **split** when attributes differ (a cube corner has three different normals for sharp edges, or UV seams).

## Normals

A **face normal** is the normalised cross product of two edges. **Vertex normals** average neighbouring face normals (often weighted by area or angle) to make curved surfaces look smooth (lesson 3.1).

```python
import numpy as np

def uv_sphere(stacks, slices):
    verts = []
    for i in range(stacks + 1):
        phi = np.pi * i / stacks
        for j in range(slices):
            th = 2 * np.pi * j / slices
            verts.append((np.sin(phi) * np.cos(th), np.cos(phi), np.sin(phi) * np.sin(th)))
    tris = []
    for i in range(stacks):
        for j in range(slices):
            a, b = i * slices + j, i * slices + (j + 1) % slices
            c, d = a + slices, b + slices
            if i != 0: tris.append((a, b, c))            # skip degenerate triangles at the poles
            if i != stacks - 1: tris.append((b, d, c))
    return np.array(verts), np.array(tris)

V, F = uv_sphere(12, 24)
used = np.unique(F)
print(f"vertices {len(V)} (used {len(used)}), triangles {len(F)}")
print(f"memory: {V.nbytes + F.nbytes:,} bytes indexed vs {len(F) * 3 * 3 * 8:,} bytes as separate triangles")

e1, e2 = V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]
face_n = np.cross(e1, e2)
area = np.linalg.norm(face_n, axis=1) / 2
face_n /= np.linalg.norm(face_n, axis=1, keepdims=True)
centroids = V[F].mean(axis=1)
outward = (face_n * centroids).sum(axis=1) > 0
print(f"faces with outward-pointing normals: {outward.mean():.0%} (consistent winding)")
vert_n = np.zeros_like(V)
for k in range(3): np.add.at(vert_n, F[:, k], face_n * area[:, None])     # area-weighted vertex normals
vert_n[used] /= np.linalg.norm(vert_n[used], axis=1, keepdims=True)
err = np.degrees(np.arccos(np.clip((vert_n[used] * V[used]).sum(1), -1, 1)))
print(f"vertex normals vs true sphere normals: max error {err.max():.2f} degrees")
print(f"surface area {area.sum():.4f} (true sphere {4 * np.pi:.4f})")

edges = {tuple(sorted(e)) for t in F for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}
print(f"Euler characteristic V - E + F = {len(used)} - {len(edges)} + {len(F)} = {len(used) - len(edges) + len(F)} (2 for a closed sphere-like mesh)")
```

```text
vertices 312 (used 312), triangles 528
memory: 20,160 bytes indexed vs 38,016 bytes as separate triangles
faces with outward-pointing normals: 100% (consistent winding)
vertex normals vs true sphere normals: max error 7.56 degrees
surface area 12.3877 (true sphere 12.5664)
Euler characteristic V - E + F = 312 - 840 + 528 = 0 (2 for a closed sphere-like mesh)
```

Indexing roughly halves memory here, normals point outwards consistently, and the averaged vertex normals match the true sphere's well except near the poles (up to 7.6°). The **Euler characteristic** explains why, and shows how useful this sanity check is: for a closed, sphere-like mesh V − E + F = 2, but this mesh gives 0. The simple UV-sphere generator stores 24 separate copies of each pole vertex at the same position, so topologically the mesh is an open tube with tiny holes at the poles, even though it looks closed. **Welding** duplicate vertices (merging vertices at the same position, a standard mesh-cleaning step) would give 2 and fix the pole normals.

## File formats

| Format | Notes |
|---|---|
| **OBJ** | Simple text: `v`, `vt`, `vn`, `f` lines; no scene hierarchy or animation |
| **glTF 2.0 / GLB** | "JPEG of 3-D": meshes, PBR materials, animation, scenes; GPU-friendly binary buffers |
| **FBX** | Widespread in game pipelines (proprietary) |
| **USD** | Pixar's scene description for complex film and industrial pipelines |
| **STL, PLY** | 3-D printing and scanning |

A minimal OBJ triangle:

```text
v 0 0 0
v 1 0 0
v 0 1 0
vn 0 0 1
f 1//1 2//1 3//1
```

(OBJ indices start at 1.)

## Mesh quality

- **Level of detail**: lower-polygon versions for distant objects (lesson 4.3).
- **Topology problems**: holes, non-manifold edges (shared by more than two faces), flipped normals, duplicate vertices, degenerate triangles; tools like Blender and MeshLab detect and fix them.
- **Vertex cache optimisation**: ordering triangles to reuse recently transformed vertices (meshoptimizer).

## Common mistakes

- **Inconsistent winding**, so back-face culling removes visible faces.
- **Smoothing normals across sharp edges**, making cubes look blobby.
- **OBJ off-by-one indices.**
- **Ignoring units and axes** between tools (metres versus centimetres, y-up versus z-up).
- **Huge meshes** without LOD.

## Try it

A cube mesh exported for rendering has 24 vertices, not 8. Why?

Possible answer: each corner touches three faces with different normals (and usually different UVs); to keep sharp edges, each face needs its own copy of the corner vertex with its face's normal. 6 faces × 4 vertices = 24 vertices, with 12 triangles indexed into them.

## Summary

- Meshes store vertices with attributes and triangle indices; winding order defines the front face.
- Face normals come from cross products; vertex normals average them for smooth shading, with splits at sharp edges and seams.
- Use glTF for real-time assets, OBJ for simple exchange, USD for complex pipelines; check mesh quality and sanity (Euler characteristic).

## Key terms

- **Mesh:** A collection of vertices and faces describing a surface.
- **Indexed mesh:** Faces referencing shared vertices by index.
- **Winding order:** The vertex order of a triangle, defining its front.
- **Normal:** A unit vector perpendicular to a surface.
- **Back-face culling:** Skipping triangles facing away from the camera.
- **Euler characteristic:** V − E + F, a topological invariant.

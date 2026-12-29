# FEA viewer data

Results of the whole-chair solid model, reduced to the outer surface, for the web manual. Made by `src/global_viewer.py` from the runs of `src/global_run.py` (22,522 brick mesh, joinery version 2 with twin tenons, lean 10.0 degrees). The method, its checks and its limits are in `docs/engineering/structure.md`. This is a simulation, not a test and not a certificate.

## Files

| File | Content |
|---|---|
| `index.json` | list of the load cases, joint positions |
| `mesh.json` | one surface mesh, shared by all cases |
| `case_U1.json` | daily use: 110 kg person, centred |
| `case_S1.json` | seat static test, 1300 N |
| `case_S2.json` | seat 1450 N and back rail 367 N |
| `case_S4.json` | leg forward test, 400 N, with 1000 N on the seat |
| `case_S5a.json` | leg sideways test towards the lean side, 300 N, with 1000 N on the seat |
| `case_S5b.json` | leg sideways test away from the lean side, 300 N, with 1000 N on the seat |

Total size about 1.3 MB. Nothing has to be fetched from the internet.

## Coordinates

Millimetres in the axes of the manufacturer GLB: X to the right seen from the front, Y up, Z to the front, floor at Y = 0. A GLB vertex in metres times 1000 gives the same point. The chair leans towards +X.

## `mesh.json`

| Key | Type | Meaning |
|---|---|---|
| `schema` | string | `leaning-chair-fea/1` |
| `vertexCount`, `triangleCount` | integer | sizes |
| `positions` | base64, little-endian int16, 3 per vertex | multiply by `positionScale` (0.03) to get mm |
| `indices` | base64, little-endian uint16, 3 per triangle | counter-clockwise seen from outside |
| `parts` | array | `id` (P01 to P12), `name`, `indexStart`, `indexCount`: one group per part, the same groups as in `chair_params.py` |

Vertices are doubled at sharp edges, so flat shading comes out right with computed vertex normals. Faces inside the joints and between parts are left out.

## `case_*.json`

| Key | Type | Meaning |
|---|---|---|
| `id`, `name`, `text` | string | short name and one sentence for the reader |
| `displacement` | base64, int16, 3 per vertex | multiply by `displacementScale` to get mm in X, Y, Z |
| `maxDisplacement` | mm | largest movement, true size |
| `suggestedExaggeration` | number | factor that makes the movement visible (about 60 mm on screen) |
| `scalar` | base64, int16, 1 per vertex | multiply by `scalarScale` (0.01) |
| `scalarName`, `scalarUnit` | string | stress along the grain of the part, N/mm2. Positive is tension, negative is compression |
| `scalarRange` | [min, max] | true range. Values at sharp inner corners and foot edges are peaks of the model, not material stress to be compared with strength |
| `displayRange` | [-30, 30] | use this for the colour scale; clamp values outside |
| `loads` | array | `on`, `point` (mm), `force_N` (X, Y, Z) for arrows |
| `floorReactions` | object | N per leg, P01 to P04 |
| `jointMoments_Nm` | object | bending moment at each joint J01 to J14 |

For the colour scale use a diverging scale with grey at zero (blue for compression, red for tension). Strength for comparison: clear ash about 50 N/mm2 in compression along the grain and 105 N/mm2 in bending (mean values, `research/03_material_ash.md`).

## `index.json`

`cases` lists `id`, `file`, `name`, `text`, `maxDisplacement`, `worstJoint`, `worstJointMoment_Nm`. `worstJoint` is the joint with the largest bending moment. The joint with the highest use of its strength can be another one, see `fea/summary.json`. `joints` gives for J01 to J14 the centre of the joint in mm (undeformed) and the two parts, for labels.

## Reading it in JavaScript

```js
function decode(b64, Type) {
  const s = atob(b64), u8 = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) u8[i] = s.charCodeAt(i);
  return new Type(u8.buffer);              // Int16Array or Uint16Array, little-endian machines
}
const p = decode(mesh.positions, Int16Array), idx = decode(mesh.indices, Uint16Array);
const d = decode(c.displacement, Int16Array), s = decode(c.scalar, Int16Array);
const pos = new Float32Array(p.length), k = 6;                      // k = exaggeration
for (let i = 0; i < p.length; i++) pos[i] = p[i] * mesh.positionScale + k * d[i] * c.displacementScale;
const stress = Float32Array.from(s, v => v * c.scalarScale);        // N/mm2 per vertex
// three.js: geometry.setAttribute('position', new THREE.BufferAttribute(pos, 3));
//           geometry.setIndex(new THREE.BufferAttribute(idx, 1)); geometry.computeVertexNormals();
```

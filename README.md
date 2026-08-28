# Maya PCG Catalogue

[日本語版はこちら](README_ja.md)

A [Carton](https://github.com/cignoir/carton) catalogue of procedural
generation tools for Autodesk Maya. Subscribe once and every tool below
shows up in Carton, ready to install and update.

## Subscribe

In Maya, open Carton and go to **Settings → Catalogues → Add →
Catalogue → Remote catalogue URL**, then paste:

```
https://raw.githubusercontent.com/cignoir/maya-pcg-catalogue/main/catalogue.json
```

Carton reads the catalogue, lists the packages, and installs the one you
pick. Updates arrive the same way — Carton compares the installed
version against the catalogue on refresh.

Don't have Carton yet? See the
[installation guide](https://github.com/cignoir/carton#quick-start).

## Packages

| Package | Tool | What it does |
| --- | --- | --- |
| `cignoir/kumimono_gen` | ⛩️ Kumimono Gen | Japanese temple bracket complexes (tokyo/kumimono) across seven historical types, from the boat bracket up to the three-stepped complex — with tail rafters, purlins, soffit boards, struts, columns and head-tie beams. Dimensions follow one module ratio system. |
| `cignoir/lotus_gen` | 🪷 Lotus Gen | Lotus flowers scattered into a pond. One bloom slider sweeps bud → full bloom → spent; the pond tab drives density, clumping and plant mix, and repeated plants are placed as instances so the scene stays light. |
| `cignoir/rankan_gen` | 🏮 Rankan Gen | Bridge railings in seven types — giboshi and assembled Japanese railings, vertical bars, horizontal rails, stone balustrade, panel, handrail only — with optional arched-bridge camber. |
| `cignoir/roof_gen` | 🏯 Roof Gen | Roof tiles from around the world, tiled onto selected faces. Rows, columns, thickness and lap are GUI-driven, and ridge parts can be generated. |
| `cignoir/stairs_gen` | 🪜 Stairs Gen | Stairs with GUI-driven step count, tread, riser and nosing over a live side preview; four riser shapes, stringers, and railings (balusters, rails, panels or handrail only). |

All five run on Maya 2024–2027, are `python_package` types entered through
`show()`, and lay their UVs out analytically at real-world texel density.

## How this catalogue is hosted

The packages use **embedded** origins: this repository hosts the zips
itself, next to `catalogue.json`.

```
maya-pcg-catalogue/
├── catalogue.json                                  # the index (schema 5.0)
├── packages/{namespace}/{name}/{version}/*.zip     # the artifacts
└── tools/                                          # maintenance scripts
```

`catalogue.json` records each artifact's `sha256` and `size_bytes`, and
Carton verifies both on download — a rewritten zip fails the install
rather than running.

## Maintenance

Publishing a new version of a tool is two commands from the catalogue
root, with `carton-maya` installed (`pip install carton-maya`):

```sh
pip install -U carton-maya
python tools/publish.py ../maya-roof-gen     # pack HEAD, write the entry
python tools/verify.py                       # re-hash what was written
```

`tools/publish.py` exports the tool repository's committed tree with
`git archive` and hands it to Carton's own publisher, so the zip and the
catalogue entry are identical to a publish from the Carton UI. The version comes from the tool's committed `package.json`; bump and
commit it there first — publishing over an existing version is refused.

Then commit the new zip together with `catalogue.json` and push. CI runs
`carton-maya catalogue check` and `tools/verify.py` on every push, so a
catalogue that points at a missing or stale artifact never reaches a
subscriber.

# The leaning chair

[![A red chair that leans to the right, in a pink room](site/chair.jpg)](https://azimi.me/leaning-chair/)

This repository holds what you need to build a chair in solid ash that leans ten degrees to one side and stands on four feet: drawings, CAD files, cutting tables, jigs, a guide with a 3D film for each of its twelve steps, and the calculations behind the joints.

The shape is the 9.5° Chair, designed by Rasmus Bækkel Fex and made by FRAMA. We reconstructed it from their published 3D file, data sheet and photographs. They have not made, approved or sponsored this project. If you want the chair and not the work, [buy the original](https://framacph.com/products/9-5deg-chair-black-ash).

[See the chair](https://azimi.me/leaning-chair/) or [open the building guide](https://azimi.me/leaning-chair/guide/).

## Before you build one

**It can tip over.** When you sit on the chair, it leans to your left. By our calculation it does not pass the sideways stability test of EN 1022 on that side. This follows from the shape, and no joint can change it. [The stability report](docs/engineering/stability.md) shows how close the limit is.

**Nobody has built or tested it.** The strength is calculated, and the hardest single push in the European strength tests needs slightly more than the average joint is expected to hold. The guide therefore starts with nine sample joints that you glue and break. If they are too weak, do not glue the chair.

**The joints are ours.** FRAMA does not publish how the corners are joined. We use hidden twin tenons, which leave the same closed lines on the outside.

The chair is meant for one sitting person of up to 110 kg. It is not for children, for standing on, or for anyone who holds on to a chair to get up.

## Build one

1. Choose the seat. FRAMA's 3D file shows a wedge and its photographs show an even board. Only part P12 differs, and [the guide](https://azimi.me/leaning-chair/guide/#seat) compares the two.
2. Send [the order for the parts](https://azimi.me/leaning-chair/parts_order.zip) to a wood shop. The ZIP holds a three-page brief that shows every cut, the drawings and the CAD files for the parts, the sample joints and the jigs. The joints need an accuracy of about a tenth of a millimetre, so we assume CNC milling. If one shop should build and paint the whole chair, use [the shop brief](docs/manufacturing/shop_brief.pdf).
3. Buy the tools, glue and paint. [The list](https://azimi.me/leaning-chair/guide/#need) names products for the US, Canada, the UK, the EU, Australia and New Zealand.
4. Follow the guide. The work takes about two days plus painting, spread over five weeks because the wood, glue and paint need time.

To read the guide offline, download [`site/guide/index.html`](site/guide/index.html) and open it in a browser.

## What is here

| Folder | Contents |
|---|---|
| `cad`, `export` | STEP files of the chair and of each part; GLB and USDZ models |
| `drawings`, `cnc`, `jigs`, `bom` | Dimensioned drawings, DXF outlines, the position of every cut, three plywood jigs, parts list |
| `docs` | Shop brief, assembly guide, arrival check and test plan; [how the shape was measured](docs/reverse_engineering.md); [the engineering reports](docs/engineering/README.md) |
| `research` | Standards, ash, joints and design history, with sources |
| `src`, `fea` | The programs that make the files above, and the results of the calculations |
| `site`, `manual`, `promo` | The published pages, and the sources of the guide, the page and the video |

## Change something

The dimensions are in `src/chair_params.py`. The programs need Python 3.13 and Node 22.

```sh
pip install -r requirements.txt
bash src/build_all_cad.sh                       # CAD, cutting tables, drawings, jigs, documents: about 5 minutes
npm ci --prefix manual/build
python src/manual_data.py && python src/manual_film.py
python src/parts_zip.py                         # site/parts_order.zip
node manual/src/pictures.cjs                    # pictures for the shopping list, needs Playwright
python manual/src/build_manual.py --strict      # site/guide/index.html
python promo/src/build.py                       # site/index.html
node manual/src/test_manual.cjs                 # needs Playwright
```

A push to `main` that changes the folder `site` publishes it.

A new dimension also changes the loads on the joints, and the strength results do not follow by themselves. They come from separate programs that run for several hours. Their order is at the end of [structure.md](docs/engineering/structure.md) and [joints.md](docs/engineering/joints.md).

## Licence

The code is under the [MIT licence](LICENSE). The drawings, models, texts and pictures are under [CC BY-NC 4.0](LICENSE-CC-BY-NC-4.0.txt), so you may share and adapt them, but not commercially.

Both cover only our own work. The design of the chair belongs to its owners, and we cannot license it. Rules on copying a chair for private use differ between countries, so check yours, and please do not sell chairs made from these files.

One in eight tracked pieces of space junk comes from a single missile test. In 2007 China [blew up its own weather satellite](https://orbitaldebris.jsc.nasa.gov/faq/), Fengyun-1C, and 2,100 pieces of it are still up there. This dataset lists every tracked piece of junk circling the Earth, 17,400 of them.

## What stands out

- **There is one piece of tracked junk for every working satellite:** about 17,400 against 17,500.
- **Nearly twenty years on, six in ten pieces of Fengyun-1C are still up:** 2,125 of 3,587.
- **Two Chinese rockets have added 1,200 more pieces.** Both were Long March 6As, launched in 2022 and 2024.
- **A crash in 2009 left 730 pieces that are still in orbit.** An American satellite, Iridium 33, hit a dead Russian one, Kosmos-2251.
- **America's only nuclear reactor in orbit is falling apart.** Snapshot [ran for 43 days in 1965](https://en.wikipedia.org/wiki/SNAP-10A). Now 281 pieces of it are circling.
- **Russia and the Soviet Union left the most:** 5,800 pieces, against 5,600 for America and 4,500 for China.
- **The oldest piece is a grapefruit-sized satellite.** Vanguard I went up in 1958 and is still circling.

## Data

- `data/objects.csv`: one row per piece, with what it is, what it broke off, its country, launch date and height.
- `data/breakups.csv`: how many fragments each broken satellite or rocket still has in orbit.
- `data/countries.csv`: junk by country and kind.
- `data/history.csv`: the totals each week, from December 2026.

## Caveats

- **Only pieces big enough to track are here,** mostly wider than 10 centimetres. NASA puts the number of millimetre-sized ones at 100 million.
- **Junk around the Moon, the Sun and the planets is left out.**

## Source and licence

Data from [GCAT](https://planet4589.org/space/gcat/) (J. McDowell, planet4589.org/space/gcat), the General Catalog of Artificial Space Objects, updated 26 December 2026. Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We picked out what no longer works, turned codes into plain names and added the counts.

See also [working satellites](https://datahub.io/core/working-satellites) and [orbital launches](https://datahub.io/core/orbital-launches).

## Upkeep

Updated weekly by a job that reads the catalogue every Monday. Figures quoted here and in the chart text are for 26 December 2026.

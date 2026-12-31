# rattle-pmtiles

Map zoom, x, y triples to integer tile IDs. Useful when building an ordered index for a tile archive. Supports zoom 0 to 31 and nonnegative integer coordinates strictly below 2 to the power of zoom. Use batches of up to 250,000 coordinates. Reading or writing archive files is outside the API.

The benchmark uses n synthetic tiles at zooms 14 through 22. Tests include all coordinates up to zoom 6 and every corner up to zoom 31. They also check inversion with the reference decoder.

## Quick start

~~~python
from rattle_pmtiles import tile_ids

assert tile_ids([(0, 0, 0), (1, 1, 1), (1, 1, 0)]) == [0, 3, 4]
~~~

## Install

Use Python 3.10+ on Linux x86-64 with AVX2. Source builds require the [pinned unofficial rattleup release](https://github.com/mikamika06/rattleup/releases/tag/rattle-3237c1496) on PATH. Verify SHA-256 of the Linux archive before extracting it:
`71fce15c5c67b74e81a5236d9e5d1a3018adb6ad7244cd82bafa6cd810b3d78f`.
Keep the bundled compiler, library and notices together. In a virtual environment, run:

~~~sh
python -m pip install .
~~~

The wheel packages its own worker and toolchain notices. Each nonempty call starts a process. Use trusted local inputs. Small jobs may be faster in Python.

## Scope of verification

Five postconditions specify the Hilbert quadrant ordering and bound. Full orientation updates and zoom offsets are outside the proof. The build uses `rattle-run --proved --release`. The rest of the algorithm, I/O and Python adapter are tested, not formally proved. This is a mixed Rust-dialect and Rattle-dialect implementation.

## Reproduce

The reference is [pmtiles 3.8.2](https://pypi.org/project/pmtiles/3.8.2/). This is an independent implementation of the documented subset, not a replacement for the entire upstream package. No upstream implementation or dataset is bundled.

From a clean checkout with Python 3.12 and rustc 1.90.0 on PATH, run:

~~~sh
python -m pip install '.[test]'
python -I test_api.py
python -I test_api.py --bench
~~~

The benchmark generates deterministic inputs before timing. Every call is checked against the upstream result. Both compiled paths include conversion, process launch, I/O and output construction. The Rust control uses the same kernel with dialect declarations and proof annotations removed. The test command prints raw nanosecond samples. Shared host timings vary.

## Measurements

Wall time in milliseconds on one shared Linux x86_64 host. Python 3.12.16, rustc 1.90.0 (1159e78c4 2025-09-14), Rattle 3237c1496. Each time is the median of 16 calls. The last columns show the minimum speedup and time saved across four blocks, using the faster of the two Python medians in each block.

| n | Upstream | Specialized Python | Rust | Rattle | Min speedup | Min saved (ms) |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 0.0414 | 0.0300 | 4.7621 | 1.7373 | 0.0102x | -2.728 |
| 50000 | 699.0336 | 485.7213 | 95.2615 | 100.2989 | 4.3441x | 359.945 |

The large-input target is at least 2x speedup and 10 ms saved in every block. Startup dominates small inputs. Differences between the two compiled builds on this host do not establish a general speed advantage for either language.

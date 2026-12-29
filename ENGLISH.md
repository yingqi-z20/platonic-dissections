# Congruent dissections of solid Platonic polyhedra

[中文](README.md) · [Index of 48 explicit cases](CATALOG.md) · [Prior work](PRIOR-ART.md) · [Reproduction](REPRODUCE.md) · [Look up a solid and a count](https://platonic-dissections.zhangyingqi-150.chatgpt.site/) · [Tetrahedron sections](https://platonic-dissections.zhangyingqi-150.chatgpt.site/t8.html) · [Octahedron viewer](https://platonic-dissections.zhangyingqi-150.chatgpt.site/octahedron.html)

This is a collection of AI-assisted research notes, data and checkers, released for review. The proofs have not been peer reviewed or formalized. No priority claim is made. Most of the technical notes are in Chinese.

## What counts as a dissection?

A solid $P$ is the union of $k$ isometric images of a single set $Q$, with pairwise disjoint interiors. Each copy is a finite union of full-dimensional closed convex polyhedra. A single isometry moves the entire copy. Reflections and disconnected parts are allowed unless a stronger property is specified. The parts need not be similar to $P$. The viewer demonstrates congruence without any guarantee of collision-free disassembly.

## What changed in v0.3.0

The [600-row index](份数表.csv) covers 302 solid/count pairs through 120 copies, up from 296. The six additions are D14, D28, D100, I28, I50 and I100. T, C, O, D and I denote the regular tetrahedron, cube, octahedron, dodecahedron and icosahedron. An empty entry leaves the existence question open in this collection.

The [explicit catalog](CATALOG.md) indexes 98 records for 48 distinct pairs (19 T, 27 O, 2 I). It adds reproducible data for T8, T24, T28, I14 and I28. All 23 cases listed with path-connected interiors have a construction using only proper motions. Different tables for a given count can have different properties.

* [T8](research29/main/T8/README.md) and [T16](research29/main/T16/connected.md) have constructions using only proper motions with path-connected interiors. T8 admits a [direct coordinate check](audit/coordinates.py) on 6,192 convex hulls. T16 uses 35 seed tables, alternating cycles, a connected face graph and a geometric argument. The [older T16 viewer](https://platonic-dissections.zhangyingqi-150.chatgpt.site/t16.html) shows the previous mixed-orientation construction. The scale bounds apply only within the normalized models specified in the notes.
* [I14 and I28](research29/D14/ico/README.md) have explicit coordinates over the golden ratio. The [inverse check](audit/ico.py) matches all 82,740 and 165,480 target blocks respectively. I14 uses only proper motions. I28 uses both orientations. I14 was already covered by a general argument.
* [D14 and D28](research29/D14/README.md), [D100](research29/main/bars/D100.md), [D140](research29/D14/D140.md), [I50](research29/main/I50/README.md) and [I100](research29/main/bars/I100.md) rely on large-scale assembly arguments in addition to finite checks. D14 and I50 use proper motions.
* The [family manuscripts](families29/README.md) give proper-motion constructions for D and I at every positive multiple of six. Both solids admit $20\cdot 2^r$ copies for $r\ge0$, and D admits $100\cdot 2^r$ for $r\ge1$, allowing reflections. The last two families add 25 D and 12 I counts through one million relative to v0.2.0. Including individual additions gives 29 D and 15 I. Connectivity is unrestricted. The general step still needs human review.
* The [T7 draft](research29/main/T7/README.md) derives a necessary condition for seven properly congruent copies. Their relative motions must generate a dense subgroup of $\mathrm{SE}(3)$. A 40-shard computation covers the last finite rotation group branch. Existence with proper motions remains open.

## What remains open

[T5](research29/T5/README.md) has new diameter and uniform vertex-neighborhood constraints. For [T11](research29/T11/README.md) there is a packing covering the boundary and missing exactly $441001/(24n^3)$ of the volume at multiples of 11 with $n\ge440$. A separate twofold cover does not give a dissection. [O13](research29/O13/README.md) has several conditional exclusions, including the model with octahedral orientations, three center preimages and subgroup cosets for each orientation group. The proposed exclusion for arbitrary groups of sizes 6, 6 and 1 was withdrawn. None of these three general existence questions or [unrestricted decidability](decidability/README.md) is settled here.

## Checking the evidence

Start with [the release audit](audit/v3.md) and [reproduction guide](REPRODUCE.md). Keep Python assertions enabled. The following checks use the standard library.

~~~sh
python3 -B lookup.py --check
python3 -B catalog.py --check
python3 -B audit/coordinates.py
python3 -B audit/ico.py
python3 -B research29/main/T7/compare.py
~~~

The last command compares archived runs. To recompute the final finite T7 branch, use `python3 -B research29/main/T7/verify.py -j 4` with a C++17 compiler.

## Two compact examples to check first

**A regular tetrahedron in seven parts.** Take the simplex of nonnegative four-vectors with coordinate sum 14. The first three placements are powers of the cycle on coordinates 0, 1, 2. The other four are $x\mapsto e_3+p(x-e_0)$, where $p$ ranges over the powers of the cycle $(0\ 2\ 1\ 3)$. Two reverse orientation. Each of three tables covers all 33,096 chambers once. Mixing the tables in bands gives a path-connected prototype that stays path-connected after removal of any set of one-dimensional Hausdorff measure zero. Interior connectivity is [obstructed for these placements](connected/T7-obstruction.md). See the [construction](tetra7/README.md), [data](tetra7/t7.hex) and [inverse check](tetra7/backward.py).

**A regular octahedron in five parts.** On $|x|+|y|+|z|\le20$ take the identity, the two nontrivial cyclic coordinate shifts, and
$$
(x,y,z)\mapsto(-x-1,1-y,z),\qquad
(x,y,z)\mapsto(x+1,-z,y-1).
$$
All five placements preserve orientation. The [8,981-byte seed](five/seed5.z) covers 95,880 rank regions with multiplicity one. Six compatible relabellings of this seed and a [band construction](connected/lemma.md) yield a prototype with path-connected interior. See the [proof](five/README.md). A [second construction](octa5/正八面体五等分.md) uses 3,196 whole cells per part and permits point contacts.

Run from the repository root with Python 3.10+ and assertions enabled.

```sh
python3 -B five/check.py
python3 -B tetra7/check.py --original
python3 -B tetra7/backward.py
python3 -B recheck.py examples
```

## Attribution

[4454aa’s PR #1](https://github.com/yingqi-z20/platonic-dissections/pull/1) supplies alternative certificates for T16, T48, O32 and O96. All four pass the coverage check and the flag and component recount. They use both orientations. We thank 4454aa for sharing them. The [four merged records](certificates/4454aa/README.md) are included in the 98 records and add no new solid/count pairs. See [prior work](PRIOR-ART.md) for the forum announcement, pinned sources, comparison by claim, and limits of the text and code screening. No claim of priority or independent discovery is made.

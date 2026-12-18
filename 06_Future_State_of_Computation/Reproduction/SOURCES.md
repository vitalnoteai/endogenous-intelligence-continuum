# Chapter III replication record

This implementation was developed from the manuscript descriptions. It evaluates selected mathematical mechanisms. No original language runtime, proprietary engine or external decision service is invoked. The data extracts are embedded in the JavaScript expressions. The source arrays are constants read before the individual clocks start. Preparation, fitting and execution for each method begin from the same fixed inputs.

## Checking the extracts

The extraction environment used CPython 3.12 with NumPy 2.3.5, scikit-learn 1.8.0, Matplotlib 3.10.8, pandas 2.2.3, SciPy 1.17.0 and SymPy 1.14.0. In the directory containing the five JavaScript files, run `python inputs.py` to compare the embedded values with the installed data and recorded job traces. Run `python inputs.py --write` in a copy to regenerate the arrays. Check package versions and platform distribution contents if a comparison differs. Runtime replay of the JavaScript requires none of these packages.

The experiments use three circularly interleaved timings per method within each timing group after an untimed audit pass. Times are wall-clock milliseconds from the host clock. The median, minimum and maximum describe only these local repetitions. Short measurements are sensitive to scheduling, clock resolution, memory reclamation and compiler warmup. Separate checks, code loading and offline data acquisition are excluded. Assertion counts include repeat consistency checks and individual proof conditions. They carry no interpretation as statistical sample sizes.

## 11 • Continuous measurements

The numeric samples are the scikit-learn distributions of three [UCI Machine Learning Repository](https://archive.ics.uci.edu/) datasets. All three carry the [Creative Commons Attribution 4.0 International license](https://creativecommons.org/licenses/by/4.0/). Numeric labels, scikit-learn corrections and feature selections are retained. No contributor endorses the study.

- R. A. Fisher (1936), [Iris](https://doi.org/10.24432/C56C76), four features
- S. Aeberhard and M. Forina (1992), [Wine](https://doi.org/10.24432/C5PC7J), thirteen features
- W. Wolberg, O. Mangasarian, N. Street and W. Street (1993), [Breast Cancer Wisconsin (Diagnostic)](https://doi.org/10.24432/C5DW2B), first ten features and numeric label only

The runtime uses every third WDBC row starting at index zero. This subsample was chosen during development to limit runtime. Each dataset receives one seeded split, then each selected test row receives two synthetic readings. Except in the composition stress the same items recur under every panel. The composition stress keeps every label-zero item and every fourth indexed item among the original test positions. Selection uses labels only to construct that panel. Ranking uses no test labels. The alternating pattern changes sign by coordinate. The wrong-axis panel generates that pattern and supplies a constant-sign direction. The known-variance control receives the actual scalar variance, uses the same declared direction and allows for persistent noise in the average. The uncorrected first measurement ignores the second reading. Other methods rank the unchanged provisional answer on the mean of the readings. Ratios are rounded to ten decimal places before the item index breaks ties.

## 12 • Temporal conditions on a measured grid

[Matplotlib](https://github.com/matplotlib/matplotlib/blob/main/lib/matplotlib/mpl-data/sample_data/jacksboro_fault_dem.npz) supplies the Jacksboro elevation grid. Only threshold codes computed from differences are distributed. The transformation takes absolute column increments, creates a three-level event code and adds two binary indicators for offsets of one and four rows at threshold 15. The extract samples every fifth row through row 315. Runtime uses every other extracted row, giving 32 rows of 402 positions. The first 20 rows fit the policy. Remaining rows test it. Model fitting includes the zero duration. The two latest-event controls respectively retain the newest arrival with a single duration and the newest eligible arrival with two durations. The two union controls respectively share one duration or use two. The imposed constant response lasts five positions. The unequal responses last two and eleven positions. The drift panel swaps them only in the test block.

## 13 • Measured task latencies

The new measurements in `raw13.json` have two arrays of 1,536 six-job rows. The first workload uses zlib compression at level 2 and the second sorts byte values. Tasks in a batch share a random contribution to input size. Each trace omits 24 warmup batches. Each task records completion using the monotonic performance counter, relative to the beginning of submission, rounded to whole microseconds. Jobs can wait on interpreter and operating system scheduling. The measured offset includes that waiting. Six workers give an upper bound on concurrent execution. Time of receipt and backup availability remain modeled.

Running `python collect13.py` collects a fresh, hardware-dependent sample into `new13.json`. To test new traces, work in a copy, substitute it for `raw13.json` and regenerate the arrays. The original uses four hex digits for each unsigned latency. The preparation script rejects traces outside the supported range. The optimizer numbers jobs from 0 to 5 and uses 6 for silence. It selects the sorted training element at zero-based index floor(quantile × count). Undocumented outcomes in empty training branches use the smallest order meeting the guaranteed floor. The charge on such a branch during fitting is zero. Independent training losses are expectations under the fitted product model, distinct from the replayed cost on the recorded training batches.

## 14 • Finite question menus

The source defines each query by an integer mask. Candidate i predicts the bit at index i, counting from the least significant bit. The allowed responses are binary. Masks can be reused. Equal-cost policies retain the earliest minimizing query in the specified order. Twelve deliberately constructed menus with one corruption, and four of those menus with two, produce sixteen finite problems. Each schedule is a subset of the deadline slots. The uniformly drawn schedule can contain zero errors. Every permitted subset is replayed, including those differing only after termination. The balanced method picks a feasible question minimizing the larger remaining branch volume. Every method recomputes the shortest feasible deadline. The count of states solved includes feasibility work across candidate deadlines and policy construction.

## 15 • Static import facts

The extraction parses installed Python sources from [pandas 2.2.3](https://pypi.org/project/pandas/2.2.3/), [SciPy 1.17.0](https://pypi.org/project/scipy/1.17.0/) and [SymPy 1.14.0](https://pypi.org/project/sympy/1.14.0/), skipping directories named test or tests. It retains intra-package import targets, including base modules and separately resolvable submodules. It discards self-relationships and duplicates. Only numeric graph incidence facts are embedded. No package source or documentation is redistributed. The installed builds yielded 2,582, 1,931 and 7,074 directed pairs respectively.

For each edit a generator selects a request uniformly and then a position in its current list uniformly. The first-entry intervention draws a random request and proposes its first listed provider. If that provider is already in the edited list the program falls back to uniform draws until finding an absent provider. The uniform intervention always uses those uniform draws. The checks compare all service counts, validate the assignments and cover cardinalities and incidence, and solve independently at initialization and every 25 edits. The primary deterministic work measure counts each adjacency entry examined in the repair searches, including initial search. It excludes the common greedy seeding and audit. The elapsed measurements include seeding.

## Matplotlib attribution

The numerical transformation is described above. The following notice and license accompany the sample-derived codes.

Copyright (c) 2012- Matplotlib Development Team. All Rights Reserved.

```text
License agreement for matplotlib versions 1.3.0 and later
=========================================================

1. This LICENSE AGREEMENT is between the Matplotlib Development Team
("MDT"), and the Individual or Organization ("Licensee") accessing and
otherwise using matplotlib software in source or binary form and its
associated documentation.

2. Subject to the terms and conditions of this License Agreement, MDT
hereby grants Licensee a nonexclusive, royalty-free, world-wide license
to reproduce, analyze, test, perform and/or display publicly, prepare
derivative works, distribute, and otherwise use matplotlib
alone or in any derivative version, provided, however, that MDT's
License Agreement and MDT's notice of copyright, i.e., "Copyright (c)
2012- Matplotlib Development Team; All Rights Reserved" are retained in
matplotlib  alone or in any derivative version prepared by
Licensee.

3. In the event Licensee prepares a derivative work that is based on or
incorporates matplotlib or any part thereof, and wants to
make the derivative work available to others as provided herein, then
Licensee hereby agrees to include in any such work a brief summary of
the changes made to matplotlib .

4. MDT is making matplotlib available to Licensee on an "AS
IS" basis.  MDT MAKES NO REPRESENTATIONS OR WARRANTIES, EXPRESS OR
IMPLIED.  BY WAY OF EXAMPLE, BUT NOT LIMITATION, MDT MAKES NO AND
DISCLAIMS ANY REPRESENTATION OR WARRANTY OF MERCHANTABILITY OR FITNESS
FOR ANY PARTICULAR PURPOSE OR THAT THE USE OF MATPLOTLIB
WILL NOT INFRINGE ANY THIRD PARTY RIGHTS.

5. MDT SHALL NOT BE LIABLE TO LICENSEE OR ANY OTHER USERS OF MATPLOTLIB
 FOR ANY INCIDENTAL, SPECIAL, OR CONSEQUENTIAL DAMAGES OR
LOSS AS A RESULT OF MODIFYING, DISTRIBUTING, OR OTHERWISE USING
MATPLOTLIB , OR ANY DERIVATIVE THEREOF, EVEN IF ADVISED OF
THE POSSIBILITY THEREOF.

6. This License Agreement will automatically terminate upon a material
breach of its terms and conditions.

7. Nothing in this License Agreement shall be deemed to create any
relationship of agency, partnership, or joint venture between MDT and
Licensee.  This License Agreement does not grant permission to use MDT
trademarks or trade name in a trademark sense to endorse or promote
products or services of Licensee, or any third party.

8. By copying, installing or otherwise using matplotlib ,
Licensee agrees to be bound by the terms and conditions of this License
Agreement.

License agreement for matplotlib versions prior to 1.3.0
========================================================

1. This LICENSE AGREEMENT is between John D. Hunter ("JDH"), and the
Individual or Organization ("Licensee") accessing and otherwise using
matplotlib software in source or binary form and its associated
documentation.

2. Subject to the terms and conditions of this License Agreement, JDH
hereby grants Licensee a nonexclusive, royalty-free, world-wide license
to reproduce, analyze, test, perform and/or display publicly, prepare
derivative works, distribute, and otherwise use matplotlib
alone or in any derivative version, provided, however, that JDH's
License Agreement and JDH's notice of copyright, i.e., "Copyright (c)
2002-2011 John D. Hunter; All Rights Reserved" are retained in
matplotlib  alone or in any derivative version prepared by
Licensee.

3. In the event Licensee prepares a derivative work that is based on or
incorporates matplotlib  or any part thereof, and wants to
make the derivative work available to others as provided herein, then
Licensee hereby agrees to include in any such work a brief summary of
the changes made to matplotlib.

4. JDH is making matplotlib  available to Licensee on an "AS
IS" basis.  JDH MAKES NO REPRESENTATIONS OR WARRANTIES, EXPRESS OR
IMPLIED.  BY WAY OF EXAMPLE, BUT NOT LIMITATION, JDH MAKES NO AND
DISCLAIMS ANY REPRESENTATION OR WARRANTY OF MERCHANTABILITY OR FITNESS
FOR ANY PARTICULAR PURPOSE OR THAT THE USE OF MATPLOTLIB
WILL NOT INFRINGE ANY THIRD PARTY RIGHTS.

5. JDH SHALL NOT BE LIABLE TO LICENSEE OR ANY OTHER USERS OF MATPLOTLIB
 FOR ANY INCIDENTAL, SPECIAL, OR CONSEQUENTIAL DAMAGES OR
LOSS AS A RESULT OF MODIFYING, DISTRIBUTING, OR OTHERWISE USING
MATPLOTLIB , OR ANY DERIVATIVE THEREOF, EVEN IF ADVISED OF
THE POSSIBILITY THEREOF.

6. This License Agreement will automatically terminate upon a material
breach of its terms and conditions.

7. Nothing in this License Agreement shall be deemed to create any
relationship of agency, partnership, or joint venture between JDH and
Licensee.  This License Agreement does not grant permission to use JDH
trademarks or trade name in a trademark sense to endorse or promote
products or services of Licensee, or any third party.

8. By copying, installing or otherwise using matplotlib,
Licensee agrees to be bound by the terms and conditions of this License
Agreement.
```
# Chapter V numerical inputs

The complete studies run offline. To check the embedded numbers, run `python inputs.py` from this directory with NetworkX and scikit-learn installed. The check needs local copies of the two NIST text files or web access to NIST. The helper `digitdata.py` emits the compact digit stream. Input transformations for the three remaining measurement studies are in `inputs.py` and each study function. The benchmark inputs exclude predictions, policy choices and solution labels.

## Network topology

Day 21 uses the 78 undirected adjacencies from Wayne W. Zachary, “An Information Flow Model for Conflict and Fission in Small Groups,” Journal of Anthropological Research 33 (1977), pp. 452–473. The [NetworkX documentation](https://networkx.org/documentation/stable/reference/generated/networkx.generators.social.karate_club_graph.html) describes the numbering convention. Only binary incidence is retained, with synthetic capacities and perturbations. No membership labels or names are used.

## Digit images

Day 22 adapts E. Alpaydin and C. Kaynak (1998), [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI Machine Learning Repository, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The first 960 records of the [scikit-learn subset](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html) were reduced to sixteen integer block sums and reordered by checkerboard parity. Labels were preserved. The underlying data license continues to apply to the adapted samples.

## Measurement series

Days 23–25 use numerical observations from the National Institute of Standards and Technology, NIST/SEMATECH e-Handbook of Statistical Methods, [DZIUBA1.DAT](https://www.itl.nist.gov/div898/handbook/datasets/DZIUBA1.DAT) and [LEW.DAT](https://www.itl.nist.gov/div898/handbook/datasets/LEW.DAT). See [NIST terms for non-SRD data and works](https://www.nist.gov/open/license#fairuse). The benchmark adaptations on 15 December 2026 preserve file order, subset observations, encode resistance as integers relative to 28, map dates to week indices from 1 January 1980 and apply the study-specific transformations described in each program. All operational interpretations are constructed for these tests. No endorsement by NIST is implied.

NIST employee works generally fall outside US copyright under 17 USC §105. Foreign copyright may apply. NIST provides these measurements as a public service without warranty, including any assurance of accuracy, fitness, merchantability or noninfringement. The full NIST notice concerning use, redistribution, lack of warranties and release of liability is incorporated by reference from the [NIST data licensing statement](https://www.nist.gov/open/license), under Fair Use of Other NIST Data/Works. The transformations and all interpretations are the responsibility of the study authors.
2026f 4.61.1 1.8.0
26 84331
/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf 57f73e11f51999432bf7ab22ce55b6f945d5eca1bf824404cfa9ec2e3718c84e
/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf 8cb29f7db250ebb2551a6ce2c1e0bfd5a0eb520e9e233370db0493e82e1f36f7
/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf 89c3c497f618fdaa0b2d1e98fef93582f28c71debd2c4a8cdf41f190ced2909d
/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf 9d7583b7dc9e812afd32a14280c5cac3160012efe50c8d08938f4fea266ff67f
/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf bade59d822652f76e6941aa87b40a87c13d1cc70db98ededb5011127efafd1d3
/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf 9caef765d2e891c10dd73658894f01e660fe0c1c83e0bda7d6edf561d8f623d4
/usr/share/fonts/truetype/open-sans/OpenSans-Regular.ttf e64e508b2aa2880f907e470c4550980ec4c0694d103a43f36150ac3f93189bee
/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf 54bf827eb99404e8f430c330ad30f063334f637eba0109b6a18d4f566a8e9dd8
/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf 5883330d94debd992952cd8f0571b225f478c2d797d3f36c7521b0a5c9bde0f2
/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf a4c5bc453ca281d90ea079e596da7ae0dfeb5777497c29ec254e76d97ff6f890
/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf aac3f559445d23f0f567a243f91f3f6ad6cb4b5cafa1521a3479fffe0637f0bd
/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf e83493c945848ecd4a9ad0f6d19164541a0d3e23a9c952304a00a46e00272ac5
/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf 0af0ff2be8f84910fb21ec5fe1b6b7395e3073250502a334baf6ca2f860c88fe
/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf 1b5f2da6f4cadce4c05b9ecebe3a6fcd374eb95ae443605e799f4c3287978939
/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf 443a4dbd694b6e4689925947b456e0532e10b19c90fa32eb39ea6c2cd9db9ebd
/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf 5894a3649b213cf5b2d673b6e7a871815fd1d120fa68a463592f27db14eae323
/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf 0d3c03d1b667192f91223660a3163325cf83132662fe4d9f7d6e596bf7a995c2
/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf ddce09ee3483b2d5faf61f0baba8592e76e0ac6dd4ab36683e5334c288bf5eef
27 34808
/usr/share/fonts/truetype/noto/NotoSansSymbols-Regular.ttf 24b615ceb7d50a2c09060664ca9e24a160c9beb6bfca0563e8359369a4bc0993
/usr/share/fonts/truetype/noto/NotoSansMath-Regular.ttf 8242bd1e55368b27e32455260754cf9aa58f3ad7ea80664b66c21f1b09910d6c
/usr/share/fonts/truetype/noto/NotoSansSymbols2-Regular.ttf 876598db5f1e3bef2bc77c4d94c5b0d5d2c1620be4878a06f18fb5434e331688
28 43531
29 39859
30 29462

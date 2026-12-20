# P5 set C · task specification

This set was written by an AI task author on the shared machine. The author does not grade, certify, choose a candidate or hold assessment entropy. The custodian supplies different 32-byte entropy files for the public planning pilot and the held assessment. The two roles of custody and grading remain separate.

## Draw and records

For each of D09, D13, D23 and D25, generate 16 planning groups and 96 assessment groups in separate draws. Within each draw, the domain order is fixed as listed. Group numbers start at zero within each domain. The service law, both calibration stages, program pair and test graphs use separate deterministic random streams derived from the draw entropy, domain, group number and purpose. No performance information enters sampling. Use the first valid draw, without choosing among seeds.

Run from a folder containing `author.py`, `validate.py`, `bodies.json` and the custodian's `entropy.hex` (64 ASCII hex digits followed by LF). Use 16 in place of 96 for planning.

```text
python -IB author.py --entropy entropy.hex --groups 96 --out .
python -IB validate.py . --groups 96
```

Each JSON file holds a list in identical order. Only `input.json` contains candidate-facing material. Its service loss table has world rows and action columns. The assessor alone receives the two stage indices, polarity bits and true test worlds in `key.json`. `service.json` records the raw measurement parameters, units, two actions and two worlds for independent reconstruction. Do not expose calibration validation labels during fitting. Do not expose test worlds or service metadata to the candidate.

## Independent instruments

The frozen 12-body source file has SHA-256 `511dfa85ae8b592288ecceaf5e880d215a4707085f530d84997b0c2bec1d121b`. A uniform ordered sample without replacement selects two distinct library entries. Each receives a separate fair polarity bit. An instrument reading is the index of the larger P4 aggregate, XOR its assigned polarity. Discard ties on the selected program while keeping the program and polarity fixed. The two columns of link destinations can be exchanged to orient a strict reading to the desired bit.

Every node has a class in 0–2 and two positive readings in 1–20. All three classes occur. Each directed map has one cycle of length 5 through n−2 and a chain of at least two nodes entering that cycle. Generate the map from an independently shuffled node order. Attach remaining nodes to earlier nodes. Fit and validation graphs contain 7–10 nodes, test graphs 11–14.

Each stage receives 12 fit rows (six per label) and four separate validation rows (two per label), shuffled within their blocks. Retain a calibration block only if exactly one of the 24 program and polarity combinations explains all 16 labels. A tied prediction never explains a labeled observation.

Each group contains four adjacent test pairs. The selector determines which of two banks to read. Their true readings oppose each other. The selected bank gives the world and the action with the smaller loss in that row is correct. In two pairs, reverse only the selector's links. In the other two pairs, reverse both banks' links and keep the selector unchanged. Every reversal changes the world. The eight items contain each selector and world combination exactly twice. Pair types, initial orientation and the ordering of service actions and worlds vary independently. The 32 calibration and 12 original test graphs are distinct even after disregarding link-column order. Only required pair transformations reuse graphs.

## Four fictional service laws

Both alternatives must satisfy the declared limits in each world. Evaluate every row and column and require opposite strict minima. One mistaken action adds at least one integer native unit. The eight items are repeated measurements of their single group. No physical infrastructure or live records are involved.

### D09 · aggregate review queue

Actions are two review orders. Two flagged batches (0 and 1) are available at time zero. Task 2 is a routine check arriving at `checkin`. A single reviewer completes all three in the listed order, placing the routine check in between. Each starts at the later of release and the previous finish. All work must finish within `shift`. World w identifies the sole genuinely delayed batch. The other flagged batch is a false alert and is still reviewed. Loss is `reports[w] * max(0, finish[w] - grace[w])` late report-minutes. There are no individual records.

### D13 · offline supply with a lossy line

An action lists local and remote MWh during one hour. For every four sent remotely one is lost. Remote output must be a multiple of four, under both the generator and line limits. Local output plus required reserve must fit local capacity. Local output plus three quarters of remote output must equal load exactly. A world gives the respective pair of unit prices. Loss is the sum of each source's generated MWh times its price, in dispatch credits. A fixed load is met in both worlds.

### D23 · two-day pallet deliveries

An action specifies pallets received on days one and two. Starting with `opening` units, receive each shipment before filling that day's entire order. Enforce physical dock capacity, storage space at receipt, minimum stock after each order and final stock exactly at the minimum. Both shipments together equal day-two demand. The world gives staffed capacity on day two. Any extra handling is possible up to the physical dock limit. Loss in landed shipment credits is total pallets times freight, plus day-one closing inventory above minimum times rent, plus day-two arrivals above staffed capacity times overtime.

### D25 · seasonal field allocation

Two plots receive the irrigation amounts in the action and rainfall amounts in the world. Irrigation plus protected carryover cannot exceed available water. For each plot, water above saturation contributes to runoff. Water below saturation is a deficit. Total runoff must not exceed the runoff limit and neither deficit may exceed the stress limit. Loss in kg is the sum of each plot's positive coefficient times its squared deficit. Both actions serve the same plots.

## Scope

The loss mechanisms and graph inputs are synthetic. The staged instruments are deliberately composed from the source vocabulary. The test measures selection, calibration and composition under these laws. It cannot demonstrate autonomous procedure discovery or field accuracy.

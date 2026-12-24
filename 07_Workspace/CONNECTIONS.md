# Running the EIC workspace

[Open the local workspace](http://127.0.0.1:8714/) · [Skill catalog](http://127.0.0.1:8714/api/skills) · [OpenAPI schema](http://127.0.0.1:8714/openapi.json)

This is a single-user, local workspace. The front page is one conversation with EIC through `eic.request`. The search box opens every other skill directly.

## Start or restart

Use Python 3.13 or later and a virtual environment. From `07_Workspace`, run `python -m pip install -r requirements.txt` once, then

```bash
python -B -m bridge.start
```

This starts EIC together with its language model ([what else that needs](README.md#start)). `python -B -m bridge.server` starts EIC alone. It then uses any language model that answers on this computer (ports 8820, 8080, 11434 and 1234) or at the address in `EIC_MODEL_URL`. Stop with Ctrl+C.

Keep the server on loopback. There is no multiuser authentication or remote deployment. The experiments that run the 30 original simulators ([autonomous research](NATIVE.md), [language expansion](EVOLUTION.md) and [procedure transfer](RESEARCH_LOOP.md)) also need `requirements-native.txt` and the registered ZIP.

What EIC remembers is kept in the folder named by `EIC_STATE_DIR`, or in `~/.eic/continuum`. All other settings stand in the [guide](README.md#start).

## Ask EIC

The entry is `eic.request`. The first call needs only your request:

```bash
curl -s http://127.0.0.1:8714/api/skills/eic.request -H 'Content-Type: application/json' -d '{"request": "What is the least common multiple of 12 and 18?", "wait_seconds": 60}'
```

| Field | Meaning |
| --- | --- |
| `request` | What you want, in your own words |
| `files` | Files to work with: `[{"name": "table.csv", "base64": "…"}]`. EIC finds them in the folder `data` |
| `wait_seconds` | How long this one call may take. If EIC is not done by then, the reply says how far it is |
| `within_seconds` | How long you are prepared to wait in all, over several calls |
| `regarding` | The `id` of an earlier request, to go on with it: to ask how far it is, to add something, or to say what became of it |
| `outcome` | What became of the answer: `{"correct": false, "answer": "the right one, if you know it", "remark": "what was wrong"}`. EIC learns from it |
| `examples` | Worked examples, if you want EIC to find the rule behind them |
| `data` | The fields of a skill that EIC named |
| `settle` | Take the best guess now |
| `stop` | Stop working on that request. What it taught is kept |
| `project` | Requests in one project share what EIC remembers. `local` unless you name another |
| `public_sources` | Set it only if this request may be sent to an outside data service |

Files that EIC hands over are listed in the reply under `files` and fetched from `/api/work/{project}/{id}/{name}`.

`eic.state` shows what the system knows, what it is working on, how good its own forecasts are and which methods it has built.

## Use a source

Choose **Research → Search publications**, enter public terms, then choose **Run skill**. Check the destination and fields before choosing **Send request**. Inspect the result, open **Sources**, then export the JSON. Reopening the run restores the recorded response without submitting another query. Editing the request removes the prior result from the current view. Exported data can contain submitted content and query URLs.

| Provider or skill group | Current scope |
| --- | --- |
| [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) | Bibliographic metadata and DOI links |
| [World Bank](https://datahelpdesk.worldbank.org/knowledgebase/articles/898581-api-basic-call-structures) | Annual country and indicator series |
| [USGS](https://earthquake.usgs.gov/fdsnws/event/1/) | Earthquake catalog with bounded time and magnitude filters |
| Documents and data | Profile CSV, check CSV or JSON fields, search text by line, compare versions, export Markdown or text |
| Artifacts and media | Build SVG charts and HTML slide decks, inspect WAV and MP4 headers up to 2 MiB |
| Research | Search 30 atlas entries, inspect 15 development mechanisms, invoke the D14 allocation and D02–D04 dispatch operators within their stated limits |
| Autonomous research | [Run native models](NATIVE.md) in 30 domains, select follow-up tests and predict the results of fresh replications. |
| Language expansion | [Learn and compose operations](EVOLUTION.md) on earlier observations and apply qualified operations to new sequences. |
| Reasoning | [Discover](REASONING.md) develops and checks procedures across the 30 recorded domains. [Stream procedures](STREAMS.md) learn from ordered sequences and can compose previously learned methods. |
| Learning | Practice on the dispatch simulator, fit normalized CSV observations, forecast, check outcomes, correct evidence and inspect project memory. The station calculator also accepts explicit W and kW inputs. |
| Automation | Run up to six stateless local skills with explicit result references. Call persistent learning skills directly. |

Public sources receive only their own request parameters. Provider results are evidence to inspect. A completed request alone establishes neither factual correctness nor validation. Stop waiting dismisses the client request. A provider may still process a request already sent.

## Connect an intelligence runtime

- **Python** callers import `catalog` and `execute` from [bridge.registry](bridge/registry.py). For example, `execute("data.profile", {"csv_text": "name,units\nA,4\nB,8"})` runs locally. External access requires `allow_public=True`.
- **HTTP** callers discover input schemas at `GET /api/skills`, then send a JSON object to `POST /api/skills/{name}`. For public reads only, confirm the catalog's exact host with the `X-EIC-Destination` header. This is a routing confirmation, not authentication. The server exposes an [OpenAPI](https://spec.openapis.org/oas/v3.1.1.html) description.
- **MCP** hosts can start the same environment's Python executable with arguments `-B -m bridge.mcp_server` and working directory `07_Workspace`. The [stdio server](bridge/mcp_server.py) exposes 15 tools that keep nothing by default. `--project-memory` adds the 35 that learn and remember, `eic.request` among them. Enable it only for a trusted host. `--public-data` adds three public reads.
- Each completed call returns its ID, skill, destination, UTC timestamp, duration, input and result hashes, summary, data, sources and limitations. These hashes support comparison. They provide no independent authenticity guarantee.
- To add a skill, define a bounded `Inputs` model and a handler returning `Result` using [contracts.py](bridge/contracts.py). Register the module's `SKILLS` list in [registry.py](bridge/registry.py), add tests, then restart. The current form renderer supports flat strings, enums, dates, numbers and file inputs. Treat credentials, write actions and external authorization separately before adding any service with side effects.

Project memory persists outside the checkout. A tab remembers the last project used for learning. Open `http://127.0.0.1:8714/#memory/PROJECT` for its recent records, or append `/RUN` with a 32-character run ID. These links only open existing observations on the same computer. Use non-sensitive inputs. External writes, authenticated multiuser workspaces and production deployment remain open. See the [architecture review](INTEGRATION.md).

## Tests

From `07_Workspace`:

```bash
python -m unittest discover -s tests -p "test_*.py"
```

```bash
node tests/browser.js
```

The second drives the real page in Chromium at desktop and phone widths and needs Node with Playwright. It teaches EIC a new kind of request, reloads, asks again, then opens the individual skills. [evaluate.py](evaluation/evaluate.py) measures what EIC can learn to do, from outside, over HTTP.

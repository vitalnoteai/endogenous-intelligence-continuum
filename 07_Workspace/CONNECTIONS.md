# Running the EIC workspace

[Open the local workspace](http://127.0.0.1:8714/) · [Skill catalog](http://127.0.0.1:8714/api/skills) · [OpenAPI schema](http://127.0.0.1:8714/openapi.json)

This is a single-user, local workspace. It shares the Vector Cut signature, fonts, styles, responsive layout and icon set with the [offline example](preview/index.html). Clients can invoke skills directly. **Invent** opens the [local learning runtime](LEARNING.md). Free-form chat requires a model integration.

## Start or restart

On Windows, double-click **Open EIC.cmd** in this folder. The first time it sets up its own Python environment. Elsewhere run `python -m bridge.server`.

A link opens in the browser and signs it in for 30 days. Each link works once and lasts ten minutes. If the page says that the browser is not signed in, start EIC again, even while it is running, and a new link opens. A program of your own gets a pass from `python -m bridge.door --pass` and sends it as `Authorization: Bearer <pass>`. The links in these documents work in a browser that is signed in.

On the current Windows machine, run the following from the repository root if the server is stopped.

```powershell
Set-Location 07_Workspace
& "$env:LOCALAPPDATA\EIC\workspace-venv\Scripts\python.exe" -B -m bridge.server
```

On a new machine, use Python 3.14 and a virtual environment. From `07_Workspace`, run `python -m pip install -r requirements-native.txt` for all 51 skills, then `python -B -m bridge.server`. [Autonomous research](NATIVE.md), [language expansion and its follow-up](EVOLUTION.md) also need the registered ZIP. [Procedure transfer](RESEARCH_LOOP.md) also uses the ZIP. Learning how to search and [testing a repair](verification/p11/WORKSPACE.md) need the scientific environment. The remaining skills use `requirements.txt`. Keep the server on loopback. Stop with Ctrl+C. There is one owner and no remote deployment.

## Use a source

Choose **Research → Search publications**, enter public terms, then choose **Run skill**. Check the destination and fields before choosing **Send request**. Inspect the result, open **Sources**, then export the JSON. Reopening the run restores the recorded response without submitting another query. Editing the request removes the prior result from the current view. Up to 20 runs remain in memory in the current tab. Refreshing clears them. Exported data can contain submitted content and query URLs.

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
- **MCP** hosts can start the same environment's Python executable with arguments `-B -m bridge.mcp_server` and working directory `07_Workspace`. The [stdio server](bridge/mcp_server.py) exposes 15 local tools by default. The optional `--public-data` argument enables three public reads. Separately, `--project-memory` enables 15 tools with access to local records, including writes and withdrawals. Enable this only for a trusted host.
- Each completed call returns its ID, skill, destination, UTC timestamp, duration, input and result hashes, summary, data, sources and limitations. These hashes support comparison. They provide no independent authenticity guarantee.
- To add a skill, define a bounded `Inputs` model and a handler returning `Result` using [contracts.py](bridge/contracts.py). Register the module's `SKILLS` list in [registry.py](bridge/registry.py), add tests, then restart. The current form renderer supports flat strings, enums, dates, numbers and file inputs. Treat credentials, write actions and external authorization separately before adding any service with side effects.

Project memory persists outside the checkout. A tab remembers the last project used for learning. Open `http://127.0.0.1:8714/#memory/PROJECT` for its recent records, or append `/RUN` with a 32-character run ID. These links only open existing observations on the same computer. Use non-sensitive inputs. External writes, authenticated multiuser workspaces and production deployment remain open. See the [architecture review](INTEGRATION.md).

## Verification

From `07_Workspace` run `python -B -m unittest discover -s tests -p "test_*.py"` with the server dependencies installed. From a Python environment with Playwright and Chromium, run `python -B tests/workspace.py` against the running server. Add `--live` for the public Crossref check.

On 20 December 2026, 78 automated tests passed with the scientific dependencies and registered ZIP installed. The local archive check is skipped when the ZIP is absent. The [native experiments](NATIVE.md) and [language studies](EVOLUTION.md) have separate reproducibility checks. The browser checks in `tests/native_browser.py` and `tests/language_browser.py` use temporary projects and include synthetic fixtures for interface testing.

On 19 December 2026, 34 automated tests passed, including a separate MCP client process. Live reads succeeded against the three public providers. The desktop browser fetched eight Crossref records and verified the source links, export and reopened receipt. At 390 × 844 and 320 × 690 the same checks passed using a chart generated from a new CSV. These are connection and interface checks. They do not evaluate autonomous intelligence.

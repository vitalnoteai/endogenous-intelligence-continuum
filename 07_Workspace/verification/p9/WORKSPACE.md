# Solve a written project

Open the [local workspace](../../CONNECTIONS.md) and choose **Solve a written project**. The included development example is a gallery selection. Run it to see how EIC combines inventory, frame measurements and two inconsistent limits. The higher priority survey determines the available span. Download the selected works as **gallery.csv**.

Choose **Change requirements** on the result and enter “The upper limit on total span is 165.” Leave the changed sources empty. The revised result should select a different pair of works. Open **Original project** to check the first decision or make another independent revision.

## Your own project

1. Choose a project name for local storage. Describe the objective in short English sentences. Identify the fields to include and name the output CSV.
2. Attach the source files together. Each table needs an **id** column. The input box also accepts a JSON object mapping file names to their text. The [input guide](INPUT.md) covers the supported concepts, units, evidence priorities, diagram and specification formats.
3. Run once and inspect the active requirements and decision record. Download the CSV only after checking the interpretation against the request. A held result gives a reason and has no download.
4. Use **Change requirements** to revise the initial request. An attachment with the same name replaces its older version. A new name adds evidence. The original stays in **Project memory** along with the revision and its source hashes.

All processing and storage are local. The workspace uses the same solver as the frozen study. Its checks verify the interpreted requirements. The independent exam grading and isolated resource measurements apply only to the separately recorded campaigns. Local projects never count toward a milestone.

## API example

From the workspace directory with its Python environment active, the same skill is available in the registry.

```python
from bridge.registry import execute

first = execute("eic.projects", {"project": "Exhibit"})["result"]["data"]
revision = execute("eic.projects", {
    "project": "Exhibit",
    "initial": first["run"],
    "brief": "The upper limit on total span is 165.",
    "documents": "{}",
})["result"]["data"]
print(revision["answer"]["artifact"])
```

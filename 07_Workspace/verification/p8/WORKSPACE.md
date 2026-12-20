# Inspect a plan or teach EIC a new installation

Start the [local workspace](../../CONNECTIONS.md), select **Test a service plan** and run the default railway freight example. Each run stores the chosen plan, measurements and service checks in **Project memory**.

## Open a reviewed case

1. Choose a service, campaign, installation and job number. **Reviewed case** uses the published controls and workload. It checks the selected setting, artifact, full response table digest and observation count against the saved submission.
2. Read **Measurements used** and **Six selected components**. The original bar shows how many simulator readings the general planner needed. The selected bar covers that job only. Expand the controls, full artifact or measured settings to inspect the decision.
3. Under **Three reviewed campaigns**, the site column identifies the installation calibrated in each campaign. Each cost covers a group of three jobs and its share of preparation. **Explore all 30 domains** opens the [90 comparisons](MATRIX.md). Choose a percentage to load that case.

## Run fresh work

**New workload** keeps the current installation and program and generates a new job. Try this from a first-campaign case on a site that has no learned plan yet, then from campaign three. Each job has different observations, so compare the number of measurements and the service checks. For paired results on identical jobs, use the [reviewed study](RESULTS.md).

**New installation** starts with a new hidden layout, learns from six new histories and tests the program on a separate job. Inspect **How the new rule was learned**. Then choose **New workload** on that result to reuse the program without another calibration. Reopen the calibration from **Project memory** to work with it again. When entering the calibration ID manually, keep its project, domain and installation number.

Local experiments never change the reviewed decisions. One successful job shows that the plan worked on that job. The [three campaigns](RESULTS.md) test the cost of learning over many jobs on stable installations.

# Witnessed run requirements (Tier 4C)

Tier 4C lets an outside group check new-seed results without the private Physenic runtime leaving the maintainer's control. It verifies that the stated procedure ran on seeds nobody chose and that the records were not altered afterwards. It does not verify the generator's code; that needs Tier 4B.

1. The replicator registers and publishes their registration identifier. Seeds come from `python 08_External_Replication/derive_seeds.py "<identifier>"`.
2. The maintainer commits a GitHub Actions workflow to a public branch before the run. The replicator reviews it and records the workflow file's commit hash in their hash log.
3. The workflow prints the runner image identifier, the SHA-256 of the runtime build used, the seeds file and its SHA-256, and every section 3.6 setting it passes to the generator.
4. The workflow writes structural records in the schema of `03_Data/EIC/causal_discovery_validation.json` and controller records in the schema of `03_Data/EIC/unified_comparison.json`, one record per seed and condition, with full promotion receipts for every forwarded candidate.
5. Records are uploaded as workflow artifacts. Their SHA-256 values are printed in the job log before upload, so a later substitution would be visible.
6. The same job runs `check_tier4.py --label 4C --seeds seeds.json` and uploads `tier4_report.json`. The replicator downloads the artifacts, verifies the hashes against the log, and rescores them with their own procedure code as well.
7. No reruns. If the job fails for infrastructure reasons before writing records, it may be restarted once, and the failed run's link goes in the report. A run that writes records stands.

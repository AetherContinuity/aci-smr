# CNME-L01 — acquisition artifact audit

Date: 2026-12-20. Read-only evidence review preceding this record. Frozen research protocol unchanged.

## Observations

Runs [50525931110](https://github.com/AetherContinuity/aci-smr/actions/runs/50525931110) and [50530005749](https://github.com/AetherContinuity/aci-smr/actions/runs/50530005749) each list three unexpired provenance artifacts. Sizes per run: ENDF 683 bytes, JEFF 667 bytes, TENDL 18807 bytes. The workflow at reviewed commit e25ebcc uploads only output/ containing archive.sha256, candidates.txt, library.txt and status.txt. Original archives are not included. Artifact ZIP digests are not original archive digests.

## Evidence status

Acquisition: reported successful. Provenance: recorded. Independent archive hash recomputation: not performed in this review. Scientific content verification: not established. Reproduction: not established. No conclusion about physical data correctness follows from job success or artifact size.

## Reporting and governance

Keep acquisition status, evidence availability, scientific review status and reproduction status separate. Record missing evidence explicitly; do not convert an unavailable check into PASS or FAIL. Do not redistribute third-party source archives without confirmed permissions. No protocol change, scientific calculation, or new acquisition run is authorized by this audit record.

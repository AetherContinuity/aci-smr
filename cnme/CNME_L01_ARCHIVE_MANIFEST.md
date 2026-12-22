# CNME-L01 archive manifest
2026-12-19. User supplied three provenance ZIPs from run 50525931110. Read archive.sha256, candidates.txt, library.txt and status.txt. These are runner-reported archive hashes, not independently recomputed on original archives.
| Library | SHA256 |
|---|---|
| ENDF/B-VIII.0 | 200cc6b97aa8cacc3f70ebc169bb91cf39381875fc80fb91ec5d84292da9b970 |
| JEFF-3.2 | 6da81971fedae90020f263af42e22eac5d62849beceb08ac01e0bb8c80055346 |
| TENDL-2017 | 7f305df2277f71a7d7d6d1e1ebfec8dea9415d813e283990c1fb65804b05bec8 |
Exact candidate paths:
- ENDF: endfb-viii.0-hdf5/neutron/{Ga69,Ga71,N14,N15}.h5
- JEFF: jeff32_hdf5/{Ga69,Ga71,N14,N15}.h5
- TENDL: TENDL2017data/tal2017-n/gxs-709/{Ga069g,Ga071g,N014g,N015g}.asc
- TENDL: TENDL2017data/tal2017-n/gxs-709-600/{Ga069g,Ga071g,N014g,N015g}.asc
All four target names present in each library. Temperature interpretation, file contents, reaction availability, group indexing and decay library still unverified. Next acquisition must check archive hashes before extracting exact paths; inspect format and metadata before parsing. No raw library files redistributed. No new simulation.

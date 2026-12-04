# E109 Baseline reproduction

Starting commit: `4ad5e3e345528bad1ebab924cedf3cd0a2655ce3`  
Dirty files at start: 3

| check | return code | tail |
|---|---:|---|
| e107_tests | 0 | `============================= test session starts ==============================; platform linux -- Python 3.14.4, pytest-9.0.2, pluggy-1.6.0; rootdir: /root/cain-e109; configfile: pytest.ini; plugins: anyio-4.15.1, hypo` |
| e107_verifier | 0 | `PASS practice grid_kd: used rows have exactly one candidate and a complete census; PASS practice grid_kd: rows whose cause lies outside its own support = 0, all disclosed; PASS practice grid_kd: oracle accuracy recount; ` |
| e108_evidence_hash | 0 | `426598877914e87981e362af79e5d680f4c14cd43782a5d9e1340847b8fa19a2` |
| e108_verifier | 0 | `PASS practice barrier_adj: counts; PASS practice barrier_adj: used rows exact + census complete; PASS practice barrier_adj: oracle accuracy recount (47/51); PASS practice barrier_adj: selection-aware gate re-derived (z 1` |

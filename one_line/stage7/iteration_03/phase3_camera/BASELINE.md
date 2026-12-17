# Phase 3: closed. Approved camera baseline

Phase 3 is **formally closed** after the final interpolation QC (`qc/INTERP_QC_REPORT.md`: PASS, no corrections). You approved it in principle; this closure records the QC result. Later phases start from this film.

| | File | Bytes | MD5 |
|---|---|---|---|
| **Approved camera baseline** | `renders/ONE_LINE_P3_CAMERA_BASELINE_APPROVED_1080x1920.mp4` | 79,318,800 | `06c4e8b48cb26097eccdf00c6c0f3d1f` |
| Same film, working name | `renders/ONE_LINE_P3_CAMERA_1080x1920.mp4` | 79,318,800 | `06c4e8b48cb26097eccdf00c6c0f3d1f` |
| P3 v1 (stepped hero), preserved | `renders/ONE_LINE_P3_CAMERA_v1_stepped_hero_1080x1920.mp4` | 79,673,089 | `3abdf5a92259d36e1931c0e2772c40dd` |
| Phase 2 film, preserved | `../phase2_footage/renders/ONE_LINE_P2_FOOTAGE_1080x1920.mp4` | 79,050,673 | `802fd7490a4e127a14139687e76ca45b` |
| Original final film, untouched | `final/one_line_superbike_final.mp4` | 47,052,349 | `8ccdd697145049f8d99342fd798afcab` |

- Git: baseline commit `d8c0390` on `main`. The tag `phase3-camera-baseline` exists only in the session's local checkout: this session's GitHub access refused tag pushes (HTTP 403). The file and MD5 above are the authoritative record.
- Code state: `v7` defaults `p3=1`, `sharp=6`, `smooth=1`
- Sound: the 2C mix, bit-identical

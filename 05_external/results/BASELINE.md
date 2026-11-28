# 결과 전문의 기준 — 어느 코드로 낸 값인가

`results_baseline.py` 가 git 에서 뽑는다. **수치를 견주기 전에**
두 전문이 같은 기준인지 본다 — 다르면 코드 변화와 분모 변화가
섞인다.

## 기준점

| 커밋 | 시각 | 무엇 |
|---|---|---|
| `0461685` | 11-28 10:42 | D-67 목차 구역 제목 해제 |
| `1c69b1d` | 11-28 14:24 | D-72 U-2 규칙 ① 표 안 추론 금지 |
| `fec9b7b` | 11-28 16:20 | D-73 U-2 규칙 ② 퇴화 표 ' | ' |
| `565a791` | 11-28 16:26 | D-74 F-30 꺼낸 행 선언 제목 |

## 분포

| 기준 | 전문 |
|---|---:|
| 지금 작업 | **20** |
| D-67 **전** | **66** |
| D-67 목차 구역 제목 해제 | **4** |
| D-74 F-30 꺼낸 행 선언 제목 | **7** |

## 전문별

| 전문 | 커밋 | 시각 | 반영된 마지막 기준 |
|---|---|---|---|
| `AB_invariants.jsonl` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `AB_lost_images.json` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `AB_order.jsonl` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `AB_tables.json` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `AB_toc.json` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `ALL_decide.json` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `ALL_footnote_shift.json` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `ALL_invariants_after.jsonl` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `ALL_lost_images_1129.json` | — | 미커밋 | 지금 작업 |
| `ALL_lost_images_1129.log` | — | 미커밋 | 지금 작업 |
| `ALL_probe_1129.jsonl` | — | 미커밋 | 지금 작업 |
| `ALL_probe_1129.log` | — | 미커밋 | 지금 작업 |
| `ALL_probe_after.jsonl` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `ALL_probe_after.log` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `ALL_tables_1129.json` | — | 미커밋 | 지금 작업 |
| `ALL_tables_1129.log` | — | 미커밋 | 지금 작업 |
| `ALL_tables_after.json` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `A_coarse.json` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `A_pandoc.json` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `A_pandoc.log` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `A_probe.jsonl` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `A_word2md.json` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `A_word2md.md` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `A_word2md_after.json` | `27f8bc1` | 11-23 16:00 | D-67 **전** |
| `BORDER_none.txt` | `c248ab1` | 11-26 17:06 | D-67 **전** |
| `B_probe.jsonl` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `B_scores.json` | `27f8bc1` | 11-23 16:00 | D-67 **전** |
| `CANON_cells.txt` | `54195d5` | 11-25 13:07 | D-67 **전** |
| `CANON_detail.txt` | `be9a0bd` | 11-25 13:13 | D-67 **전** |
| `CANON_final.txt` | `b2d3542` | 11-25 16:14 | D-67 **전** |
| `CANON_fix.txt` | `bc9c8d6` | 11-25 13:22 | D-67 **전** |
| `CANON_form.txt` | `b2d3542` | 11-25 16:14 | D-67 **전** |
| `CANON_grid.txt` | `54195d5` | 11-25 13:07 | D-67 **전** |
| `CLASH_weight.txt` | `2467506` | 11-27 00:42 | D-67 **전** |
| `C_all.log` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `C_fetch.log` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `C_invariants.jsonl` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `C_lost_images.json` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `C_order.jsonl` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `C_probe.jsonl` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `C_probe.log` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `C_tables.json` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `C_toc.json` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `D12_gates.json` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `DC1_tree.txt` | `96d66fe` | 11-26 21:57 | D-67 **전** |
| `DC2_fixed.txt` | `f9a29f4` | 11-27 00:26 | D-67 **전** |
| `DC3_mode.txt` | `2467506` | 11-27 00:42 | D-67 **전** |
| `DETERM_1129.txt` | — | 미커밋 | 지금 작업 |
| `F14_lost.txt` | `de686d3` | 11-27 09:46 | D-67 **전** |
| `F18_list.txt` | `d8a2551` | 11-27 21:07 | D-67 **전** |
| `F18_list_1129.txt` | — | 미커밋 | 지금 작업 |
| `F18_split.txt` | `7449d8d` | 11-27 18:16 | D-67 **전** |
| `F18_split_1129.txt` | — | 미커밋 | 지금 작업 |
| `F1_footnote.txt` | `7449d8d` | 11-27 18:16 | D-67 **전** |
| `F21_split.txt` | `6e37312` | 11-27 10:08 | D-67 **전** |
| `FLDSIMPLE_lost.txt` | `e9de6f6` | 11-27 21:43 | D-67 **전** |
| `HASH_1129.log` | — | 미커밋 | 지금 작업 |
| `HASH_1129.txt` | — | 미커밋 | 지금 작업 |
| `HEADER_declared.txt` | `704f534` | 11-25 12:41 | D-67 **전** |
| `HEADER_grades.txt` | `70389ae` | 11-25 11:38 | D-67 **전** |
| `HEADER_samples.txt` | `70389ae` | 11-25 11:38 | D-67 **전** |
| `HIDDEN_merge.txt` | `29bf44d` | 11-26 21:28 | D-67 **전** |
| `I6_source.txt` | `072daa9` | 11-29 01:04 | D-74 F-30 꺼낸 행 선언 제목 |
| `I8_1129.json` | — | 미커밋 | 지금 작업 |
| `I8_1129.txt` | — | 미커밋 | 지금 작업 |
| `LV0_levels.txt` | `888a728` | 11-28 11:03 | D-67 목차 구역 제목 해제 |
| `LV0_levels_1129.txt` | — | 미커밋 | 지금 작업 |
| `PG0_pages.txt` | `621e055` | 11-27 21:40 | D-67 **전** |
| `PG0_pages_1129.txt` | — | 미커밋 | 지금 작업 |
| `PG1_sources.txt` | `dfd8cbe` | 11-28 11:04 | D-67 목차 구역 제목 해제 |
| `PG1_sources_1129.txt` | — | 미커밋 | 지금 작업 |
| `SPEC_borders.txt` | `3340d06` | 11-27 09:45 | D-67 **전** |
| `T1B0_layer.txt` | `4ff9f66` | 11-26 21:46 | D-67 **전** |
| `T1B1_hidden.txt` | `848ebdb` | 11-26 21:49 | D-67 **전** |
| `TOC1_IR0.txt` | `e34837f` | 11-27 22:08 | D-67 **전** |
| `TOC1_evidence.txt` | `2837007` | 11-27 21:43 | D-67 **전** |
| `TOC1_evidence_1129.txt` | — | 미커밋 | 지금 작업 |
| `TOC_LABEL.txt` | `22eda8b` | 11-28 10:37 | D-67 **전** |
| `TOC_PLAN.txt` | `dac0c80` | 11-28 10:54 | D-67 목차 구역 제목 해제 |
| `TOC_RELEASE.txt` | `7ec2192` | 11-28 10:43 | D-67 목차 구역 제목 해제 |
| `TOC_RELEASE_1129.txt` | — | 미커밋 | 지금 작업 |
| `TREE_once.txt` | `0116e70` | 11-26 17:59 | D-67 **전** |
| `TXBX_census.txt` | `54195d5` | 11-25 13:07 | D-67 **전** |
| `U2_impact.txt` | `559480e` | 11-26 21:21 | D-67 **전** |
| `U2_impact_1129.json` | — | 미커밋 | 지금 작업 |
| `U2_impact_1129.log` | — | 미커밋 | 지금 작업 |
| `U2_inv_diff.txt` | `072daa9` | 11-29 01:04 | D-74 F-30 꺼낸 행 선언 제목 |
| `U2_invariants_after.jsonl` | `072daa9` | 11-29 01:04 | D-74 F-30 꺼낸 행 선언 제목 |
| `U2_invariants_before.jsonl` | `072daa9` | 11-29 01:04 | D-74 F-30 꺼낸 행 선언 제목 |
| `U2_order.jsonl` | `072daa9` | 11-29 01:04 | D-74 F-30 꺼낸 행 선언 제목 |
| `UNWRAP_paths.txt` | `696b0ce` | 11-26 17:35 | D-67 **전** |
| `VML_census.jsonl` | `072daa9` | 11-29 01:04 | D-74 F-30 꺼낸 행 선언 제목 |
| `VML_census.txt` | `072daa9` | 11-29 01:04 | D-74 F-30 꺼낸 행 선언 제목 |
| `WRAP_lost.txt` | `77b6dea` | 11-27 21:44 | D-67 **전** |
| `dc_title.json` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `first_signal.json` | `f1b50d7` | 11-19 01:31 | D-67 **전** |
| `i8.json` | `27f8bc1` | 11-23 16:00 | D-67 **전** |

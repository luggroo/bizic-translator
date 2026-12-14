---
name: tujia-synonym-lite
description: No-model, low-cost semantic-bridge retrieval for Tujia translation; expands difficult expressions from any model-supported language into meaning-aware Chinese/English exact queries against versioned Bizic dictionary shards and documents actual witnesses.
---

# Tujia synonym-lite / 土家语轻量级近义概念检索

Use **Skill-based concept expansion and actual dictionary exact lookup** as the default translation retrieval route. Both routes use [semantic decomposition](../translate-tujia/references/semantic-decomposition.md). Deliver the complete translation in the requested target language first; add a specific note only when it affects understanding, and report the actual retrieval mode at the end.

Use local static shards or published text evidence directly. Reuse one reader and the [translation query ledger](../translate-tujia/references/execution-state.md#query-ledger) for the whole task. Only an explicit embedding/BGE request enters the separate [embedding preflight](../translate-tujia/references/runtime-lifecycle.md).

## Failure → recovery (follow before expanding search)

Use [the translator's recovery router](../translate-tujia/references/recovery-playbook.md) to turn each missing resource or lookup failure into the next retrieval action.

| Trigger | Instead → |
| --- | --- |
| Default translation lookup | Use the [text dictionary route](../translate-tujia/references/web-evidence.md) when URL reading exists; otherwise use readable static/supplied evidence. Label actual lookup **Skill-based**, with no cosine score. |
| Original compound is absent | Query a plain paraphrase, predicate, participant/object head, and necessary relation using `--related` if not in `concepts.json`. |
| No static shard was readable | Recalculate the bucket from NFKC/casefold UTF-8 and inspect `manifest.json`; if the export is missing, use an authorized local dictionary/corpus checkout. Report **lookup unavailable**, rather than **zero matches**. |
| A hypernym or example loses meaning | Add the missing species/property/action as a modifier or a second clause, or reject the candidate and try another verified witness. |
| No matching source/locality | Apply the [four Longshan source tiers](../translate-tujia/references/evidence.md#source-selection), if no native exact expression fits, compose or use a minimal Chinese insertion. |
| `-ma/-xi/-ci`, particles or argument roles uncertain | Route once through `grammar-index.md` to the relevant nominalization/role or TAM section; select the matching source-backed construction. |
| Pronunciation, attestation or score is unsupported | Inspect the original record and `notation-audit.md`; use verified notation under [output policy](../translate-tujia/references/output.md); mark unsupported pronunciation locally and omit vector scores. |
| More than 8–12 repeated queries are still returning broad related words | Stop expanding; compare the best verified candidates and deliver a complete native paraphrase or transparent Chinese insertion. |

## How it works

With webpage access, query the [published text dictionary](../translate-tujia/references/web-evidence.md). With readable local shards, use the FNV procedure below. Record the returned witnesses and query status.

1. **Separate the sense from the characters.** Identify referent, predicate, roles, polarity, modality and context before querying. Expand *the intended sense* even if a compound has no literal entry.
2. **Generate a bounded candidate lattice, not an automatic synonym list** (see `concepts.json` for examples): (A) original phrase; (B) true paraphrase/near synonym; (C) hypernym or common specific examples, explicitly labeled; (D) components such as head noun, action, property, participant and result; (E) possible compositional Tujia construction. A specific example of a category is **not** a translation of the category.
3. **Look up each Chinese/English candidate in the actual Bizic static lexicon.** The authoritative export is at `../translate-tujia/lexicon/manifest.json` and its `XX-000.jsonl` shards. Read the manifest once; for each NFKC+casefold+trim query, compute FNV-1a over UTF-8 bytes (32-bit: start 2166136261; xor byte then multiply by 16777619 mod 2^32; take highest byte as two hex digits). Read only `buckets[hex]` named shard(s), compare each row's `k` exactly, and decode `r` using `manifest.record_fields`. **If the shard is unreadable, recheck the manifest/bucket and use a local authorized dictionary checkout; label the result ‘lookup unavailable’ until a verified query completes.** In a Python workspace with the files, use `python scripts/lightweight-synonym-search.py "query" --directory skills/translate-tujia/lexicon`; for an unfamiliar phrase, pass model-generated candidates through `--related "候选1,候选2"`.
4. **Select witnesses by meaning and source**, not just the match count. For Longshan, rank 《土家语汉语词典》 and Brassett 2006 and 2004 equally, followed by 《汉土家语词典》, other applicable evidence, and finally the Longshan survey (`yubao-60757`). Resolve the source alias using `manifest.sources[r[2]].canonical_id`. Keep each spelling with its own attestation and source; check an explicitly Longshan or Brassett witness and label any Northern/Southern borrowing as such.
5. **Compose with target-language grammar.** Read `../translate-tujia/references/semantic-decomposition.md` plus the relevant topic in `../translate-tujia/references/clause-patterns.md` or `aspect-modality.md`; determine the intended nominalized participant/object and confidently reuse productive syntax. Keep exact-attestation distinctions in the audit, not repeated beside the fluent translation.
6. **Deliver the translation first.** Follow the main skill's [output rules](../translate-tujia/references/output.md): source above target; gloss in Pinyin → IPA → gloss alignment; non-fixed-tone suffixes and case particles may be left unmarked. Use versioned `term` and its paired IPA; keep `source_term` for internal provenance. Show the retrieval mode and one overall quality note. Keep detailed query traces for explicit retrieval audits.
7. **Bound cost:** normally 8–12 distinct targeted queries per concept in total across scripts and tools, including literal lookup; reuse completed queries, deduplicated buckets and cached results. Stop when required semantic slots have supported witnesses and the construction is resolved; use the remaining budget only for a named gap. If no native equivalent emerges, paraphrase productively or use the smallest meaningful Chinese insertion. For each citation, copy the retrieved witness ID; for missing tones use the source-aligned notation audit and mark the local missing span; for scores report ‘Skill-based (no embedding score)’.

## Semantic decomposition → constructional recomposition

The shared algorithm is described once in [semantic-decomposition.md](../translate-tujia/references/semantic-decomposition.md); it applies to Embedding and Skill-based retrieval alike. Convert source-language lexical concepts into ordinary events, participants and grammatical constructions, then derive Chinese or English lookup keys **before** giving up on native vocabulary.

| Chinese expression | Semantic rewrite | Proposed composition | Transformation |
| --- | --- | --- | --- |
| 路人 | 走路的人 | `la hxi ma` | Event → participant nominalization |
| 香味 | 气味 | generic smell/odor | Controlled semantic generalization |
| 玩具 | 玩的东西 | `geci-xi` | Event → associated object |
| 饮料 | 喝的东西 | `hu-ci` | Event → object |
| 令人费解 | 不能懂得 | understand + inability | Predicate + negative ability |
| 经济损失 | 钱财的损失／损失的钱 | money + loss event | Abstract → concrete stake + event |
| 画地为牢 | 把自己关住 | self + shut + state | Idiom → ordinary event |

These are the user's **suggested productive patterns** and seed decompositions. Apply the appropriate target-dialect suffix and argument structure from grammar evidence, then write a complete proposed translation. Only a **single final quality notice** is shown to the user; record candidate source and sense distinctions in debug logs.

For a short input, query the original term, a plain paraphrase, the core predicate and a semantic head/participant. Use the same source tiers for short inputs. Label candidate relations as broad term / instance / synonym; keep the missing meaning with an attested modifier or another clause, or choose the closer witness.

### Audit format

```text
检索模式：Skill-based（概念扩展＋词典精确查询；无 embedding/cosine）
原句／原词：...
扩展：q1 [exact]; q2 [paraphrase]; q3 [component_action]; q4 [component_head]
实测：q1 0条；q2 2条（entry/attestation/source/form）；... 
构式：...（已见证／可推拟／需核）
译文：...（完整自然的拟译；最后统一一条质量说明）
```

This is the default retrieval workflow. BGE remains available through an explicit embedding request; a static miss alone does not switch engines.

## Shared executable planner

The lightweight script now calls `src/tujia_lex/query_plan.py`, the same planner as
`tujia-lex plan --route C`. `tujia-lex plan --route D` provides the complete static
route, including candidate selection and construction audit. `concepts.json`
remains a source of examples; the executable route uses productive frames and an
explicit `Interpretation` for new contextual meanings. Optional `--related`
queries add lookup candidates without changing semantic roles or polarity.

For a missing compound, query its predicate, head, role and ordinary paraphrase. Compose with a supported structure, e.g. **路人→走路的人** or **令人费解→不能懂得**; retain the trace internally.
and arguments, source gloss variations and dictionary/survey coverage separately.
Keep the source-linked query trace internal during ordinary translation and give
the complete proposed translation first.

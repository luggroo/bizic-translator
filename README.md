# Bizic Translator · 土家语翻译

[实验记录](docs/translation-runs/) · [翻译样例](docs/translation-examples/) · [技能评测](docs/translate-tujia-skill-evaluation.md) · [展示文件](showcase/)

借词及文白读音的研究主本由 bizic-dictionary 维护。语法正文由 bizic-apps 维护。运行 **python scripts/pinned.py** 从 inputs.lock.json 的固定提交取得编译及研究测试输入，校验 SHA-256，按旧行号还原语法。无需取数即可用已打包的查询表。rules.json 与 characters.json.gz 是已安装包所需的兼容副本，取数时只校验，不覆盖。不要直接修改受管路径。编译后用 **python scripts/pinned.py --check** 对照上游。完整离线研究包请先取数再打包。

查汉字文白读音，可以按字看吉首原音、用例和出处。对照表收有 101 个检索字，取自李启群《吉首方言研究》第 37–40 页和《汉字音典》。重庆字表补充异读。工作簿附《广韵》二等牙、喉音的逐条核查结果。[下载文白对照工作簿](https://github.com/luggroo/bizic-dictionary/blob/3935ca86331f083950658cac263d25f88c3f8286/research/loan-phonology/data/han-registers.xlsx) · [查询用法](docs/loan-pronunciation-lookup.md)

[汉借词离线补音查询](docs/loan-pronunciation-lookup.md)：北部永顺→吉首，南部解放岩→吉首，保留多音分义；一字缺失，整词不标发音。


## Reading Tujia with spelling differences

For Tujia-to-other-language translation, [the reverse-translation guide](skills/translate-tujia/references/reverse-translation.md) checks word boundaries before treating an unfamiliar joined spelling as a missing word. The local reader tolerates the documented hx/zero-onset, velar i/ei, high/falling tone and two-syllable tone-pattern differences; affix-tone relaxation is explicit and limited to dictionary-marked affixes. Original forms, source witnesses and every accepted difference stay visible.

```sh
python scripts/reverse-lookup.py --query soxtir --notation ye
python scripts/reverse-lookup.py --query heircef --notation ye --affix-tone
```

The reader uses the bundled static dictionary and Python's standard library. It returns candidates for interpretation, including both whole-word and multi-entry analyses; its edit cost is not a translation confidence score. It does not run embedding inference or change dictionary spellings.

**土家语可以翻译。汉语、英语及其他模型能力支持的语言可以与土家语双向翻译。北部土家语、南部土家语都可以翻译。**

**Tujia can be translated. Translate in either direction between Tujia and languages the model understands, including Chinese and English. Both Northern and Southern Tujia can be translated.**

本项目提供[双向土家语翻译 Skill](skills/translate-tujia/SKILL.md)，结合[土家语词典、语法和语料](https://tujia.biz/)组织译文、核对来源。The skill translates in both directions using source-linked dictionaries, grammar and texts.

`tujia-lex` retrieves Tujia lexical senses and attested constructions using Chinese and English gloss queries. For input in another language, derive matching lookup queries from its intended meaning; the lookup language does not determine the translation language. By default it uses static exact lookup with semantic decomposition; an explicit embedding request can use a real BGE model. Both routes keep each result's source, dialect, locality, spelling and citation available for inspection.

Lexical similarity supplies candidates. Translation still requires checking meaning, predicate class, argument structure, modality, negation and source compatibility. The reusable [translate-tujia Skill](skills/translate-tujia/SKILL.md) describes that workflow.

## Translation grammar cache (TAM and constructions)

The [translate-tujia Skill](skills/translate-tujia/SKILL.md) is the short entry point: task defaults, a six-step translation workflow, reference navigation and bounded recovery. Read the relevant reference when needed; setup details and grammatical evidence stay outside the entry point. The [recovery playbook](skills/translate-tujia/references/recovery-playbook.md) gives a concrete next action for failed lookups or checks. For grammar, use [grammar-index.md](skills/translate-tujia/references/grammar-index.md), search by semantic trigger (快要、还在、不能、做完、用……切、定语), and read **only the relevant topic**:

- [aspect-modality.md](skills/translate-tujia/references/aspect-modality.md): aspect, prospective, still/not-yet, ability, permission, obligation, negation of modals; includes Northern source contrasts and Southern-specific examples.
- [event-linking.md](skills/translate-tujia/references/event-linking.md): `liex` vs `mor` vs `bor`, events and sequences, manner, states, instruments, background and condition clauses.
- [clause-patterns.md](skills/translate-tujia/references/clause-patterns.md): predicate forms, negation/prohibition, nominalization, property words, classifiers and noun phrase order.
- [notation-audit.md](skills/translate-tujia/references/notation-audit.md): how to check **tone-marked Pinyin against IPA**, keep source IPA unchanged when inconsistent, and register missing tones or source conflicts.

For example, Chinese "还" in "还在吃", "还没吃", "还没吃完" and "还不必睡" need **different whole-predicate constructions**, not a universal adverb. The reference distinguishes direct published examples, other Northern localities, supplemental unpublished speech data and teaching combinations. It is a translation aid, not a license to combine all suffixes freely.

Other references cover [retrieval](skills/translate-tujia/references/retrieval.md), [source evidence](skills/translate-tujia/references/evidence.md), [complex clause analysis](skills/translate-tujia/references/translation-workflow.md), [paraphrase and borrowing](skills/translate-tujia/references/paraphrase-and-borrowing.md), and [output/audits](skills/translate-tujia/references/output.md). The companion [synonym-lite skill](skills/tujia-synonym-lite/SKILL.md) remains independently callable for static retrieval. Runtime Python code stays in `src/`, maintenance tools in `scripts/`, and experiments in `docs/evaluation/`.

Packaging includes **all skill references and QA scripts by default**, without forcing the additional dictionary shards into every install:

```bash
python scripts/package-translator.py --output dist/bizic-translator-package
# For offline exact dictionary lookup in the packaged output:
python scripts/package-translator.py --output dist/bizic-translator-with-static --include-static-lexicon
```

Run `python scripts/check-grammar-skill.py` from the repository or full offline package. In an intentionally slim package, use `python scripts/check-grammar-skill.py --without-static-lexicon`; that mode explicitly excludes unavailable shard checks. QA validates reference links/anchors, source labels, paired spelling/IPA examples, both packaging modes and the checksums of included dictionary shards. The structural tests also verify that missing references and damaged shards fail validation. GitHub Actions runs these checks on changes to either skill, their validation tools or relevant retrieval dependencies.

## Shared semantic decomposition for both retrieval modes

**Both BGE and the static skill route use [the same semantic decomposition and constructional recomposition rules](skills/translate-tujia/references/semantic-decomposition.md).** The only difference is whether planned queries are sent to real BGE cosine retrieval or to the versioned exact-match shards. In normal translation, give a fluent complete draft, with a brief note only when a specific issue affects interpretation. The dedicated [Codex evaluation plan](docs/embedding-route-evaluation-plan.md) specifies reproducible baselines, withheld challenges and failure analysis.

## Two retrieval modes (always disclose which ran)

`translate-tujia` defaults to static dictionary lookup and bounded semantic expansion, including when BGE is already installed. Ordinary translation skips model, resource and storage preflight. `tujia-lex plan EXPRESSION` defaults to route D; `search` defaults to exact mode over the optional persisted index and requires the index dependencies from `.[embedding]`. Static `plan` and synonym-lite use only Python’s standard library.

Embedding is a separate opt-in route: explicitly select `plan --route B/C/E` or `search --mode semantic`. Only then follow the [embedding lifecycle](skills/translate-tujia/references/runtime-lifecycle.md), reusing compatible assets before provisioning missing ones. Install ML dependencies with `pip install '.[embedding]'`; the default package has no ML dependencies. A static miss does not automatically enable inference.

Both routes keep actual witnesses and source metadata. Use the [execution state](skills/translate-tujia/references/execution-state.md) to pin evidence, share a per-concept query budget across tools, and retain structured translations for gloss, webpage and PDF follow-ups. Report the engine actually used after successful retrieval.

See [local latency measurements and validation limits](docs/static-route-latency.md).

Run the lightweight mode locally, without ML dependencies:

```bash
# Batch concepts in one process to reuse verified shards:
python scripts/lightweight-synonym-search.py '经济损失' '路人' '香味' --dialect north
python scripts/lightweight-synonym-search.py '经济损失' --dialect north
python scripts/lightweight-synonym-search.py '路人' --dialect north
python scripts/lightweight-synonym-search.py '香味' --dialect north
python scripts/lightweight-synonym-search.py '玩具' --dialect north
python scripts/lightweight-synonym-search.py '饮料' --dialect north
python scripts/lightweight-synonym-search.py '令人费解' --dialect north
# Non-curated phrase: add contextual candidate meanings, not just string segmentation
python scripts/lightweight-synonym-search.py '困难的想法' --related '难懂,理解,想,难'
```

The static shard files must be present (they are tracked in this repo; the default small package excludes them unless `--include-static-lexicon` is passed). A text-only GitHub agent can run the same skill by reading the manifest and only the FNV-1a-selected JSONL shards. Each result includes actual witness IDs, source aliases, original forms and senses; no fake cosine similarities. In particular, `经济损失` should expand to `钱`, `赔偿`, `经济` and other related candidates before deciding whether a Chinese lexical insertion is necessary.



## Optional embedding installation

Only for an explicit embedding request. Before running these commands, inspect existing application/model/index paths and their manifests. A complete compatible installation needs a query, not another install. For missing assets, confirm Python/CPU/RAM/free disk and required download access, then select provider-documented persistent storage. Record asset paths, versions and retention evidence in the Git-ignored `.local/tujia-runtime.json`; future agents read it first. See the [runtime lifecycle](skills/translate-tujia/references/runtime-lifecycle.md) for the reuse-ready / provisionable / static-only decision.

The relative `.venv` and `.cache` paths below are appropriate only inside a retained checkout or with an established durable backup/restore route. Directory names do not prove persistence. If a cloud workspace's lifetime is unclear, seek a persistent volume, reusable environment snapshot or authorized artifact destination before a new large setup. Use `/tmp` only for scratch/probes/tests, not as the sole home of reusable models, data, indexes or the application. An offline environment with all assets present can still run; an unsupported environment should use static retrieval without attempting this pipeline.

Tested with Python 3.12.14, CPU PyTorch and four inference threads. Node.js 18+ supports the original site's spelling converters and their tests.

```bash
python -m venv .venv
.venv/bin/python -m pip install 'torch==2.7.1+cpu' --index-url https://download.pytorch.org/whl/cpu
.venv/bin/python -m pip install -r requirements-evaluation.txt
.venv/bin/python -m pip install 'setuptools>=68'
.venv/bin/python -m pip install --no-build-isolation --no-deps -e .

# Public source material remains external and ignored.
# Resolve reviewed grammar from Apps and its cited evidence from Dictionary.
.venv/bin/python scripts/pinned.py
# For a reproducible run, pin a single source commit when cloning and use its
# site/dictionary.json.gz and other files together; do not mix snapshots.
git clone https://github.com/luggroo/bizic-dictionary.git .cache/bizic-data
git -C .cache/bizic-data checkout --detach 1ace561ee01f164c1847a12ce568cb65cd71c6e3
.venv/bin/python scripts/download-embedding-model.py
```

The model downloader pins `BAAI/bge-base-zh-v1.5` revision `f03589ceff5aac7111bd60cfc7d497ca17ecac65`, detects the published weight format and records its checksum. Weights, source downloads, environments and generated indexes stay outside Git.

## Index and query

```bash
.venv/bin/tujia-lex build --repo .cache/bizic-data --grammar-repo .cache/apps \
  --model-path .cache/models/bge-base-zh-v1.5 --output .cache/bge-index --batch-size 32 --threads 4

# Literal lookup; --substring provides a separate literal substring baseline.
.venv/bin/tujia-lex search 守候 --index .cache/bge-index --mode exact

# Real semantic candidates within a preferred source collection.
.venv/bin/tujia-lex search 守候 --mode semantic --index .cache/bge-index \
  --model-path .cache/models/bge-base-zh-v1.5 --source brassett-2004 --dialect north

# Construction retrieval is a distinct result type.
.venv/bin/tujia-lex search '用刀切肉，工具在动作前面' --mode semantic --index .cache/bge-index \
  --model-path .cache/models/bge-base-zh-v1.5 --kind construction --dialect north

# A specific survey point.
.venv/bin/tujia-lex search '用刀切肉' --mode semantic --index .cache/bge-index \
  --model-path .cache/models/bge-base-zh-v1.5 --kind construction --point 60757

.venv/bin/tujia-lex inspect --index .cache/bge-index
.venv/bin/tujia-lex inspect --index .cache/bge-index 'sentence:60757:0079'
```

`--source` accepts a source ID or a documented canonical alias such as `brassett-2004` or `brassett-2006`. `--point` selects a survey point, `--location` matches explicitly recorded locality metadata, and `--pos` matches the original source POS label. A Northern record with no locality is not automatically assigned to Longshan.

`--record-type` separates lexical senses, survey lexemes, survey sentences, text blocks, extracted bilingual passages and secondary grammar sections. Original transcriptions are retained. Cultural notes remain context rather than aligned translations; extracted paragraphs require alignment checks.

## Whole-dictionary coverage (checked at build time)

The selected `site/dictionary.json.gz` is fully enumerated: **every dictionary entry ID and every attestation ID must appear in the lexical records**, or `tujia-lex build` raises an error before model inference. Survey lexemes, survey sentences, Longshan text blocks, extracted corpus passages, and grammar sections are added through `collect`, with original source metadata preserved. Counts are in `manifest.json` (`lexical_entry_count`, `lexical_attestation_count`, `metadata.source_dictionary_entries` and `metadata.source_dictionary_attestations`). The manifest also records the exact source commit and file digests. A successful build is complete **for its selected source revision**, not a promise that upstream never changes.

Each dictionary sense now embeds *both* its Chinese and English gloss as separate vectors; retrieval takes the best score per sense and keeps its evidence. Original Tujia spellings, IPA, source IDs, locality, tone and notation are **retained and exact-searchable**, not embedded as though phonetic strings were semantic definitions. Records sharing a gloss may reuse a vector without losing attestation links. **Index schema v2 requires a rebuild from schema v1**.

## Website / translation Skill compatibility contract

The public website is the canonical data source, while the translation Skill stores a
**versioned, read-only** export. The website build publishes
[`/text/contract.json`](https://tujia.biz/text/contract.json) with SHA-256 hashes of
`dictionary.json.gz`, `data.json.gz`, every required notation converter, and sorted
entry/attestation/source identity fingerprints. Existing
[`/text/catalog.json`](https://tujia.biz/text/catalog.json) lookup and entry routes remain
unchanged. The contract is a build artifact, not an additional query-time dependency.

[The source verifier](scripts/verify-site-contract.py) checks the canonical gzip inputs
and the complete text lexicon on a **single pinned upstream commit**: every source
attestation must occur in the shards, with identical entry/source IDs, original
forms, meanings, POS, dialect, source locators and source-linked display fields.
It also verifies file sizes, shard hashes, normalized lookup buckets and required
exact-query keys. The optional `--contract-file` compares against a published
website contract from the **same source snapshot**.

The [static lexicon updater](.github/workflows/update-static-lexicon.yml) checks
the public source daily. It skips regeneration when the source data, converters,
adapter and shards have not changed. Before automatic regeneration it
**blocks deleted or reassigned existing entry/attestation/source identities**;
intentional breaking migrations require separately reviewed changes. A changed
meaning or tone conversion can be regenerated but cannot quietly retain the
old source hash. The normal translation Skill continues using cached/static
data or its separately validated BGE index; no browser, web modernization
runtime, public compute API or per-query model server is introduced.

For a manual verification with a matching checked-out upstream site:

```sh
python scripts/verify-site-contract.py \
  --source PATH/site/dictionary.json.gz \
  --metadata-source PATH/site/data.json.gz \
  --site-root PATH/site \
  --directory skills/translate-tujia/lexicon
```

## Text-only GitHub fallback (no dynamic search server)

The original dictionary gzip is small on disk but unreadable through GitHub's UTF-8-only text connector. A scheduled GitHub Action exports a bounded, read-only index from a versioned public source commit:

- `skills/translate-tujia/lexicon/manifest.json`: source revision, source checksum, entries, attestation count, field order and shard checksums
- `skills/translate-tujia/lexicon/XX-000.jsonl`: directly readable text shards selected by FNV-1a UTF-8 query bucket, each under 110 KB
- `scripts/export-readable-lexicon.py`: exporter and lookup; building requires Node and the matching site converters, querying uses Python stdlib only

```bash
python scripts/export-readable-lexicon.py lookup \
  --directory skills/translate-tujia/lexicon --query '守候' --limit 20

# Rebuild without hosting a public API (from the matching source checkout):
python scripts/export-readable-lexicon.py build \
  --source .cache/bizic-data/site/dictionary.json.gz \
  --metadata-source .cache/bizic-data/site/data.json.gz \
  --site-root .cache/bizic-data/site \
  --output skills/translate-tujia/lexicon \
  --revision "$(git -C .cache/bizic-data checkout --detach 1ace561ee01f164c1847a12ce568cb65cd71c6e3)"
```

For an agent with GitHub text reads but no mounted Python data, read only the manifest and matching shard (not all shards); match normalized `k`. Row `r` is a compact array ordered by the manifest's `record_fields`.

In **format 2**, `term` is the site's tone-marked spelling, generated at export time with the same revision's source-specific converters; unavailable spellings fall back to `/IPA/`, or a pronunciation gap when neither is available. `term_notation` identifies `accent`, `ipa` or `missing`. `notations` contains only same-attestation `accent` and `ipa`; `accent_provenance` records conversion profiles/methods, and `source_term` preserves the original witness for audit. Old source spellings remain exact-search keys alongside the generated spellings. The manifest records converter hashes and display counts. Rebuild format-1 shards to adopt this display contract.

The full original witness is still in the canonical gzip and local semantic index. This text fallback is an **exact-lookup** resource and cannot be mislabeled as an embedding run.

**DDoS protection:** there is deliberately no public per-query compute, gzip decompression, database scan, or embedding-inference endpoint. GitHub serves immutable/cacheable static files; translation routines cap the number of shard reads and reuse results. Generating/updating the assets is a scheduled offline job, with maximum input and decompressed sizes, maximum output file size and integrity hashes. This reduces origin work and abusive query amplification, though CDN services still need their provider's network-level anti-DDoS protection.

## Persistence and provenance

The persistent index consists of checksummed JSONL records, normalized float32 NumPy vectors and a model/input manifest. Search computes cosine nearest neighbors after scope filters. Identical Chinese texts share a vector row while sense and witness records remain distinct.

Merged entries are split using each attestation's own Chinese/English sense, POS and scope. Spellings are returned only where their attestation links intersect that sense. Unknown scope, original source qualifications and editorial translations remain visible.

BGE uses CLS vectors and its model-card Chinese query instruction. Long records use overlapping windows instead of silent prefix truncation. There is no synonym-list or keyword fallback for semantic search. A model/index mismatch or missing checkpoint raises an error. Builds do not overwrite existing directories; `--reuse-index` reuses checked, identical-text vectors from the same model.

## Evaluation and tests

```bash
.venv/bin/python scripts/evaluate-semantic-retrieval.py \
  --index .cache/bge-index --model-path .cache/models/bge-base-zh-v1.5
.venv/bin/python -m pytest tests --data-root .cache/bizic-data \
  --model-path .cache/models/bge-base-zh-v1.5 -q
.venv/bin/python scripts/render-semantic-evaluation.py
```

The tests exercise real-data schema handling, attestation links, source/locality/POS filters, persistent indexing, actual model inference, CLI behavior, long-text coverage and source-specific spelling. Model tests are explicitly skipped when `--model-path` is absent.

See [the retrieval evaluation](docs/semantic-retrieval-evaluation.md) and [execution records](docs/evaluation/). These are qualitative retrieval checks; they do not establish a translation accuracy score.

## Romanization

The original site's source-specific conversion rules are reused from the external data checkout:

```bash
printf '%s' '[{"mode":"ye","text":"ngaf"}]' | node scripts/tujia-lex-spelling.cjs .cache/bizic-data
```

The result is `ngá`. For an original witness, provide `mode: "source"`, its profile ID as `source`, and its unchanged spelling as `text`. Ambiguous and incomplete mappings remain explicit. Missing tones are not filled by guessing.

## Executable shared planner and compositional evaluation

`plan` is the translation-facing command. `search` remains the raw-query baseline
and a precise lookup tool for already identified basic words. Both BGE (`C`) and
static exact retrieval (`D`) execute the same `QueryPlan`; `E` combines them with
component and source checks. Each response retains the original neighbors,
query-local cosine scores, witness metadata, role graph and a construction draft.

```bash
.venv/bin/tujia-lex plan '经济损失' --dry-run
.venv/bin/tujia-lex plan '路人' --route C --index .cache/bge-index \
  --model-path .cache/models/bge-base-zh-v1.5
.venv/bin/tujia-lex plan '饮料' --route D
.venv/bin/tujia-lex plan '被别人审判的人' --route E --index .cache/bge-index \
  --model-path .cache/models/bge-base-zh-v1.5 --context '指审判的受事'
```

The deterministic planner handles productive Chinese event/participant, purpose,
relative-clause, spatial, negation and TAM frames. A small set of conventional
lexical and idiom meanings supplies examples. It does not understand every opaque
compound or arbitrary context sentence. For those, a translating agent supplies
an `Interpretation` through the Python API or `--interpretation FILE.json`:

```json
{
  "meaning": "把困难推给别人",
  "family": "idiom_event",
  "components": [
    {"key": "predicate", "query": "推", "role": "predicate"},
    {"key": "patient", "query": "困难", "role": "patient"},
    {"key": "recipient", "query": "别人", "role": "recipient"}
  ],
  "roles": {"agent": "topic", "recipient": "别人"},
  "features": {},
  "paraphrases": ["把困难推给别人"]
}
```

This interpretation is engine-independent. It can express direct synonyms,
paraphrases, required components, optional heads, argument gaps, negation, modality
and aspect. Explicit embedding sessions reuse loaded models/indexes and encoded queries; default static sessions reuse
verified static buckets. The default cap is ten distinct planned queries; hybrid
retrieval uses at most twenty engine searches. Missing or incompatible BGE assets
raise an error rather than producing substitute similarity scores.

Reproduce the 60-expression experiment, including inventory verification:

```bash
.venv/bin/python scripts/verify-challenge-gold.py --repo .cache/bizic-data
.venv/bin/python scripts/evaluate-compositional-retrieval.py \
  --index .cache/bge-index --model-path .cache/models/bge-base-zh-v1.5
.venv/bin/python scripts/render-compositional-evaluation.py
.venv/bin/python -m pytest tests --data-root .cache/bizic-data \
  --model-path .cache/models/bge-base-zh-v1.5 -q
.venv/bin/python scripts/check-grammar-skill.py
```

The [fresh compositional report](docs/evaluation/compositional/README.md) separates
retrieval misses for existing words from unverified inventory targets, and checks
natural, candidate-matched and single-query budgets. Its full-record catalog
preserves dictionary witnesses and separately identified survey records. Static
shards cover the dictionary; they do not include the additional survey vocabulary
available to BGE. Per-case construction drafts are research traces in original
source notation. Ordinary translations alternate one Tujia sentence with its
source-language sentence. The skill asks whether word-by-word glosses are wanted
and offers an aligned PDF when they are. See the [output policy](skills/translate-tujia/references/output.md)
for notation and optional quality notes.

[逐例审阅 60 个最终候选译式（调号拼音与 IPA）](docs/evaluation/compositional/challenge-translations.md)。

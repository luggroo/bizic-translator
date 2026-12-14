"""Lightweight Tujia synonym lookup QA (no model, no network)."""
from __future__ import annotations

import importlib.util
import json
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/lightweight-synonym-search.py"
CONCEPTS = ROOT / "skills/tujia-synonym-lite/concepts.json"


def load_module():
    spec = importlib.util.spec_from_file_location("test_tujia_synonym_lite_impl", SCRIPT)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


def test_five_targets_expand_without_embedding():
    mod = load_module()
    concepts = json.loads(CONCEPTS.read_text(encoding="utf-8"))
    expected = {
        "路人": ("路", "人"),
        "香味": ("气味",),
        "玩具": ("玩", "东西"),
        "饮料": ("喝的东西", "喝"),
        "令人费解": ("懂", "理解"),
        "经济损失": ("钱", "丢失"),
    }
    for original, must_include in expected.items():
        _, choices = mod.candidate_queries(original, concepts, max_queries=12)
        queries = [x["query"] for x in choices]
        assert queries[0] == original
        for candidate in must_include:
            assert candidate in queries, (original, candidate, queries)


def test_five_user_constructions_are_explicitly_provisional():
    concepts = json.loads(CONCEPTS.read_text(encoding="utf-8"))
    expected = {
        "路人": ("la hxi ma", "event_to_agent_nominalization"),
        "香味": ("气味", "semantic_generalization"),
        "玩具": ("geci-xi", "event_to_object_nominalization"),
        "饮料": ("hu-ci", "event_to_object_nominalization"),
        "令人费解": ("懂得 + 不能", "negative_ability_predicate"),
    }
    for original, (form, strategy) in expected.items():
        row = concepts["concepts"][original]["proposed_composition"]
        assert row["construction"].startswith(form), original
        assert row["strategy"] == strategy
        assert "evidence_level" in row and row["evidence_level"]


def test_source_priority_and_dialect():
    m = load_module()
    from tujia_lex.static import TUJIA_CHINESE, CHINESE_TUJIA, source_priority
    first = m.source_priority(TUJIA_CHINESE)
    assert first == m.source_priority("brassett-2006") == m.source_priority("brassett-2004")
    assert first < m.source_priority(CHINESE_TUJIA) < m.source_priority("other") < m.source_priority("yubao-60757")
    assert source_priority({"sources": [{"id": "yubao-60757"}, {"canonical_id": TUJIA_CHINESE}]}) == first
    assert m.is_in_dialect("北部", "north")
    assert not m.is_in_dialect("南部", "north")
    assert m.is_in_dialect("南部", "south")
    assert not m.is_in_dialect("未标明", "north")


def test_longshan_tiers_before_truncation():
    mod = load_module()
    from tujia_lex.static import TUJIA_CHINESE, CHINESE_TUJIA, source_priority
    from tujia_lex.constructions import lexical_form
    from tujia_lex.pronunciation import source_priority as pronunciation_priority
    order = [TUJIA_CHINESE, CHINESE_TUJIA, "other", "yubao-60757"]
    query = "路"
    class Lexicon:
        manifest = {"record_fields": ["source", "dialect", "entry_id", "attestation_id"]}
        def _bucket(self, bucket):
            return {query: [[source, "北部", source, source]
                            for source in ["yubao-60757"] * 105 + order[-2::-1]]}
    result = mod.run(query, None, CONCEPTS, lexicon=Lexicon(), max_queries=1)
    assert [w["source"] for w in result["candidate_results"][0]["witnesses"]] == order
    assert [pronunciation_priority({"canonical_source": key}) for key in order] == list(range(4))
    assert source_priority({"source": "yubao-60757"}) == 3
    record = {"id": "merged", "sources": [{"canonical_id": key, "attestation_id": key} for key in reversed(order)],
              "attestations": [{"id": key, "term": key} for key in order]}
    assert lexical_form(record)["term"] == TUJIA_CHINESE


def test_exact_lookup_and_provenance(tmp_path):
    mod = load_module()
    # A minimal manifest/shard fixture exercises actual FNV, shard integrity,
    # source alias sorting and structured outputs, without a BGE model.
    from importlib.util import spec_from_file_location, module_from_spec
    spec = spec_from_file_location("bizic_static_shards", ROOT / "scripts/export-readable-lexicon.py")
    exp = module_from_spec(spec)
    spec.loader.exec_module(exp)
    key = "钱"
    bucket = exp.bucket_of(key)
    rows = [
        {"k": key, "r": ["w1", "a1", "s04", "tong", "钱", "money", "n", "北部", "", "", {}]},
        {"k": key, "r": ["w2", "a2", "s06", "tuan", "钱", "money", "n", "北部", "", "", {}]},
    ]
    content = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode()
    shard = f"{bucket}-000.jsonl"
    (tmp_path / shard).write_bytes(content)
    manifest = {
        "format": 2,
        "revision": "test",
        "record_fields": ["entry_id", "attestation_id", "source", "term", "zh", "en",
                          "pos", "dialect", "locator", "source_ref", "notations"],
        "sources": {
            "s04": {"canonical_id": "brassett-2004", "title": "Brassett 2004"},
            "s06": {"canonical_id": "brassett-2006", "title": "Brassett 2006"},
        },
        "buckets": {bucket: [{"path": shard, "bytes": len(content),
                              "sha256": hashlib.sha256(content).hexdigest()}]},
    }
    (tmp_path / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    result = mod.run("钱", tmp_path, CONCEPTS)
    assert result["mode"] == "skill_based" and not result["embedding_run"]
    assert result["candidate_results"][0]["dialect_filtered_hits"] == 2
    got = result["candidate_results"][0]["witnesses"]
    assert {(w["canonical_source"], w["attestation_id"]) for w in got} == {
        ("brassett-2006", "a2"), ("brassett-2004", "a1")}


def test_cli_five_examples_on_real_shards_if_present():
    manifest = ROOT / "skills/translate-tujia/lexicon/manifest.json"
    if not manifest.exists():
        return  # Bundle deliberately excludes optional 16 MB lexicon.
    for q in ("路人", "香味", "玩具", "饮料", "令人费解"):
        run = subprocess.run(
            [sys.executable, str(SCRIPT), q, "--max-queries", "10",
             "--limit-per-query", "2"], capture_output=True, text=True, check=True
        )
        report = json.loads(run.stdout)
        assert report["mode"] == "skill_based"
        assert report["candidate_results"][0]["query"] == q
        assert report["embedding_run"] is False

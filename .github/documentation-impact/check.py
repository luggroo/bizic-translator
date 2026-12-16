"""Check which maintenance guides a pull request needs to address."""
import argparse
import html
import json
import os
import re
import subprocess
import sys
from fnmatch import fnmatchcase
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DOC_SUFFIXES = (".md", ".markdown", ".mdx", ".rst", ".adoc")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def paths(raw):
    return {os.fsdecode(p) for p in raw.split(b"\0") if p}


def changes(base, head=None):
    # Read names only. A rename must be reviewed for both the old and new module.
    start = git("merge-base", base, head or "HEAD").decode().strip()
    args = ["diff", "--no-renames", "--name-only", "-z", start]
    if head:
        args.append(head)
    changed = paths(git(*args, "--"))
    if not head:
        changed.update(paths(git("ls-files", "--others", "--exclude-standard", "-z")))
    return changed


def validate(config, root=ROOT):
    groups = config["groups"]
    if not groups:
        raise ValueError("Missing documentation groups")
    seen = set()
    for item in groups:
        key = item["id"]
        if key in seen or key == "unmapped" or not re.fullmatch("[a-z][a-z0-9-]*", key):
            raise ValueError(f"Invalid or duplicate group {key!r}")
        seen.add(key)
        for kind in ("paths", "docs"):
            values = item[kind]
            if not isinstance(values, list) or not values:
                raise ValueError(f"{key}: expected a non-empty {kind} list")
            for value in values:
                if not value or value.startswith("/") or ".." in Path(value).parts:
                    raise ValueError(f"{key}: invalid path {value!r}")
        for doc in item["docs"]:
            if not doc.endswith(DOC_SUFFIXES) or not (root / doc).is_file():
                raise ValueError(f"{key}: missing guide {doc!r}. Update rules.json.")


def explanations(body):
    """Read an explicit decision per group, outside examples and template comments."""
    body = re.sub(r"<!--.*?(?:-->|\Z)", "", body, flags=re.S)
    keys = set()
    fence = None
    for line in body.splitlines():
        code = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if code:
            marker = code[1]
            if fence is None:
                fence = marker
            elif marker.startswith(fence) and not line[code.end():].strip():
                fence = None
        if fence:
            continue
        found = re.fullmatch(r"Docs-unchanged:\s+([a-z][a-z0-9-]*)\s+(.+)", line)
        if not found:
            continue
        reason = found[2].strip()
        if (reason.lower() not in {"n/a", "none", "todo", "tbd", "无", "无需修改", "原因"}
                and not reason.startswith(("<", "[", "{{"))
                and any(ch.isalnum() for ch in reason)):
            keys.add(found[1])
    return keys


def matches(path, patterns):
    return any(fnmatchcase(path, pattern) for pattern in patterns)


def assess(changed, config, body):
    # More than one rule can own a file, e.g. the APK reader and the v1 client.
    decisions = explanations(body)
    files = {p for p in changed if not p.lower().endswith(DOC_SUFFIXES)}
    unmatched = files.copy()
    results = []
    for rule in sorted(config["groups"], key=lambda item: item.get("fallback", False)):
        candidates = unmatched if rule.get("fallback") else files
        hits = {p for p in candidates if matches(p, rule["paths"])}
        unmatched -= hits
        if not hits:
            continue
        edited = sorted(set(rule["docs"]) & changed)
        status = "updated" if edited else "explained" if rule["id"] in decisions else "pending"
        results.append((rule, sorted(hits), edited, status))
    if unmatched:
        rule = {"id": "unmapped", "docs": []}
        status = "explained" if "unmapped" in decisions else "pending"
        results.append((rule, sorted(unmatched), [], status))
    return results


def code(value):
    return "<code>" + html.escape(value).replace("\n", r"\n").replace("\r", r"\r") + "</code>"


def report(results):
    lines = ["## Documentation Impact Check", ""]
    if not results:
        lines.append("只有文档改动或没有文件变化。")
    labels = {"updated": "已改文档", "explained": "已说明原因", "pending": "待核对"}
    for rule, hits, edited, status in results:
        key = rule["id"]
        lines.extend([f"### {key} · {labels[status]}", ""])
        files = "、".join(map(code, hits[:8]))
        if len(hits) > 8:
            files += f" 等 {len(hits)} 个文件"
        lines.append("- 变动文件　" + files)
        if rule["docs"]:
            lines.append("- 相关文档　" + "、".join(map(code, rule["docs"])))
        else:
            lines.append("- 路径尚未登记。请在 .github/documentation-impact/rules.json 补充对应文档。")
        if edited:
            lines.append("- 已修改　" + "、".join(map(code, edited)))
        if rule.get("review"):
            lines.append("- " + html.escape(rule["review"]))
        if status == "pending":
            lines.append(f"- 如文档仍适用，在 PR 描述中另起一行写 `Docs-unchanged: {key} <实际原因>`。")
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="Local base branch or commit")
    parser.add_argument("--body-file", type=Path, help="Local copy of the PR description")
    parser.add_argument("--event", action="store_true", help="Read a GitHub pull_request event")
    args = parser.parse_args()
    if args.event:
        pr = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))["pull_request"]
        base, head = pr["base"]["sha"], pr["head"]["sha"]
        if not all(re.fullmatch("[0-9a-f]{40}", rev) for rev in (base, head)):
            raise ValueError("Invalid pull request revision")
        if git("rev-parse", "HEAD").decode().strip() != head:
            raise ValueError("Checkout does not match the pull request head")
        body = pr.get("body") or ""
        changed = changes(base, head)
    else:
        if not args.base:
            parser.error("For a local run use --base origin/main or --base HEAD")
        body = args.body_file.read_text(encoding="utf-8") if args.body_file else ""
        changed = changes(args.base)
    config = json.loads((HERE / "rules.json").read_text(encoding="utf-8"))
    validate(config)
    results = assess(changed, config, body)
    summary = report(results)
    if args.event and os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            print(summary, file=f)
    print(summary)
    return int(any(row[3] == "pending" for row in results))


if __name__ == "__main__":
    sys.exit(main())

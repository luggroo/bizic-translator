# 翻译工具维护手册

提交代码前，用 [Documentation Impact Check](../.github/documentation-impact/README.md) 查看这次改动涉及哪些手册。

[查词和翻译](../README.md) · [检索、语法与 BGE 实验](retrieval.md) · [借词补音](loan-pronunciation-lookup.md) · [翻译样例](translation-examples/) · [运行记录](translation-runs/) · [展示文件](../showcase/) · [检索评测](evaluation/)

## 词典、语法和借词表分别怎么更新？

| 要查的内容 | 版本记在哪里 | 怎样更新 |
| --- | --- | --- |
| 静态词典 | [manifest.json](../skills/translate-tujia/lexicon/manifest.json) 的 `revision`、文件摘要和分片清单 | [更新任务](../.github/workflows/update-static-lexicon.yml)每天 UTC 08:27 定时检查 Dictionary，也可以手动运行 |
| 借词和地方读音 | [inputs.lock.json](../inputs.lock.json) 里的 Dictionary 提交及摘要 | 在 Dictionary 校订，更新这里的锁，再编译查询表 |
| 语法 | `inputs.lock.json` 里的 Apps 模板、Dictionary 引文及合成结果摘要 | 在 Apps 改正文，在 Dictionary 核对引文。更新两组输入和合成结果后再检查引文行号 |
| 译例展示 | [showcase/site](../showcase/site/) | 选好网页和 PDF 后，由 Apps 和 Dictionary 分别更新展示清单 |

## 核对静态词典

先读 `manifest.json` 的 `revision`。下面假设同级目录下的 `bizic-dictionary` 已检出该提交，并且工作区干净。可先用 `git -C ../bizic-dictionary rev-parse HEAD` 对照。检验时用到 Python 3.10 以上和 Node.js。

```sh
python3 scripts/verify-site-contract.py \
  --source ../bizic-dictionary/site/dictionary.json.gz \
  --metadata-source ../bizic-dictionary/site/data.json.gz \
  --site-root ../bizic-dictionary/site \
  --directory skills/translate-tujia/lexicon
python3 scripts/export-readable-lexicon.py lookup \
  --directory skills/translate-tujia/lexicon --query 好 --limit 5
```

词库和网站更新的时间可能不同。只有网站也用了这份数据，才用 `--contract-file` 对照 [网站摘要](https://www.tujia.biz/text/contract.json)。词条、见证或来源 ID 被删除或重新分配时，自动更新会停下来。先核对原记录和各端链接，再安排三仓一起改接口。日常改释义请到 [Dictionary](https://github.com/luggroo/bizic-dictionary)，分片会重新生成。

工作流每次取 Dictionary 的一个提交。检查发现差异后才重建。PR 只验证，其他触发方式在分片有变化时可能向 `main` 提交生成结果。

## 在本地核对语法和借词表

```sh
python3 scripts/pinned.py
python3 scripts/pinned.py --check
python3 scripts/check-grammar-skill.py
```

首条命令按锁恢复研究文件，生成 `.cache/apps/docs/reference-grammar.md`。`src/tujia_lex/loan_data/` 下的 `rules.json` 和 `characters.json.gz` 随包分发，脚本只核对它们。`--check` 发现文件缺失或不一致时会报错，保留本地文件供比较。三仓在同一个父目录时，可以设 `BIZIC_SOURCES` 指向这个目录，脚本从指定提交读取内容。

编译和测试的顺序见[借词补音](loan-pronunciation-lookup.md#构建与验证)。要复现实验，另记词典版本、查询命令、方言、模型或检索方式。BGE 需要单独生成索引。

## 打包

```sh
python3 scripts/package-translator.py --output dist/translator
python3 scripts/package-translator.py --output dist/translator-offline --include-static-lexicon
```

用空的目标路径。普通包省略静态词典，在包里运行 `python3 scripts/check-grammar-skill.py --without-static-lexicon`。离线查词选第二个包。需要把研究资料也打进去，打包前先取数，检查随包文件和使用许可。

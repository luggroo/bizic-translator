# Bizic Translator · 土家语翻译

Bizic Translator 是一套土家语翻译工具，支持北部土家语、南部土家语与汉语、英语等语言互译。

[翻译 Skill](skills/translate-tujia/SKILL.md) · [翻译样例](https://github.com/luggroo/bizic-translator/tree/main/docs/translation-examples) · [实验记录](https://github.com/luggroo/bizic-translator/tree/main/docs/translation-runs) · [评测](https://github.com/luggroo/bizic-translator/blob/main/docs/translate-tujia-skill-evaluation.md)

## 先查一个词

在完整仓库的根目录用 Python 3.10 以上运行。下面三条命令分别查汉语词义、土家语拼写和汉字文白读音。

```sh
python3 scripts/lightweight-synonym-search.py '经济损失' --dialect north
python3 scripts/reverse-lookup.py --query soxtir --notation ye
python3 scripts/lookup-loan.py 架 --local-readings
```

前两条用仓库自带的静态词典。第三条查打包的读音表。“架”的吉首白读 `ka5` 见“十字架儿”，文读 `tɕia5` 见“吵架”。[查出处和更多读音](docs/loan-pronunciation-lookup.md) · [下载文白对照表](https://github.com/luggroo/bizic-dictionary/blob/3935ca86331f083950658cac263d25f88c3f8286/research/loan-phonology/data/han-registers.xlsx)

## 数据从哪里来？

- [Dictionary](https://github.com/luggroo/bizic-dictionary) 维护词条、例句、借词和地方读音。这里的静态词典按版本导出。查词可以离线，改词请到 Dictionary。
- [Apps](https://github.com/luggroo/bizic-apps) 维护参考语法和网站。这里维护翻译规则、检索工具、实验和[选入网站的译例](https://github.com/luggroo/bizic-translator/tree/main/showcase)。
- 要编译资料或复现实验，先运行 `python3 scripts/pinned.py`。改动后运行 `python3 scripts/pinned.py --check`。[维护手册](https://github.com/luggroo/bizic-translator/blob/main/docs/README.md)列出了静态词典、读音表和语法各自的更新步骤。

## Translating to and from Tujia

Start with the [translation guide](skills/translate-tujia/SKILL.md) for Northern and Southern Tujia. Use the [grammar index](skills/translate-tujia/references/grammar-index.md) to find examples for a construction.

The default lookup runs locally against text shards exported from [Bizic Dictionary](https://github.com/luggroo/bizic-dictionary). For spellings that vary by source, try `python3 scripts/reverse-lookup.py --query heircef --notation ye --affix-tone`. The results keep the original spelling and the source of each reading.

[Static queries, grammar, BGE setup and evaluation](https://github.com/luggroo/bizic-translator/blob/main/docs/retrieval.md)

## 打包使用

```sh
python3 scripts/package-translator.py --output dist/translator-offline --include-static-lexicon
```

需要离线查词就保留 `--include-static-lexicon`。去掉它可以生成较小的包。选一个还没用过的输出目录。打包后在离线包根目录运行 `python3 scripts/check-grammar-skill.py`，小包加 `--without-static-lexicon`。

[反查拼写](skills/translate-tujia/references/reverse-translation.md) · [检索与 BGE 实验](https://github.com/luggroo/bizic-translator/blob/main/docs/retrieval.md) · [60 个译式的逐例审阅](docs/evaluation/compositional/challenge-translations.md)

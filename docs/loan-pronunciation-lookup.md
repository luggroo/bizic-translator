# 汉借词读音映射表

## 吉首和重庆的文白异读

输入 `python3 scripts/lookup-loan.py 架 --local-readings` 可查吉首白读 `ka5` 和文读 `tɕia5`。李启群《吉首方言研究》第 39 页分别举「十字架儿」和「吵架」，《汉字音典》吉首白读还举「葡萄架」。搜索 `ga` 和 `jia` 都能找到这个汉字。`--register 白` 筛选白读。每个结果的 `witnesses` 保留各出处的页码或行号、用例和原本的文白标记。[原书逐条转录](https://github.com/luggroo/bizic-dictionary/blob/3935ca86331f083950658cac263d25f88c3f8286/research/loan-phonology/data/loan-sources/jishou-li-2002.tsv)

吉首有文白标记的检索字共 101 个，96 个两读俱全，3 个仅标文，2 个仅标白。其中《吉首方言研究》第 37–40 页有 89 条对照、86 个不同字；《汉字音典》两份电子字表合计 8,181 行，吉首表显式标注文白的字有 66 个。这些来源重合 51 字。原书对「解」和「间」分组举例，工作簿逐条保留。重庆字表补当地另有记录的读音，保留其原有的用例和标注。[Excel 工作簿](https://github.com/luggroo/bizic-dictionary/blob/3935ca86331f083950658cac263d25f88c3f8286/research/loan-phonology/data/han-registers.xlsx) · [101 字对照表 TSV](https://github.com/luggroo/bizic-dictionary/blob/3935ca86331f083950658cac263d25f88c3f8286/research/loan-phonology/data/han-registers.tsv) · [来源与版本](https://github.com/luggroo/bizic-dictionary/blob/3935ca86331f083950658cac263d25f88c3f8286/research/loan-phonology/data/loan-sources/register-sources.json)

见系二等专项从《广韵》按音韵地位逐条筛查，另列影、晓、匣等喉音字。查「二等书页外线索」可见「鞋」在吉首有显式的文白标注，「皆」的两种声形则各出自一个调查点。复核地方读音时，表中保留小韵、反切、吉首与重庆的实际读音以及各自的证据。[1,573 条中古字条和地方读音](https://github.com/luggroo/bizic-dictionary/blob/3935ca86331f083950658cac263d25f88c3f8286/research/loan-phonology/data/loan-sources/velar-second/screen.tsv)

## 南北借词音映射

最终成果为可直接查读音的表，运行时不需要知道来源、代查字或历时推导。

- [北部表](https://github.com/luggroo/bizic-dictionary/blob/3935ca86331f083950658cac263d25f88c3f8286/research/loan-phonology/data/loan-readings-north.tsv)：13,018 个汉字，含多音候选。
- [南部表](https://github.com/luggroo/bizic-dictionary/blob/3935ca86331f083950658cac263d25f88c3f8286/research/loan-phonology/data/loan-readings-south.tsv)：13,023 个汉字，含多音候选。
- 两表均为 UTF-8 TSV，列为“汉字、调号拼音、IPA、分义”；不含来源或推导列。
- CLI 读取同一份压缩 JSON 映射表，仅依赖 Python 标准库。多音候选的优先级已离线确定。

```bash
python3 scripts/lookup-loan.py 朵 --target north
python3 scripts/lookup-loan.py 珙 --target north
python3 scripts/lookup-loan.py 难 --target north --sense 患难
python3 scripts/lookup-loan.py 难 --target north --choices '{"0":"lán"}'
```

`resolved` 返回整词拼音和 IPA；`needs-selection` 返回最终读音候选，可按语境或 `--choices` 选择；`missing-character` 表示至少一字无映射，整词只保留汉字，不输出部分读音。`--choices` 选择最终拼音或 IPA，运行时不使用诸如 `lan5` 的来源记音。

## 离线整理

原有字音优先：北部永顺→吉首，南部解放岩→吉首；保留分义和文白等候选。北部 i/y 及其介音前保留 n/l，ian/iang/üan/üang 合并为 iã，t/tʰ/d/l 后的 in 对应 ɜ̃ 等既定规则均在构建时应用。运行时不执行这些规则。

缺字依次从下列同音组补齐：

| 资料 | 采用范围 |
| --- | --- |
| 小学堂《洪武正韵》 | 按声调、清浊及小学堂拟音分组；主表 14,561 条、10,591 种字形字符串，其中 10,575 个单字可直接作为 Unicode 字键。 |
| 韵典网《洪武正韵牋》 | 正文字头及小韵编号；不读取另列的古音、逸字和释义。 |
| 汉字音典《蒙古字韵》 | 完整拟音及调类；不把入声与同形阴声韵混为一组。 |
| 汉字音典《中原音韵》 | 第一套完整拟音及调类；不混合多套拟音方案。 |

只用原有表中已能明确选读的字作参照，不把本次补出的字继续当参照。参照字在相应韵书有多个读音组时，跳过该参照字，避免把“捶／揣”现代常读误用于其《洪武正韵》的都火切异读。相互独立的参照字多数一致时采用该音，票数相同则保留多个候选；保留原字的既有读音。

例如“朵”经《蒙古字韵》与直接记录的“朶”对应，得到北部 dò；“珙”以同组“拱、鞏”的一致读音得到 gòng。

小学堂官方提供的批量声韵下载按 PDM 发布。此构建使用保留其字号、主表、又音、又切及拟音表的公开 Excel 副本；官方原包因当前 IP 封锁未取得，未声称已逐字节比对。副本地址、版本、散列和各资料范围见 `data/loan-sources/historical-source-manifest.json`。原始方言字表的 MCPDict MIT 声明保留于 `UPSTREAM-LICENSE`。

## 构建与验证

日常查读音直接使用编译好的查询表。改来源时，先在 [Dictionary 的借词研究目录](https://github.com/luggroo/bizic-dictionary/tree/main/research/loan-phonology) 校订，再核对 Translator 的 `inputs.lock.json`。在 Translator 根目录用独立 Python 环境运行以下命令。

```sh
python3 -m pip install -e '.[loan-build]' 'pytest>=8,<9'
python3 scripts/pinned.py
python3 -m pytest tests/test_loan_lookup.py tests/test_velar_components.py data/loan-sources/velar-second/test_screen.py -q
python3 scripts/build-loan-readings.py
python3 scripts/build-local-readings.py
python3 scripts/screen-velar-second.py --check
python3 scripts/export-register-table.py --tsv data/han-registers.tsv
python3 scripts/pinned.py --check
```

对照[借词检查工作流](https://github.com/luggroo/bizic-translator/blob/main/.github/workflows/check-loan-phonology.yml)，检查 `src/tujia_lex/loan_data/` 和 `skills/translate-tujia/assets/` 两处生成表。查询表重建后再查一次“架”，核对读音、文白标记和出处。

`loan_build.py`、`characters.json.gz` 和 `rules.json` 只用于离线构建。历史同音分组事实在 `historical-homophones.json.gz`，逐字整理记录在 `homophone-build-audit.json.gz`，数量和散列在 `compiled-readings-summary.json`。日常补音读取 `readings.json.gz`，查询地方读音时读取 `local-readings.json.gz`。

输出采用固定排序和 gzip 时间戳，可重复构建。CI 检查测试和生成表一致性。个人技能附带相同读音表及独立查询脚本。

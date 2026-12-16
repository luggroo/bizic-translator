# Documentation Impact Check

改完代码，打开 PR 的检查摘要。每组会列出改过的文件和需要核对的手册。打开对应章节，按新行为读一遍操作步骤。

- **操作变了**，在同一个 PR 修改对应手册。每组改到至少一份关联文档，检查就会通过这一组。其他相关章节仍由审阅人核对。
- **原说明仍适用**，在 PR 描述里另起一行，写明模块名和原因。每组各写一行，放在注释和代码块外。保存描述即可重跑。
- **新路径显示 `unmapped`**，在 [rules.json](rules.json) 登记代码和手册的关系。只有测试样本等确实不用更新说明时，也可以用 `unmapped` 作模块名，写明原因。

例如，查词脚本只换了缓存方式，命令和输出都没变。可以写成下面这样。

```text
Docs-unchanged: retrieval 只缓存重复查询，命令、排序和返回字段都没变。
```

模块名以本次检查摘要为准。检查只看路径和说明格式。涉及其他仓库时，把配套 PR 链接放进描述，方便审阅人一起看。GitHub 不会替你修改另一个仓库。

## 提交前检查

在仓库根目录运行，需要 Git 和 Python 3.10 以上。

```sh
python3 -B .github/documentation-impact/check.py --base origin/main
python3 -B .github/documentation-impact/test_check.py
```

本地检查从分支共同祖先算起，包含已提交改动、暂存区、工作区和未被忽略的新文件。只看尚未提交的改动可用 `--base HEAD`。要试 PR 描述，给命令加 `--body-file /tmp/pr-body.md`，把这个文件放在仓库外。

## 补充规则

每组有唯一的 `id`、一组代码路径 `paths` 和一组文档路径 `docs`。所有路径从仓库根目录写起。匹配区分大小写，`*` 可以跨目录。一个文件可以命中多组。改名时，旧位置和新位置都要检查。标有 `fallback` 的规则只处理前面还没匹配的文件，按顺序取第一条。

`docs` 中的文件必须存在。`review` 可以补充跨仓核对事项。只改 Markdown、MDX、reStructuredText 或 AsciiDoc 时，仍校验文档路径。

[工作流](../workflows/documentation-impact.yml)在 PR 打开、重开、推送新提交、编辑描述及转为待审时运行。它比较 PR 的基准和提交，遇到未处理的模块返回失败。要让失败的检查拦住合并，在 GitHub 的主分支规则中把 **Documentation Impact Check** 设为必需检查。

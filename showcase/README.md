# 网站展示的译例

[原始实验记录](../docs/translation-runs/)、[翻译样例](../docs/translation-examples/)和[评测](../docs/translate-tujia-skill-evaluation.md)保留实验当时的输入版本、引文和脚本。早期材料来自 [Dictionary 1ace561](https://github.com/luggroo/bizic-dictionary/tree/1ace561ee01f164c1847a12ce568cb65cd71c6e3)。取数脚本不会运行旧实验。

要把新译例放上网站，先核对原文和译文的公开许可，再把选好的 HTML 或 PDF 放进 [site](site/)。网站外壳、样式和交互在 Apps 维护。

1. 在 Translator 提交展示文件，记下完整提交号、路径和 SHA-256。
2. 在 Apps 的 `dictionary.lock.json` 和 Dictionary 的 `scripts/inputs.lock.json` 更新各自使用的展示文件。两边都按清单取文件。五个旧 JSON 地址由构建程序从相应 PDF 还原。
3. 在 Apps 预览链接和 PDF，在 Dictionary 检查读本构建。撤回译例时也要核查旧 URL、PDF 和生成的 JSON。

公开仓库中已提交的实验记录可以直接访问。敏感查询和未获授权的原件另存。

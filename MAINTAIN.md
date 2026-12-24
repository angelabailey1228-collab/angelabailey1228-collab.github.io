# 更新作品集

[访问个人网站](https://angelabailey1228-collab.github.io/) · [项目目录](README.md)

同一份项目说明用于 GitHub 和个人网站。运行新增或精选命令时，两个首页自动同步。直接修改项目说明或配图后，双击 Windows 根目录的 `Refresh_Site.cmd`，或运行 `python portfolio.py build`。浏览器打开根目录的 `index.html` 即可离线预览。

网站模板放在 `tools/template.html`，生成器放在 `tools/build_site.py`。详情页支持标题、列表、表格、Markdown 图片和链接、行内代码和代码块。图片、结果表等文件放在项目内。首页交互实验读取 `projects/sampling-audit/results.csv`。直接修改生成的 `index.html` 或根目录 `README.md` 会在下次生成时被覆盖。

所有命令只更新本地文件。要发布，请在从线上仓库克隆的工作目录中保存项目变更，并将审核过的项目目录、两份首页及变动过的 `featured.json` 一同提交到 `main`。Pages 部署完成后刷新检查。请保留 `projects/`、`tools/` 和 `assets/` 各级路径。

在仓库根目录打开终端。使用 Python 3.10 及以上版本，不需要安装第三方包。命令只修改本地文件，没有上传或发布步骤。

## 新增一项

运行 `python portfolio.py new`。Windows 也可双击根目录的 `Add_Project.cmd`。按提示填写英文代号、方向、项目名、角色、方法和一句话发现。已有目录会受到保护。

例如用 `credit-risk` 新建项目后，进入 `projects/credit-risk/` 补充说明。

| 文件 | 更新方法 |
| --- | --- |
| `README.md` | 在初始简介后写清研究问题、个人工作、团队结果与限制。用相对链接指向公开材料。 |
| `project.json` | 首页读取这里的标题、分类、排序、角色、方法和结论。修改后运行 `python portfolio.py build`。 |
| `cover.png` | 可选成果图。建议 1088 × 684 像素。图内保留数据范围、指标单位、对照组和可读结论。 |
| `demo.py` | 可选复核脚本。核查代码后在 JSON 中加上 `"demo": "demo.py"` 才会被批量运行。 |

`group` 取 `analysis`、`model` 或 `quant`，组内按 `order` 从小到大排列。直接修改根目录 README 会在下次生成时被覆盖，项目详情页可以自由编辑。要更改首页自我介绍或栏目名，请编辑 `portfolio.py` 的 `render` 或 `GROUPS`。

## 更换精选图

例如新项目已有 `cover.png` 时，执行 `python portfolio.py feature credit-risk 1` 即可把它放在左上角。四个位置依次为左上、右上、左下、右下。项目已在图中时会交换两个位置，被换下的项目留在索引。记录保存在 `featured.json`。

## 公开前核对

1. 执行 `python portfolio.py build` 生成网站和仓库首页。执行 `python portfolio.py check` 核对目录、首页同步状态及本地链接。外部链接需要单独确认。
2. 检查新代码，执行 `python portfolio.py run` 运行已登记的脚本。课程案例从汇总量复核，不包含原始数据或完整训练流程。
3. 用 `git status --short` 查看变更，只选择拟公开的成品。检查文件名、Office 属性、图像、截图、表格和提交记录是否包含身份信息、原始数据、密钥或团队未授权的内容。忽略规则只能减少误加，不能替代审阅。
4. 精选案例 PDF 是单独排版的投递版，新增项目不会改动它。更新投递版时替换同名文件即可。

[返回作品集](README.md)

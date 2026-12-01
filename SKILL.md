---
name: yuque
description: "读写语雀（Yuque）知识库文档的命令行链路。当用户提到语雀/yuque、把 markdown 或内容写到语雀知识库、创建/更新语雀文档、往语雀传图片附件、文章配图/架构图上传、或要求从语雀读取内容时使用。走 yuque-cli（Cookie 认证 Web API），无需官方会员 Token；配图产图走 svg-diagram 技能。"
---

# yuque：语雀读写 CLI

`yuque`（PyPI 包 `yuque-cli`）通过 Cookie 认证驱动语雀网页版内部接口，**免费账号可用，不需要会员 Token**。以写为主：创建、更新、上传附件、发布文档。

## 前置依赖（开工前逐项确认）

| 依赖 | 类型 | 获取方式 | 用途 |
|---|---|---|---|
| Python ≥ 3.10 | 运行时 | — | yuque-cli 与直连脚本的运行环境 |
| `yuque-cli` ≥ 3.5.0 | CLI | `python -m pip install yuque-cli` | 全部读写命令（升级：`python -m pip install -U yuque-cli`，作者更新很勤） |
| `httpx` | Python 库 | 随 yuque-cli 自带；缺了再 `python -m pip install httpx` | 插图直连 PUT（[scripts/yuque_direct_put.py](scripts/yuque_direct_put.py)） |
| `svg-diagram` | 前置 skill | `npx skills add bybit-exchange/svg-diagram -g`，或从 GitHub 仓库取根目录 `SKILL.md` 放进 skills 目录：<https://github.com/bybit-exchange/svg-diagram> | 配图（架构图/流程图）的标准产图方式 |
| `archify` | 可选 skill | — | 需要可交互/多页讲解页的场景才用；文章静态配图默认走 svg-diagram |

进入本 skill 的第一件事：`yuque --version` 确认 CLI 在、`yuque auth status` 确认登录态；涉及配图再确认 svg-diagram 已装（skills 目录里有该目录、`/svg-diagram` 能调用）。

## 登录态

所有命令依赖本地 session（`~/.config/yuque-cli/session.json`）。**首选手动喂 cookie**（v3.5.0 的 `yuque auth login` Playwright 弹窗有 bug，会抓到匿名 session）：

1. 用户在已登录语雀的浏览器里 F12 → Network → 刷新 → 任选请求复制 `Cookie:` 请求头整串
2. `yuque auth login --cookie "整串cookie"`（写操作必需 `_yuque_session` + `yuque_ctoken` 两个字段，整串最稳）

session 几天到几周过期，报 401/未登录就重走一遍。cookie 等同登录凭证：只落 session.json（0600），不回显完整值、不写进任何会外发的文件。备选 `--manual` / `--cdp` 见 [references/auth.md](references/auth.md)。

## 常用命令速查

```bash
yuque space list            # 列出可访问空间（个人 + 组织）
yuque repo list             # 列出我的知识库，拿 repo slug
yuque repo toc <知识库>     # 目录树；拿父节点 UUID（-p 用）
yuque doc list <知识库>     # 列文档，拿已有文档 slug

# 创建文档：正文从 md 文件读（推荐，比 -b 内联稳，不受转义影响）
yuque doc create 用户名/知识库 -t "文档标题" -F ./note.md
# 指定 slug、可见性、父节点
yuque doc create 用户名/知识库 -t "标题" --slug my-doc --public -p <父节点ID> -F ./note.md
# 更新（先取后合并：未给字段保持原值；更新后自动发布）
yuque doc update 用户名/知识库/文档slug -t "新标题" -F ./note.md --publish
# 上传图片/附件，输出对应 markdown 片段（插图务必走「三条铁律」第 1 条的直连路径）
yuque doc upload 用户名/知识库/文档slug ./img.png ./doc.pdf
# 发布 / 删除（软删，回收站可恢复）
yuque doc publish 用户名/知识库/文档slug
yuque doc delete -y 用户名/知识库/文档slug

yuque doc get 用户名/知识库/文档slug        # 干净 Markdown 正文
yuque doc get <url> --json                  # 详情（含 doc id，直连 PUT 用）
```

正文用 `-F`（文件）或 `-`（stdin），内联 `-b` 只适合短文本。`--public`/`--private` 不给则继承知识库默认。通用 flag、结构能力边界（表格/目录树/数据表哪些能建哪些建不了）见 [references/commands.md](references/commands.md)。

## 三条铁律（实测教训）

1. **插图必须直连**：CLI v3.5.0 客户端转换器（mistune 改版）对正文里的 `![]()` 直接崩溃（`image() got an unexpected keyword argument 'url'`），`<img>` 标签则落库成转义文字。唯一活路：`yuque doc upload` 拿 CDN 外链 → [scripts/yuque_direct_put.py](scripts/yuque_direct_put.py) 直连 PUT（`format=markdown` 让服务端转换）→ 发布。完整三步与图片语法生死表见 [references/images.md](references/images.md)。
2. **`doc update` 可能静默失效或内容翻倍**（报"已更新/已发布"但发布快照不变，或内容翻倍）。同主题修改优先用直连 PUT 路径；不要反复纠缠修复——直接新建一个编号+1 的新文档（如 zlib2 坏了就建 zlib3），旧文档留给用户处理。
3. **验证只信 `GET /api/docs/{id}?book_id=<库id>` 的 `content` 字段**（lake 格式真值，不走缓存）；`/{space}/{repo}/{slug}/markdown` 导出有 CDN 缓存，回读必须加 `?plain=true&t=<毫秒时间戳>`。lake 标记开销大，**CONTENT_LEN 变大 ≠ 内容重复**，判重看章节标题 `count == 1`。详见 [references/verify.md](references/verify.md)。

## 配图：svg-diagram 技能

文章配图的**标准产图方式是 svg-diagram 技能**（手写 SVG，2026-12-01 起替代 archify 截图方案）。

**正文写作规则（2026-12-01 用户指定）**：

- 结构示意（字节布局、编码示例、数据流转、协议格式）**一律用 svg-diagram 产 SVG 插图**，不写 ASCII 字符画（`┌─┐` 框图）或缩进 text 块示意
- 提及标准库入口/源码用法时给**简洁代码块**（几行真实 API + 行内注释点出选型原因），不用「● compress/zlib（compress.go）—— …」式文字列表引用

svg-diagram 关键约定：必须声明 CJK 字体栈（`'PingFang SC', 'Microsoft YaHei', 'Noto Sans CJK SC', system-ui, sans-serif`）、虚线分组框（`stroke-dasharray 6,4`）、转折用 C/Q 曲线（禁直角）、箭头 marker 数学（缺口箭头、`refX=2`、`markerUnits="userSpaceOnUse"`、起点让 5px 终点让 11px）、块间距 ≥25px；自带零依赖 Node 检查器 `tools/svg-lint`（12 项检查）可校验产物。

产出的 `.svg` 走插图直连流程上传：**语雀会自动给 SVG 生成 PNG 转码版，正文 `![]()` 优先插 PNG 链接**（渲染兼容性最好）。archify（HTML 原生图）保留给需要可交互/多页讲解的场景。

# yuque skill

Claude Code 技能：读写语雀（Yuque）知识库文档的命令行链路。

`yuque` CLI（PyPI 包 [yuque-cli](https://pypi.org/project/yuque-cli/)）通过 Cookie 认证驱动语雀网页版内部接口，**免费账号可用，不需要官方会员 Token**。以写为主：创建/更新文档、上传附件、发布，配图走 [svg-diagram](https://github.com/bybit-exchange/svg-diagram) 技能产 SVG。

## 目录结构

```
yuque/
├── SKILL.md                      # 主入口：前置依赖、登录态、命令速查、三条铁律、配图规则
├── references/
│   ├── auth.md                   # 登录方式对比、v3.5.0 弹窗 bug、session 过期处理
│   ├── commands.md               # 通用 flag、目标地址形态、结构能力边界
│   ├── images.md                 # 插图直连三步、图片语法生死表
│   └── verify.md                 # 验证真值来源、CDN 缓存绕过、发布接口、判重方法
└── scripts/
    └── yuque_direct_put.py       # 直连 PUT 脚本（插图唯一可靠路径的第 ② 步）
```

## 安装

```bash
# 1) 装到 Claude Code 技能目录（全局）
npx skills add <owner>/yuque -g        # 去掉 -g 装到项目级
# 或手动：把本仓库克隆后，将 yuque/ 目录放进 ~/.claude/skills/

# 2) 依赖
python -m pip install yuque-cli        # Python ≥ 3.10，含 httpx
npx skills add bybit-exchange/svg-diagram -g   # 配图前置技能（推荐）

# 3) 登录（手动喂 cookie，最稳）
yuque auth login --cookie "浏览器 F12 复制的整串 Cookie"
yuque auth status
```

## 前置依赖一览

| 依赖 | 类型 | 用途 |
| --- | --- | --- |
| Python ≥ 3.10 | 运行时 | yuque-cli 与直连脚本 |
| `yuque-cli` ≥ 3.5.0 | CLI | 全部读写命令 |
| `httpx` | Python 库 | 直连 PUT（随 yuque-cli 自带） |
| `svg-diagram` | skill | 文章配图标准产图方式 |
| `archify` | skill（可选） | 可交互/多页讲解页场景 |

## 关键实测结论（细节见 references/）

1. **插图必须直连 API**：CLI 客户端转换器对正文 `![]()` 崩溃、`<img>` 落库成转义文字；唯一活路是 `doc upload` 拿外链 + 直连 PUT `format=markdown`。
2. **`doc update` 可能静默失效或内容翻倍**：同主题修改优先直连 PUT；修复失败不要纠缠，新建编号 +1 的新文档。
3. **验证只信 `GET /api/docs/{id}?book_id=` 的 `content` 字段**：markdown 导出有 CDN 缓存，回读必须带时间戳参数。

## 安全注意

Cookie / session.json 等同登录凭证：只落本地 session 文件（0600），不回显完整值、不提交、不写进任何会外发的文件。

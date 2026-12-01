# 登录与认证细节

主 SKILL.md 的「登录态」一节记录了首选流程，这里记备选方式和排查。

## 三种登录方式

| 方式 | 命令 | 何时用 |
|---|---|---|
| ✅ 手动喂 cookie（首选） | `yuque auth login --cookie "整串cookie"` | 默认。写操作必需 `_yuque_session` + `yuque_ctoken` 两个字段，整串最稳 |
| `--manual` | `yuque auth login --manual` | 交互粘贴 cookie，适合人工操作时 |
| `--cdp` | `yuque auth login --cdp` | 本地浏览器开着带调试端口时自动抓 |

## v3.5.0 `auth login` 弹窗 bug（2026-11-30 实证）

`yuque auth login`（Playwright 弹窗）只凭「有 `_yuque_session` cookie 且不在登录页」就判定登录完成，但语雀 `/login` 页会给游客发匿名 `_yuque_session`，导致弹窗秒关、抓到未登录 session（`/api/mine` 回 401）。所以**首选改用手动喂 cookie**，弹窗方式不要依赖。

## session 与过期

- 位置：`~/.config/yuque-cli/session.json`（0600 权限）
- 有效期：几天到几周，过期报 401/未登录，重走 `--cookie` 流程即可
- cookie 等同登录凭证：只落 session.json，不回显完整值、不写进任何会外发的文件

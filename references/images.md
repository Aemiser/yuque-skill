# 插图：唯一可靠路径（2026-11-30 实证）

主 SKILL.md「三条铁律」第 1 条的完整展开。CLI v3.5.0 客户端转换器（mistune 改版）有图片 bug，**插图必须绕过它的正文转换，直连 API**。

## 完整三步

```bash
# ① 上传图片拿 CDN 外链（这一步 CLI 可靠；SVG 也可以传，语雀会自动生成 PNG 转码版）
yuque doc upload 用户名/知识库/文档slug ./diagram.png
```

② 直连 PUT 重写正文（凭据从 `~/.config/yuque-cli/session.json` 本地读，**不打印、不外发**）——用 [scripts/yuque_direct_put.py](../scripts/yuque_direct_put.py)：

```bash
# doc id 从 `yuque doc get <url> --json` 拿；正文 md 里图片用原生 ![](CDN外链) 语法
python scripts/yuque_direct_put.py <doc_id> "文档标题" ./note.md
```

脚本逻辑（自己内联写时照抄）：

```python
import httpx, json, pathlib
sess = json.loads(pathlib.Path.home().joinpath(".config/yuque-cli/session.json").read_text(encoding="utf-8"))
cookies = sess["cookies"]
headers = {
    "Cookie": "; ".join(f"{k}={v}" for k, v in cookies.items()),
    "User-Agent": "Mozilla/5.0",
    "x-requested-with": "XMLHttpRequest",
    "Referer": "https://www.yuque.com/",
    "Content-Type": "application/json",
    "x-csrf-token": cookies.get("yuque_ctoken", ""),
}
payload = {"title": "文档标题", "body": md正文, "format": "markdown"}
httpx.put(f"https://www.yuque.com/api/docs/{doc_id}", headers=headers, json=payload)
```

③ 发布并验证（见 [verify.md](verify.md)）。

## 图片语法生死表（均实测）

| 写法 | 走哪条路 | 结果 |
| --- | --- | --- |
| ✅ markdown 原生 `![alt](url)` | 直连 PUT `format=markdown` | 服务端转换器生成**真图片卡** `<card name="image">`，正常渲染 |
| ❌ markdown `![]()` | CLI（create/update/-F） | 客户端转换器崩溃：`image() got an unexpected keyword argument 'url'` |
| ❌ HTML `<img src="..." />` | CLI create 或直写 PUT | 落库成**转义文字** `&lt;img src=&quot;...`，编辑器里显示为文本不是图 |

要点：**只有「markdown 原生语法 + 直连 PUT」这一条组合是活的**。上传拿外链用 CLI 没问题，坏的是正文转换环节。

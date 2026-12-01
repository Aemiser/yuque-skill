#!/usr/bin/env python3
"""语雀直连 PUT：重写文档正文（插图唯一可靠路径的第 ② 步）。

CLI v3.5.0 客户端转换器对正文里的 markdown 图片语法有 bug，必须绕过它直连
API。凭据从 ~/.config/yuque-cli/session.json 本地读，不打印、不外发。

用法:
    python yuque_direct_put.py <doc_id> "文档标题" ./note.md
    # 或从 stdin 读正文:
    cat note.md | python yuque_direct_put.py <doc_id> "文档标题" -

doc id 从 `yuque doc get <url> --json` 拿。正文里图片用原生 ![](CDN外链)
语法（上传外链用 `yuque doc upload`）。PUT 成功后仍需发布+验证，见
references/verify.md。
"""

import json
import pathlib
import sys

import httpx

SESSION_PATH = pathlib.Path.home() / ".config" / "yuque-cli" / "session.json"
API_BASE = "https://www.yuque.com"


def load_headers() -> dict:
    sess = json.loads(SESSION_PATH.read_text(encoding="utf-8"))
    cookies = sess["cookies"]
    if "_yuque_session" not in cookies or "yuque_ctoken" not in cookies:
        sys.exit("session.json 缺 _yuque_session 或 yuque_ctoken，重新 `yuque auth login --cookie` ")
    return {
        "Cookie": "; ".join(f"{k}={v}" for k, v in cookies.items()),
        "User-Agent": "Mozilla/5.0",
        "x-requested-with": "XMLHttpRequest",
        "Referer": "https://www.yuque.com/",
        "Content-Type": "application/json",
        "x-csrf-token": cookies.get("yuque_ctoken", ""),
    }


def main() -> None:
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    doc_id, title, body_path = sys.argv[1:4]
    if body_path == "-":
        body = sys.stdin.read()
    else:
        body = pathlib.Path(body_path).read_text(encoding="utf-8")

    headers = load_headers()
    payload = {"title": title, "body": body, "format": "markdown"}
    resp = httpx.put(f"{API_BASE}/api/docs/{doc_id}", headers=headers, json=payload, timeout=30)
    if resp.status_code != 200:
        sys.exit(f"PUT failed: HTTP {resp.status_code}\n{resp.text[:500]}")
    data = resp.json()
    # 契约：s（status）非 200 表示业务层失败
    if data.get("status") not in (None, 200):
        sys.exit(f"PUT business error: {data.get('status')} {str(data)[:300]}")
    print(f"PUT ok: doc {doc_id}, body {len(body)} chars. 记得发布+验证（references/verify.md）")


if __name__ == "__main__":
    main()

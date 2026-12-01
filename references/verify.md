# 验证与缓存

主 SKILL.md「三条铁律」第 3 条的完整展开。写完/发布后的验证规范。

## 真值来源

- **`GET /api/docs/{id}?book_id=<库id>` 的 `content` 字段是不走缓存的真值来源**（lake 格式；内容在 `content`，`body` 为空）
- 发布导出 `/{space}/{repo}/{slug}/markdown` **有 CDN 缓存**：回读必须加时间戳参数绕缓存（`?plain=true&t=<毫秒时间戳>`），否则看到的是旧快照

## 发布接口

```
PUT /api/docs/{id}/publish
body: {"force": true, "notify": false, "cover": null, "ignoreGlobalMessage": true}
```

## 判断图片写入成败

- 图片卡在 lake 真值里的形态是 `<card type="inline" name="image" value="data:%7B%22src%22...">`（URL 编码 JSON）
- `ne-image` 类名只有**编辑器手插**的图才有，API 写入的图没有——判断成败要查 `name="image"` 卡片和 `&lt;img` 转义文本，**别用 `ne-image`**

## 判断内容重复

- **CONTENT_LEN 变大 ≠ 内容重复**：lake 标记（`<!doctype lake>` 头、原生表格、逐 span lake-id、图片卡 JSON）本身开销大
- 判断重复要看章节标题 `count == 1`

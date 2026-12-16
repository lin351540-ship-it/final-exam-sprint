# 按章并行制图与离线替代

1. 按章整理清单。给每个章节分配稳定的 `unit_id`，给每个 `chapters[].full_sections` 小节分配唯一的 `section_id`，记录概念、对象关系与两到四个短标签。识图题继续绑定真实课堂或教材原图的 `asset_id`。
2. 从会话工具清单确认可用的图片生成、文件保存和并行能力。只使用获准发送的概念提示。白底清晰黑线、少量红蓝、标签对应实体，逐图独立说明。宿主支持并行时按章每批 4–8 张并行发起，末批按剩余数量，不把几十张图串行排队。以小节 ID 关联结果，禁止按返回先后配图。仅重试失败项，已验收文件可复用。
3. 没有可用的生图工具、额度或可保存的返回值时，直接用本地文件工具写离线 SVG，按概念画因果关系、分类或剖面。禁止空白占位、整段文字截图或把示意图冒充原图。使用 UTF-8、标准 SVG 命名空间、`viewBox` 和明确尺寸，单图不超过 1 MiB。限基本形状、路径、分组、文本和直接绘图属性，不用脚本、样式表、外部资源或事件。示例为地层先后关系，实际图须与小节逐一对应。

~~~xml
<svg xmlns="http://www.w3.org/2000/svg" width="640" height="240" viewBox="0 0 640 240">
  <title>未倒转地层的上下关系</title>
  <rect x="20" y="20" width="360" height="100" fill="#eef3fa" stroke="#222"/>
  <rect x="20" y="120" width="360" height="100" fill="#ddd" stroke="#222"/>
  <g font-size="24" fill="#222">
    <text x="400" y="78">上层 · 后沉积</text>
    <text x="400" y="178">下层 · 先沉积</text>
  </g>
</svg>
~~~

4. 保存至 `<课程目录>/素材图库/`，逐张核对关系和标签。章内 `study_illustrations` 示例为 `{"section_id":"strata","file":"素材图库/strata.svg","title":"未倒转地层","caption":"由下到上沉积","memory_hook":"先下后上"}`，顶层登记还需 `chapter_id`。实际原生图片用对应 PNG、JPEG 或 WebP 相对路径。
5. 运行严格构建和 `check-coverage`，按 `coverage_report.illustration_coverage.missing_sections` 补图。核对实际网页的图文绑定，披露原生生成、历史复用、离线 SVG 各自数量。按本次 `files` 回传附件。

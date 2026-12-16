# 主流 AI 娘考据出处与双轨本地导入指南（Track 2 Research Catalog）

> **开源合规说明**：本仓库采用 **MIT License** 开源发布，而全网最受欢迎的 **ZipZipPipe（胖次狐）**《AI娘化》/《大AI和小AI们》三视图、社区衍生库及官方伴侣形象多采用 **CC BY-NC-SA 4.0（禁止商用 + 相同方式共享）**、**CC BY-NC** 或受**商业版权/商标保护**。
> 因此，本仓库**绝不直接打包未授权版权原图或非商用同人原图**，而是通过以下完整考据出处，支持用户在**个人非商用自用场景**下一键检索、下载并导入到本工具中。

---

## 一、如何一键导入你喜欢的 AI 娘（两条零门槛通道）

### 方式 A：网页端外观工坊一键导入（零命令行）
1. 打开生成的复习总册 HTML 页面，点击右上角 **`🎨 皮肤与桌宠`**。
2. 切换到 **`🐾 二次元桌宠宇宙`** 标签页。
3. 在 **「📋 全网热门 AI 娘考据导入清单」** 中找到想用的角色（如 **Claude 橘发向日葵娘**、**ChatGPT 白龙娘**、**Qwen 千问折扇大小姐** 等），点击卡片上的 **「选择本地图片并套用此角色」**。
4. 选中你本地保存的 PNG/JPG/WebP 立绘或透明图：系统会自动预填角色昵称、专属语录、联动皮肤与角色差异化音色，并在离线 Canvas 上完成透明抠底与 `256×256` WebP 压缩。

### 方式 B：CLI 批量切图打包（适合 `2×2` 四态三视图/拼图）
准备单张立绘或 `2×2` 四态拼图（`idle / study / cheer / celebrate`），在仓库根目录运行：
```bash
uv run --with pillow python scripts/pet_pack_builder.py path/to/sheet.png \
  --id my-claude-chan \
  --name "Claude 娘" \
  --category ai \
  --license "CC-BY-NC-SA-4.0" \
  --attribution "ZipZipPipe" \
  --source-type "cc-licensed" \
  --recommended-skin "claude-terracotta" \
  --audio-preset "saint-harp"
```
> 建议将个人非商用自用包保留在本地分支或 `.gitignore` 忽略目录中，勿推至商用公开 MIT 仓库。

---

## 二、全网 18 位热门 AI 娘权威出处清单

### 1. DeepSeek 娘 / 蓝色大肥鱼（鲸鱼女仆） {#deepseek}
- **视觉锚点**：海洋蓝渐变长发、钩状呆毛、鲸鳍耳、分叉蓝色鲸鱼尾、深蓝白荷叶边女仆装、白米饭与 Token 热梗。
- **权威出处**：
  - 原角色设定（上善无形）：https://space.bilibili.com/4456176
  - 二设女仆与故事线（ZipZipPipe）：https://www.bilibili.com/video/BV1tE9XBbErS/
  - 设定图归档：https://github.com/lmy414/ai-chan-sheets/tree/main/%E8%AE%BE%E5%AE%9A%E5%9B%BE/03_DeepSeek%E5%A8%98_%E9%B2%B8%E9%B1%BC%E5%A8%98
  - 社区收集：https://github.com/shuaizenge/ai-girls/tree/main/characters/deepseek ｜ https://aigengtu.com/refs
- **授权**：CC BY-NC-SA 4.0（严禁商用，需保留署名）。

### 2. ChatGPT 娘（银白龙娘） & OpenAI Dots {#gpt}
- **视觉锚点**：
  - **社区线（ZipZipPipe 白龙娘）**：银白长发、龙角、龙翼、长龙尾、白紫配色长裙（另有黑龙娘变体）。
  - **官方线（OpenAI Dots）**：DevDay 推出的多色球形小精灵（Iggy、Felipe、Todd 等，带眼镜/耳机/领结）。
- **权威出处**：
  - Pixiv 合集：https://www.pixiv.net/artworks/148186519
  - 设定图归档：https://github.com/lmy414/ai-chan-sheets/tree/main/%E8%AE%BE%E5%AE%9A%E5%9B%BE/02_GPT%E5%A8%98
  - 社区收集：https://github.com/shuaizenge/ai-girls/tree/main/characters/gpt
- **授权**：ZipZipPipe 白龙娘为 CC BY-NC-SA 4.0；OpenAI Dots 归 OpenAI 商标版权。

### 3. Claude 娘（橘发向日葵） {#claude}
- **视觉锚点**：亮橙/橘色长卷发、向日葵/菊花形发饰（配黑白条纹缎带）、米白/橙/黑三色长裙、精装书形挂包（另有印有 `CLAUDE` 的安全帽工程服变体）。
- **权威出处**：
  - Pixiv 原图：https://www.pixiv.net/artworks/148186519
  - 设定图归档：https://github.com/lmy414/ai-chan-sheets/tree/main/%E8%AE%BE%E5%AE%9A%E5%9B%BE/11_Claude%E5%A8%98_Anthropic
  - 社区收集：https://github.com/shuaizenge/ai-girls/tree/main/characters/claude
- **授权**：CC BY-NC-SA 4.0。

### 4. Gemini 娘（双子星猫耳） {#gemini}
- **视觉锚点**：紫蓝渐变长发、深蓝猫耳与猫尾、发包缀四角星（✦）、异色瞳、四色科技元素与藏青白层叠裙装。
- **权威出处**：
  - Pixiv 原图：https://www.pixiv.net/artworks/148186519
  - 设定图归档：https://github.com/lmy414/ai-chan-sheets/tree/main/%E8%AE%BE%E5%AE%9A%E5%9B%BE/10_Gemini%E5%A8%98
  - 社区收集：https://github.com/shuaizenge/ai-girls/tree/main/characters/gemini ｜ https://aigengtu.com/public/refs.json
- **授权**：CC BY-NC-SA 4.0。

### 5. Grok Ani（官方线） & Grok 娘（金发吸血鬼社区线） {#grok}
- **视觉锚点**：
  - **xAI 官方 Ani**：浅金双马尾、黑色蕾丝发箍、黑色哥特束胸短裙、Choker、网袜/长靴。
  - **ZipZipPipe 社区线**：奶油金双马尾、头顶小王冠、小蝙蝠翼、黑红金色藤蔓哥特裙、手持 X 形巨斧。
- **权威出处**：
  - 设定图归档：https://github.com/lmy414/ai-chan-sheets/tree/main/%E8%AE%BE%E5%AE%9A%E5%9B%BE/09_Grok%E5%A8%98_xAI
  - 社区收集：https://github.com/shuaizenge/ai-girls/tree/main/characters/grok
- **授权**：官方 Ani 归 xAI 商业版权；ZipZipPipe 版为 CC BY-NC-SA 4.0。

### 6. Qwen 千问娘（折扇江南大小姐） {#qwen}
- **视觉锚点**：矢车菊蓝紫长卷发编麻花辫、缀金星藏青圆帽配白花流苏、中式立领盘扣衣裙与回纹披肩、手持藏青折扇。
- **权威出处**：
  - 设定图归档：https://github.com/lmy414/ai-chan-sheets/tree/main/%E8%AE%BE%E5%AE%9A%E5%9B%BE/05_%E9%80%9A%E4%B9%89%E5%8D%83%E9%97%AE%E5%A8%98_Qwen
  - 社区收集：https://github.com/shuaizenge/ai-girls/tree/main/characters/qwen
- **授权**：CC BY-NC-SA 4.0（官方团队曾在 B 站《大小姐驾到〈千问GO〉！》互动认领二创）。

### 7. Kimi 娘（月牙星披肩） {#kimi}
- **视觉锚点**：银白/淡紫渐变长发、藏青蝴蝶结配金色月牙与星星、星点披肩配白衬衫、腰挂 `K` 字金属吊牌、深蓝星空非对称罩裙。
- **权威出处**：
  - 设定图归档：https://github.com/lmy414/ai-chan-sheets/tree/main/%E8%AE%BE%E5%AE%9A%E5%9B%BE/06_Kimi%E5%A8%98_Moonshot
  - 社区收集：https://github.com/shuaizenge/ai-girls/tree/main/characters/kimi
- **授权**：CC BY-NC-SA 4.0。

### 8. 智谱 GLM 娘（阔耳狐女仆） {#glm}
- **视觉锚点**：黑发发梢渐深蓝、巨大黑狐耳与白尖狐尾、黑白女仆装配蓝星缎带、头饰上推睡眠眼罩、`Z` 字吊牌与书本。
- **权威出处**：
  - 设定图归档：https://github.com/lmy414/ai-chan-sheets/tree/main/%E8%AE%BE%E5%AE%9A%E5%9B%BE/01_%E6%99%BA%E8%B0%B1GLM%E5%A8%98_%E9%98%94%E8%80%B3%E7%8B%90%E5%A8%98
  - 社区收集：https://github.com/shuaizenge/ai-girls/tree/main/characters/glm
- **授权**：CC BY-NC-SA 4.0。

### 9. 豆包 / Seed 娘 {#doubao}
- **视觉锚点**：豆包官方为温婉棕色短发女性头像；ZipZipPipe Seed 娘为紫蓝单马尾、蓝白科技装、`SEED` 工牌与怀抱豆包玩偶。
- **权威出处**：
  - 官方网站：https://www.doubao.com/
  - 社区收集：https://github.com/shuaizenge/ai-girls/tree/main/characters/seed ｜ https://github.com/shuaizenge/ai-girls/tree/main/characters/doubao
- **授权**：官方头像归字节跳动；Seed 娘为 CC BY-NC-SA 4.0。

### 10. 文心娘（蓝发轮椅古典少女） {#wenxin}
- **视觉锚点**：蓝色长发、蓝色立方体发夹、蓝白中式衣裙、轮椅静态古典美人设定。
- **权威出处**：
  - 设定图归档：https://github.com/lmy414/ai-chan-sheets
  - B站动态：https://www.bilibili.com/opus/1236803362705375305
- **授权**：CC BY-NC-SA 4.0。

### 11. MiniMax 海螺娘 {#minimax}
- **视觉锚点**：橙色短发、记者帽、场记板与海螺（`MINIMAX` 挎包）；另有 `@甶丶`「科幻导播」「章鱼风衣」变体。
- **权威出处**：
  - 设定图归档：https://github.com/lmy414/ai-chan-sheets/tree/main/%E8%AE%BE%E5%AE%9A%E5%9B%BE/08_MiniMax%E5%A8%98_%E6%B5%B7%E8%9E%BA%E5%AE%98%E6%96%B9
  - 社区收集：https://github.com/shuaizenge/ai-girls/tree/main/characters/minimax
- **授权**：CC BY-NC-SA 4.0。

### 12. 腾讯混元娘（太极算盘） {#hunyuan}
- **视觉锚点**：黑发、红围巾、黑白中式太极长袍、算盘与企鹅挂件。
- **权威出处**：https://github.com/shuaizenge/ai-girls/tree/main/characters/hunyuan
- **授权**：CC BY-NC-SA 4.0。

### 13. Mistral 娘（法棍猫猫骑士） {#mistral}
- **视觉锚点**：金橙至深红渐变长发、猫耳猫尾、羽饰红色宽檐礼帽、法棍面包长剑、像素 `M` 钥匙链。
- **权威出处**：
  - 设定图归档：https://github.com/lmy414/ai-chan-sheets/tree/main/%E8%AE%BE%E5%AE%9A%E5%9B%BE/18_Mistral%E5%A8%98_%E6%B3%95%E6%A3%8D%E7%8C%AB%E7%8C%AB
  - 社区收集：https://github.com/shuaizenge/ai-girls/tree/main/characters/mistral
- **授权**：待最终核实（参考 CC BY-NC-SA 4.0，禁止提交公库）。

### 14. Meta Llama / Muse 羊驼娘 {#llama}
- **视觉锚点**：白发/白蓝渐变发、羊驼耳、`∞` 无穷符号发夹、圆眼镜、蓝白外套与羊驼拖鞋/洞洞鞋。
- **权威出处**：
  - 设定图归档：https://github.com/lmy414/ai-chan-sheets/tree/main/%E8%AE%BE%E5%AE%9A%E5%9B%BE/19_Muse%E5%A8%98_Meta_AI
  - 社区收集：https://github.com/shuaizenge/ai-girls/tree/main/characters/llama
- **授权**：待最终核实（参考 CC BY-NC-SA 4.0，禁止提交公库）。

### 15. Microsoft Copilot Mico {#copilot}
- **视觉锚点**：微软官方 Copilot Voice 悬浮极光气泡精灵（含经典 Clippy 回形针彩蛋与学习辅导模式）。
- **权威出处**：https://www.windowscentral.com/ ｜ https://apnews.com/
- **授权**：Microsoft 官方商业版权。

### 16. Perplexity 娘（青绿检索学者） {#perplexity}
- **视觉锚点**：青绿检索学者风格与棱镜引证笔记夹（出自 ZipZipPipe 合照设定）。
- **权威出处**：ZipZipPipe 空间：https://space.bilibili.com/4168597 ｜ Pixiv：https://www.pixiv.net/artworks/150718881
- **授权**：CC BY-NC-SA 4.0。

### 17. 小米 MiMo 兔娘 {#mimo}
- **视觉锚点**：银白双马尾、橙黑机能外套、一黑一白袜、怀抱 `mi` 小兔（原作者 `@甶丶`）。
- **权威出处**：
  - B站原作动态：https://www.bilibili.com/opus/1242097128919007239
  - 社区收集：https://github.com/shuaizenge/ai-girls/tree/main/characters/mimo
- **授权**：CC BY-NC（需署名、严禁商用）。

### 18. Neuro-sama & Evil Neuro {#neurosama}
- **视觉锚点**：Neuro-sama V3（浅金长发 + 蓝黑蝴蝶结 + 学院制服，画师 Anny 绘制）；Evil Neuro（暗棕黑发 + 红瞳 + 紫发带 + 小恶魔暗黑开衫）。
- **权威出处**：https://virtualyoutuber.fandom.com/wiki/Neuro-sama ｜ https://en.wikipedia.org/wiki/Neuro-sama
- **授权**：Vedal / Anny 版权所有（严禁商用及未授权再分发）。

---

## 三、已内置的 MIT 矢量品牌徽标（Track 1）

仓库 `assets/ai-badges/` 已集成来自 **LobeHub `lobehub/lobe-icons`**（MIT License：https://github.com/lobehub/lobe-icons ）的 19 枚矢量 SVG 品牌徽标，用于界面导航与考据清单识别。

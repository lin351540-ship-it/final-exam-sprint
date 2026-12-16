"""Discipline detection and a bounded, offline theme bundle for one course."""

from base64 import b64encode
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path

from asset_packer import ASSETS, STUDIO_ART, convert, image_files, studio_images
import game_art_registry
import pet_registry
import skin_registry


def _palette(paper, ink, muted, accent, soft, line):
    return dict(bg=paper, paper=paper, surface=paper, ink=ink, muted=muted, accent=accent,
                soft=soft, accentSoft=soft, line=line)


def _theme(name, series, volume, words, dimensions, keywords, light, dark, story):
    return dict(name=name, enSeries=series, volTag=f"VOL. {volume:02}", verticalKeywords=words.split(),
                accords=dimensions.split(), keywords=keywords.split(), paletteLight=_palette(*light.split()),
                paletteDark=_palette(*dark.split()), story=story)


THEMES = {
    "earth": _theme("地学与自然", "EARTH CHRONICLES", 1, "岩层 矿物 地貌 深时", "物质 过程 时间",
                    "地学 地质 矿床 矿物 岩石 地层 地球 地理 地貌 地图 测绘 遥感 水文 大气 海洋 地震 油气 成矿 土壤 气候 地球物理 构造 古生物 第四纪 沉积 岩浆 变质 geology geography",
                    "#f6f4eb #253a33 #64736a #24614e #e0ebe2 #c8d4ca",
                    "#14241f #e3eee6 #a4b8ad #8bd2b1 #234438 #36564a",
                    "一条细脉穿过整片岩层。沿着它画下去，先后、温度和流体的去向，便在纸上成了一段可以追问的历史。"),
    "humanities": _theme("语文与文史哲", "INK & CHRONICLE", 2, "文本 时代 思想 叙事", "语境 细读 论证",
                         "语文 文学 古文 诗词 词学 散文 小说 历史 史学 中国史 世界史 哲学 思政 思想政治 马克思 马原 毛概 习概 思修 近代史 近现代史 党史 新闻 传播 伦理 考古 文化史 人文 教育学 心理学 社会史 literature history philosophy psychology",
                         "#faf4ef #402a2e #79646a #90364c #f4dfe4 #decbce",
                         "#261b20 #f5e5e9 #c1abb2 #eca2b3 #4b2835 #60404a",
                         "把同一句话放回两封不同年代的信里，语气就变了。读懂一段文字，常从认出它写给谁开始。"),
    "language": _theme("外语与语言", "LEXICON STUDIO", 3, "声音 词义 句法 对话", "听辨 理解 表达",
                       "英语 外语 翻译 语言学 日语 汉语 古代汉语 现代汉语 德语 俄语 西班牙语 法语 韩语 语法 口译 笔译 语音学 词汇学 雅思 托福 四级 六级 专四 专八 english linguistics translation",
                       "#f3f5fa #292f48 #626e85 #41599b #e1e8f6 #cdd4e1",
                       "#191f31 #e7ebfa #adb9d5 #a8bcff #2e395a #424e70",
                       "试着把一句话译给两个人听，一位是朋友，一位是陌生人。词典里的同一个词，会在停顿和称呼之间长出不同的意思。"),
    "stem": _theme("数理与逻辑", "PRISM & AXIOM", 4, "公理 变量 实验 推演", "假设 推导 验证",
                   "数学 高数 代数 线代 线性代数 几何 微积分 概率 统计 物理 化学 有机化学 无机化学 分析化学 物理化学 力学 理论力学 材料力学 流体力学 电磁 热力学 光学 微分 积分 函数 数论 方程 量子 实变 复变 运筹 calculus mathematics physics chemistry",
                   "#f2f5f6 #21383f #60747b #236177 #d8e9ef #c5d6dc",
                   "#142329 #e1eff4 #9cb7c1 #8dccdf #22424d #395763",
                   "把一条曲线放大，再放大，直到眼前的一小段近似直线。从这一小段的斜率出发，变化也能被写成一个数。"),
    "bio": _theme("生物与医学", "LIVING ARCHIVE", 5, "细胞 生长 循环 共生", "结构 功能 调节",
                  "生物 医学 临床 护理 解剖 免疫 生理 病理 药理 遗传 基因 细胞 分子生物 农林 农学 林学 生态 药学 内科学 外科学 妇产 儿科 中医 植物 动物 兽医 营养 诊断 生化 微生物 biology medicine ecology anatomy",
                  "#f5f6ee #2d3e28 #697661 #496b34 #e4ecd7 #d1dac6",
                  "#1c2719 #e7efda #acbda0 #b3d98d #33452a #465a40",
                  "一片叶子上的气孔开了，二氧化碳进入，水汽也随之散去。把镜头从细胞拉到森林，仍能看到这场取舍。"),
    "law_econ": _theme("法学与经管", "BALANCE & ORDER", 6, "规则 选择 制度 社会", "主体 约束 权衡",
                       "法学 法律 法理 民法 刑法 商法 宪法 诉讼 行政法 国际法 知识产权 经济 微观经济 宏观经济 计量经济 管理 管理学 组织行为 金融 社会学 会计 财务 财政 审计 市场营销 国际贸易 货币 证券 投资 商务 政治学 公共管理 economics finance law management sociology",
                       "#f6f3ed #393329 #776d60 #765c2a #eee5d3 #dcd2c0",
                       "#25221b #f4edde #bfb29e #ddc48f #473b27 #5d513b",
                       "两方在同一张合同上签字，看到的风险却不同。试着交换座位，再读一遍条款，权利和义务就有了具体的承担者。"),
    "cs_arch": _theme("计工与建筑", "SYSTEMS & FORM", 7, "结构 系统 算法 构造", "设计 实现 评价",
                      "计算机 软件 人工智能 电子 工程 建筑 操作系统 数据结构 程序设计 编程 算法 数据库 编译原理 计算机网络 计组 机器学习 深度学习 电路 模电 数电 信号与系统 电气 通信 网络 自动控制 土木 机械 数字逻辑 数据科学 python java c++ computer architecture",
                      "#f4f4f8 #303145 #696b80 #514e94 #e7e5f5 #d1d1e3",
                      "#1d1e2b #ebebf8 #afaec8 #b5aff4 #353352 #4c4b69",
                      "在纸上画一座桥，先标出每个连接处。写程序时也可以这样，问清楚每个接口接收什么、交出什么、失效时谁来接手。"),
    "editorial": _theme("艺术与通识", "CURATED EDITION", 8, "形式 留白 观察 创作", "感知 联想 表达",
                        "艺术 设计 绘画 美术 音乐 舞蹈 影视 戏剧 摄影 美学 视觉 通识 素描 影像 广告 工业设计 design",
                        "#f8f5f0 #342f31 #746b6d #804567 #f0e2eb #dbcfd6",
                        "#241f24 #f3e9ef #bfaeba #dfa5ca #452f40 #5d4556",
                        "把画框向左挪一点，原来站在边缘的人就成了主角。学习一种新的看法，有时只需把熟悉的材料重新排一次。"),
}
for _id, _metadata in THEMES.items():
    _metadata["id"] = _id

# Original English renderings of classical Chinese lines.
_LINES = (
    ("千里之行，始于足下。", "A thousand miles begin under your feet.", "《道德经》"),
    ("温故而知新，可以为师矣。", "Revisit the familiar and discover the new, and you can teach.", "《论语》"),
    ("知之为知之，不知为不知，是知也。", "Wisdom is knowing what you know and what you do not.", "《论语》"),
    ("不积跬步，无以至千里。", "Without gathering small steps, no one travels far.", "荀子《劝学》"),
    ("纸上得来终觉浅，绝知此事要躬行。", "Pages take you only so far. To know a thing fully, try it yourself.", "陆游"),
    ("问渠那得清如许？为有源头活水来。", "Why is the pond so clear? Fresh water keeps flowing from its source.", "朱熹"),
    ("欲穷千里目，更上一层楼。", "To see a thousand miles farther, climb one more floor.", "王之涣"),
    ("山重水复疑无路，柳暗花明又一村。", "Beyond the last bend, in willow shade and blossom, a village appears.", "陆游"),
    ("行到水穷处，坐看云起时。", "I walk to the end of the stream and sit to watch clouds rise.", "王维"),
    ("博观而约取，厚积而薄发。", "Read widely, choose carefully. Gather deeply, speak sparingly.", "苏轼"),
    ("长风破浪会有时，直挂云帆济沧海。", "The wind will come. I will raise my sail and cross the sea.", "李白"),
    ("会当凌绝顶，一览众山小。", "One day I will stand at the summit and see all the hills below.", "杜甫"),
)
_BACKDROPS = {
    "valley": ("草谷", "calm"), "mist": ("山雾", "depth"), "dusk": ("暮光", "twilight"),
    "forest": ("林间", "forest"), "lamp": ("灯下", "sprint"), "library": ("书馆", "dawn"),
    "sea": ("海面", "dawn"), "snow": ("初雪", "sprint"),
}
_PRIMARY = dict(earth="sea", humanities="library", language="dusk", stem="snow",
                bio="forest", law_econ="library", cs_arch="lamp", editorial="dusk")


def _text(values):
    if isinstance(values, str):
        return values.casefold()
    if isinstance(values, dict):
        return " ".join(_text(values.get(k)) for k in ("title", "heading", "topic", "keywords"))
    if isinstance(values, (tuple, list, set)):
        return " ".join(map(_text, values))
    return ""


def detect_discipline(course_title, chapters=(), keywords=(), *, with_themes=False, assets=ASSETS):
    """Prefer an explicit course name, then keywords and chapter titles. Ties use registry order."""
    title, hints, outline = map(_text, (course_title, keywords, chapters))

    def score(key):
        words = THEMES[key]["keywords"]
        return (max((len(w) for w in words if w in title), default=0),
                sum(len(w) for w in words if w in title),
                sum(len(w) * (2 * (w in hints) + (w in outline)) for w in words))

    best = max(THEMES, key=score)
    discipline = best if any(score(best)) else "editorial"
    return (discipline, _themes(Path(assets))) if with_themes else discipline


def _json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def _themes(assets):
    stories = _json(assets / "discipline_stories.json") or {}
    if isinstance(stories, dict):
        stories = stories.get("stories", stories)
    if isinstance(stories, list):
        stories = {row.get("id") or row.get("discipline"): row.get("story", row)
                   for row in stories if isinstance(row, dict)}
    result = {}
    for key, theme in THEMES.items():
        row = stories.get(key) if isinstance(stories, dict) else None
        entry = dict(theme)
        if isinstance(row, dict):
            for field in ("name", "enSeries", "volTag", "subtitle", "milestoneToast"):
                if row.get(field):
                    entry[field] = row[field]
            for field, target, length in (("verticalKeywords", "verticalKeywords", 4), ("accordLabels", "accords", 3)):
                values = row.get(field)
                if isinstance(values, list) and len(values) == length and all(isinstance(v, str) for v in values):
                    entry[target] = values
            row = row.get("storyLead") or row.get("story")
        if isinstance(row, str) and row.strip():
            entry["story"] = row.strip()
        entry.update(storyLead=entry["story"], accordLabels=entry["accords"], swatch=entry["paletteLight"]["accent"])
        result[key] = entry
    return result


def _quotes(assets):
    rows = _json(assets / "quotes.json")
    if isinstance(rows, dict):
        rows = rows.get("quotes", rows.get("items"))
    if isinstance(rows, list):
        quotes = [row for row in rows if isinstance(row, dict)
                  and all(isinstance(row.get(k), str) and row[k].strip() for k in ("id", "zh", "en", "author"))]
        if quotes:
            return quotes
    names, quotes = list(_BACKDROPS), []
    for i, (zh, en, author) in enumerate(_LINES, 1):
        name = names[(i - 1) % len(names)]
        quotes.append(dict(id=f"classic-{i:02}", zh=zh, en=en, author=author, disciplines=["all"],
                           mood=_BACKDROPS[name][1], backdropHint="quote_" + name))
    return quotes


def _catalog(roots):
    covers, quotes = {}, {}
    for root in roots:
        for path in image_files(root):
            stem = path.stem.casefold()
            is_cover = stem.startswith("cover_") or "covers" in path.relative_to(root).parts[:-1]
            name = stem.removeprefix("cover_" if is_cover else "quote_")
            if name:
                (covers if is_cover else quotes).setdefault(name, []).append(path)
    return covers, quotes


_URI_CACHE = {}


def _uri(paths, *, cover=False):
    for path in paths:
        try:
            st = path.stat()
            cache_key = (str(path), st.st_mtime_ns, st.st_size, cover)
            if cache_key in _URI_CACHE:
                return _URI_CACHE[cache_key]
            if path.suffix.lower() == ".webp":
                raw = path.read_bytes()
                if (len(raw) < 20 or raw[:4] != b"RIFF" or raw[8:12] != b"WEBP"
                        or int.from_bytes(raw[4:8], "little") + 8 != len(raw)):
                    continue
            else:
                raw = convert(path, cover)
            encoded = "data:image/webp;base64," + b64encode(raw).decode("ascii")
            _URI_CACHE[cache_key] = encoded
            return encoded
        except (OSError, ImportError, ValueError, SyntaxError):
            continue
    return ""


def _studio_art(assets, directory):
    result = {}
    for path, raw in studio_images(assets, directory):
        fmt = path.suffix.lower()[1:]
        if path.stem not in result or (fmt == "webp" and result[path.stem].startswith("data:image/png;")):
            result[path.stem] = f"data:image/{fmt};base64," + b64encode(raw).decode("ascii")
    return result


def build_theme_bundle(course_title, chapters=(), keywords=(), *, assets=ASSETS, extension_dir=None):
    assets = Path(assets)
    key, themes = detect_discipline(course_title, chapters, keywords, with_themes=True, assets=assets)
    extension = extension_dir or os.environ.get("QIMO_THEME_DIR")
    roots = ([Path(extension)] if extension else []) + [assets / "themes"]
    covers, quotes = _catalog(roots)
    seed = _text(course_title)

    def rank(name):
        # A stable selection across rebuilds, including new variants and unlabelled art.
        return sha256((seed + "\0" + name).encode()).digest()

    def associated(name):
        return name == key or name.startswith(key + "_")

    cover_names = sorted(filter(associated, covers), key=rank)
    cover = _uri((path for name in cover_names for path in covers[name]), cover=True)
    matched = sorted(filter(associated, quotes), key=rank)
    preferred = matched[:1] or [_PRIMARY[key]]
    extras = sorted(set(quotes) - set(_BACKDROPS), key=rank)
    order = dict.fromkeys([*preferred, "valley", "mist", *extras, _PRIMARY[key], *sorted(quotes, key=rank)])
    backdrops = []
    # Retain the named classics, then favour a new mood over a second similar backdrop.
    selected = list(order)[:3]
    moods = {_BACKDROPS.get(name, ("", name))[1] for name in selected if name in quotes}
    def priority(name):
        if name not in _BACKDROPS:
            return 0  # New local artwork should be eligible immediately.
        mood = _BACKDROPS[name][1]
        if mood in moods:
            return 3
        return 1 if mood in {"sprint", "dawn", "depth", "calm"} else 2

    rest = sorted(list(order)[3:], key=priority)
    for name in selected + rest:
        uri = _uri(quotes.get(name, ()))
        if not uri or any(row["dataUri"] == uri for row in backdrops):
            continue
        label, mood = _BACKDROPS.get(name, (name.replace("_", " "), name))
        backdrops.append(dict(id="quote_" + name, label=label, mood=mood, dataUri=uri))
        if len(backdrops) == 4:
            break
    studio_bundles = {k: _studio_art(assets, directory) for k, directory in STUDIO_ART.items()}
    pets = pet_registry.build_client_pet_bundle(assets)
    skins = skin_registry.load_client_skins(assets)
    extra_assets = {}
    extra_assets["gameArt"] = game_art_registry.build_game_art_bundle(assets)
    build_ai_badges = getattr(pet_registry, "build_ai_badges", None)
    if callable(build_ai_badges):
        extra_assets["aiBadges"] = build_ai_badges(assets)
    load_import_catalog = getattr(pet_registry, "load_import_catalog", None)
    if callable(load_import_catalog):
        extra_assets["importCatalog"] = load_import_catalog(assets)
    if pets and isinstance(studio_bundles.get("studioArt"), dict):
        default_sprites = pets[0].get("sprites") or {}
        for pose in ("idle", "study", "cheer", "celebrate"):
            if default_sprites.get(pose):
                studio_bundles["studioArt"][f"pet_{pose}"] = default_sprites[pose]
    return dict(detectedDiscipline=key, themes=themes, coverDataUri=cover,
                quoteBackdrops=backdrops, quotes=_quotes(assets),
                skins=skins, pets=pets,
                **extra_assets, **studio_bundles)

"""Task-oriented visual guide with real offline WebP screenshots (v7.0 Universal Pluggable Skins, Pets & Native Mobile App mode)."""

from html import escape
import json
from pathlib import Path

ASSETS_PATH = Path(__file__).resolve().parent / "guide_assets.json"

SECTIONS = [
    (
        "01",
        "撕纸融卡首页 × 渐变皮肤 × 伴学桌宠",
        "shot_overview",
        "电脑端首页实景：日夜双版撕纸破壁融卡横幅、16+1 套液态玻璃渐变皮肤、超大号时间看板与右下角 10 组可切换二次元伴学桌宠（点击查看大图）",
        [
            "电脑端首页顶部采用日夜双版无缝「撕纸破壁融卡」横幅，点顶栏「🎨 皮肤与桌宠」可一键切换 16 套二次元/AI 宇宙/极简书房液态玻璃渐变皮肤（均支持日夜双模式），右侧配备超大号实时时钟与考前倒计时看板。",
            "右下角 128px 可拖拽二次元伴学桌宠内置 10 组原创角色（星光、红绒大小姐、深海大肥鱼、琥珀手稿姬、青芒智核、星辉双子、麻薯猫、番茄骑士、猫头鹰教授、柴犬火箭），支持点击互动、全屏拖拽、换宠换光环与四项护考任务清单。",
        ],
        [("overview", "回到首页"), ("study", "进入学习")],
    ),
    (
        "02",
        "手机端专属：撕纸开屏与 5-Tab 首页",
        "shot_crash",
        "手机端实景：本课专属撕纸渐变入场动画、首页居左 5-Tab 液态玻璃底栏、顶栏一键暗夜模式与重点滑卡记背（点击查看大图）",
        [
            "手机端（含自带精装图标与零白屏启动主题的 Android APK）打开即播本课专属日/夜撕纸电影入场动画与超大流光渐变字（支持右上角跳过，或在底部「📚 全部 → ✨ 重播入场动画」随时回看）；顶栏显式提供一键暗夜切换并联动状态栏，整页四重锁死横向防滑走。",
            "底部 5-Tab 液态玻璃导航栏最左侧为「🏠 首页」（精修撕纸融卡与横排倒计时），向右依次为「🔥 重点」（老师必考左右滑卡记背）、「🎮 工坊」（6 大全章节玩法）、「📝 刷题」与「📚 全部」。",
        ],
        [("overview", "查看首页"), ("mfocus", "体验重点记背")],
    ),
    (
        "03",
        "创意工坊 6 玩法 × 番茄书房",
        "shot_tarot",
        "创意工坊实景：顶部全章节覆盖驾驶舱、考场 Boss 3A 刀光战、极速填词、学运塔罗、配对、火漆手账与黄铜扭蛋（点击查看大图）",
        [
            "「创意工坊」顶部可一键切换全书轮巡、仅高频必考或单章专项，并实时点亮各章覆盖率；内置 6 大玩法：3A 金光塔罗抽查、考场 Boss 攻防战（金光刀斩与胜利金箔雨）、关键词极速填词台、概念配对 Combo、9 枚火漆手账（1080×1920 PNG）与黄铜急救扭蛋。",
            "顶栏「番茄时钟」内置 4 态小人 + 微缩书房摆件养成 + 4 轨纯离线白噪音混音；闪卡/大题旁可点「🎤 讲给小番茄听」费曼口述；顶栏「演草纸」随时唤出透视手写板。",
        ],
        [("tarot", "打开创意工坊")],
    ),
    (
        "04",
        "划词问 AI 与考前遮挡回背",
        "shot_reading",
        "精读实景：正文拖选浮现黑色星标「✦ 问 AI」灵动岛与荧光笔工具（点击查看大图）",
        [
            "正文拖选任意一句话即浮现黑底星标「✦ 问 AI」灵动岛与「荧光笔」：点「✦ 问 AI」带出处直入伴学抽屉；点荧光笔可四色高亮、加下划线、写批注或右键清除。",
            "「考前要点」默认遮住答案先回想再揭晓；「考前自测」支持液态玻璃防误触滑动交卷，错题自动归入错题本并同步给伴学桌宠任务清单。",
        ],
        [("cram", "考前要点"), ("quiz", "考前自测")],
    ),
    (
        "05",
        "零启动器覆盖与 Word 双册",
        "shot_export",
        "导出与保存实景：无需任何启动器原地自动覆盖 HTML，以及高校标准试卷 Word 导出（点击查看大图）",
        [
            "彻底取消外部启动器！电脑桌面浏览器首次点顶栏「开启自动覆盖」选中当前总册 HTML 一次，后续刷题、记背、打 Boss、换皮肤均静默覆盖原文件（手机端由 APK 本机自动持久化）。",
            "「导出打印」一键导出标准中国高校期末试卷 Word（习题版纯空白留作答、答案版同版式附黑题/红答/蓝解析与原图）、中式讲义 Word、PDF、PPTX 与 Markdown。",
        ],
        [("save", "保存与备份"), ("export", "导出打印")],
    ),
    (
        "06",
        "每日一签：离线双语画报",
        "shot_quote",
        "每日一签实景：首页克制收束于单行入口，展开切换 112 条双语金句并离线导出 1080×1440 海报 PNG（点击查看大图）",
        [
            "首页下方以极简单行「✦ 每日一签」克制呈现，不抢占学习视野；按需点「展开画报」即可按 4 类氛围切换 112 条双语金句并收藏。",
            "点击「导出海报 PNG」将在本机离线 Canvas 直接绘制 1080×1440 电影感画报保存，全程无需联网。",
        ],
        [("overview", "去首页体验每日一签")],
    ),
]


def _load_shots():
    if not ASSETS_PATH.is_file():
        return {}
    try:
        data = json.loads(ASSETS_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("guideScreenshots"), dict):
            return data["guideScreenshots"]
        if isinstance(data, dict):
            return {k: v for k, v in data.items() if isinstance(v, str) and v.startswith("data:image/")}
    except Exception:
        pass
    return {}


def render():
    shots = _load_shots()
    parts = ['<template id="guide-template"><div class="guide-grid">']
    for step_no, heading, shot_key, shot_caption, paragraphs, links in SECTIONS:
        parts.append(
            '<section class="guide-card panel">'
            f'<h2><span class="guide-step-num">{escape(step_no)}</span>{escape(heading)}</h2>'
        )
        data_uri = shots.get(shot_key, "")
        if data_uri:
            parts.append(
                '<button type="button" class="guide-shot-btn" aria-label="放大查看截图">'
                f'<img src="{escape(data_uri)}" alt="{escape(shot_caption)}">'
                f'<span class="guide-shot-cap">{escape(shot_caption)}</span>'
                "</button>"
            )
        parts.extend("<p>" + escape(line) + "</p>" for line in paragraphs)
        if links:
            parts.append('<div class="row">')
            parts.extend(
                f'<button type="button" data-guide-page="{page}">{escape(title)}</button>'
                for page, title in links
            )
            parts.append("</div>")
        parts.append("</section>")
    parts.append("</div></template>")
    return "".join(parts)

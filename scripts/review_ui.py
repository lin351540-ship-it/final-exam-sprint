"""Shared offline study page theme and exam-evidence presentation."""

from html import escape
import json
import re
from urllib.parse import quote


PRODUCT = "期末复习官（期末突击官）"
SNAPSHOT = "books-content.json"
FULL_BOOK = "期末满分复习资料.html"
NO_EXAMS = "还没导入历年真题哦，把往年卷子放进来，就能自动标出哪章分高、哪章可以跳过。"
TIERS = {
    "core": "核心必考", "important": "重要高频", "new_2024": "新增考点",
    "low": "低频了解", "never": "往年 0 分",
}
ANCHOR = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")


CSS = """
:root{color-scheme:light;--bg:#F5F5F7;--surface:#FFFFFF;--surface-2:#EFEFF2;--ink:#1D1D1F;
--muted:#6E6E73;--line:rgba(29,29,31,.09);--accent:#1D1D1F;--accent-ink:#FFFFFF;--brand:#0071E3;
--danger:#B91C1C;--danger-bg:#FEF2F2;--warn:#92400E;--warn-bg:#FFFBEB;
--ok:#047857;--ok-bg:#ECFDF5;--info:#1D4ED8;--info-bg:#EFF6FF;
--radius:16px;--inner:10px;--shadow:0 9px 30px rgba(29,29,31,.12);
--glass:color-mix(in srgb,var(--surface) 76%,transparent);--highlight:rgba(255,255,255,.45);
--soft:var(--surface-2);--white:var(--surface);--mid:var(--muted)}
:root[data-theme=dark]{color-scheme:dark;--bg:#111113;--surface:#1C1C1E;--surface-2:#2C2C2E;
--ink:#F5F5F7;--muted:#A1A1A6;--line:rgba(255,255,255,.10);--accent:#F5F5F7;--accent-ink:#111113;
--brand:#2997FF;--danger:#FCA5A5;--danger-bg:#352426;--warn:#FCD38A;--warn-bg:#31291E;
--ok:#8ED2AA;--ok-bg:#24302B;--info:#AFC7FC;--info-bg:#252B37;--highlight:rgba(255,255,255,.08);
--shadow:0 9px 30px rgba(0,0,0,.4)}
*{box-sizing:border-box}html,body{margin:0;max-width:100%;overflow-x:hidden}
@supports(overflow:clip){html,body{overflow-x:clip}}
body{background:var(--bg);color:var(--ink);font:15.5px/1.7 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei UI",system-ui,sans-serif;
overflow-wrap:anywhere;-webkit-text-size-adjust:100%;-webkit-font-smoothing:antialiased;font-variant-numeric:tabular-nums}
header>*,main>*,nav>*,section>*,article>*,.toolbar>*,.row>*,.controls>*,.metrics>*{min-width:0}
[hidden]{display:none!important}a{color:var(--brand)}button,select,input,textarea{font:inherit;color:inherit}
button,select{border:1px solid var(--line);border-radius:var(--inner);background:var(--surface);
min-height:36px;padding:5px 11px;cursor:pointer;white-space:nowrap;transition:background-color .15s,border-color .15s,box-shadow .15s,transform .12s}
button:hover{border-color:var(--muted)}button:active{transform:translateY(0.5px)}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
input,textarea{min-width:0;max-width:100%;border:1px solid var(--line);border-radius:var(--inner);background:var(--surface);padding:8px 10px}
input:focus,textarea:focus,select:focus{border-color:var(--brand)}
button.primary,[data-primary]{color:var(--accent-ink);background:var(--accent);border-color:var(--accent);font-weight:600}
:focus-visible{outline:2px solid var(--brand);outline-offset:2px}
h1{font-size:23px;line-height:1.24;font-weight:650;letter-spacing:-.02em}
h2{font-size:18px;font-weight:600}
p,li{white-space:pre-wrap}small{font-size:13px;color:var(--muted)}img{max-width:100%;height:auto}
pre,.formula{max-width:100%;overflow-x:auto}
.table-wrap{width:100%;max-width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch}
.tier,.countdown{display:inline-flex;align-items:center;gap:4px;padding:2px 9px;max-width:100%;border-radius:999px;font-size:13px;
line-height:1.5;font-weight:600;font-variant-numeric:tabular-nums;vertical-align:middle;white-space:nowrap}
.countdown,.tier-core{background:var(--danger-bg);color:var(--danger)}
.tier-important{background:var(--warn-bg);color:var(--warn)}
.tier-new_2024{background:var(--info-bg);color:var(--info)}
.tier-low,.tier-never{background:var(--surface-2);color:var(--muted);border:1px dashed var(--line)}
.pruned-chapter{margin:12px 0;border:1px dashed var(--line);border-radius:var(--radius);background:var(--surface)}
.pruned-chapter>summary{padding:11px 14px;cursor:pointer;color:var(--muted);font-size:13px}
.pruned-chapter>[data-chapter-content]{margin:0;padding:0 14px 14px}
:root[data-embed="1"] [data-standalone]{display:none!important}
::-webkit-scrollbar{width:6px;height:6px}
::-webkit-scrollbar-track{background:transparent}
::-webkit-scrollbar-thumb{background:color-mix(in srgb,var(--muted) 32%,transparent);border-radius:999px}
::-webkit-scrollbar-thumb:hover{background:color-mix(in srgb,var(--muted) 54%,transparent)}
"""


THEME_JS = r"""
const qimoParams=new URLSearchParams(location.search);
const qimoEmbed=qimoParams.get('embed')==='1';
if(qimoEmbed)document.documentElement.dataset.embed='1';
function readSetting(key,fallback){try{return JSON.parse(localStorage.getItem(key))??fallback}catch{return fallback}}
function saveSetting(key,value){try{localStorage.setItem(key,JSON.stringify(value))}catch{}}
function theme(key,onChange){
 const button=document.getElementById('theme');
 function paint(value){
  const dark=value==='dark';document.documentElement.dataset.theme=dark?'dark':'light';
  if(button){const iconOnly='icon' in button.dataset;button.textContent=iconOnly?(dark?'☀':'☾'):(dark?'☀ 日间模式':'☾ 黑夜模式');
  button.setAttribute('aria-label',dark?'切换日间模式':'切换黑夜模式')}
  if(onChange)onChange(dark?'dark':'light')
 }
 const initial=qimoEmbed?qimoParams.get('theme'):null;
 paint(initial==='dark'||initial==='light'?initial:readSetting(key,false)?'dark':'light');
 if(button)button.addEventListener('click',()=>{
  const dark=document.documentElement.dataset.theme!=='dark';saveSetting(key,dark);paint(dark?'dark':'light')
 });
 window.addEventListener('message',event=>{
  if(!qimoEmbed||parent===window||event.source!==parent||event.origin!==location.origin)return;
  const data=event.data;
  if(data?.type==='qimo:theme'&&['light','dark'].includes(data.theme))paint(data.theme);
  if(data?.type==='qimo:anchor'&&typeof data.anchor==='string'){
   const anchor=document.getElementById(data.anchor);
   if(anchor){
    const chapter=anchor.querySelector('details.pruned-chapter');if(chapter)chapter.open=true;
    for(let node=anchor;node;node=node.parentElement){if(node.tagName==='DETAILS')node.open=true}
    anchor.scrollIntoView({block:'start'})
   }
  }
 });
}
"""


def countdown(state, *, standalone=False):
    attr = " data-standalone" if standalone else ""
    return (f'<span class="countdown"{attr}>离考试还有 {state["days_left"]} 天，先收起低频章节</span>'
            if state.get("pruning_active") else "")


def tier_badge(row):
    tier = row.get("tier")
    if tier not in TIERS:
        return ""
    mark = escape(str(row.get("score_range") or ""))
    return f'<span class="tier tier-{tier}">{TIERS[tier]}{f" {mark}" if mark and tier != "never" else ""}</span>'


def prune(content, tier, state):
    if not state.get("pruning_active") or tier not in ("never", "low"):
        return content
    return (f'<details class="pruned-chapter"><summary>这章往年几乎不考，考前先收起来了'
            '（点这里随时展开）</summary>'
            f'<div data-chapter-content>{content}</div></details>')


def exam_matrix(data):
    stats = data.get("exam_stats")
    rows = stats.get("chapter_matrix") if isinstance(stats, dict) else []
    return {str(row["chapter"]): row for row in (rows or []) if isinstance(row, dict) and row.get("chapter")}


def snapshot(root):
    path = root / SNAPSHOT
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError):
        return {}
    return data if isinstance(data, dict) else {}


def chapter_ids(data):
    used = {"exam-matrix", "cross-links"}
    for number, row in enumerate(data.get("chapters") or [], 1):
        if not isinstance(row, dict):
            continue
        candidate = str(row.get("id") or "")
        anchor = candidate if ANCHOR.fullmatch(candidate) else f"section-{number}"
        while anchor in used:
            anchor += "-chapter"
        used.add(anchor)
        yield row, anchor


def chapter_links(data, units):
    matrix = exam_matrix(data)
    ids = list(chapter_ids(data))
    result = {}
    for unit in units:
        # Source IDs take precedence over the display title; legacy books can
        # still be matched by their unique chapter heading.
        entry = next(((row, anchor) for row, anchor in ids
                      if unit["id"] in (anchor, row.get("unit_id"))), None)
        if entry is None:
            same_title = [(row, anchor) for row, anchor in ids if row.get("title") == unit["topic"]]
            entry = same_title[0] if len(same_title) == 1 else None
        if entry:
            row, anchor = entry
            result[unit["id"]] = (anchor, matrix.get(anchor) or matrix.get(unit["id"], {}))
        else:
            result[unit["id"]] = (unit["id"], matrix.get(unit["id"], {}))
    return result


def book_link(anchor):
    # Both standalone atlas HTML files are directly under the course 导读.
    return (f'<a class="book-link" data-book-anchor="{escape(anchor, quote=True)}" '
            f'href="复习套书/{FULL_BOOK}#{quote(anchor)}">直达复习书精讲 →</a>')

"""Render the offline recitation list and touch-friendly flashcard quiz."""

from pathlib import Path

import source_refs

from render_books import (BASE_CSS, LIGHTBOX, LIGHTBOX_JS, THEME_JS, bullets, course_content, esc,
                          items, json_template, load_input, map_image, page_html, paragraphs, pictures, text)
from student_materials import ORIGINS
from review_ui import PRODUCT


FILENAME = "考前冲刺记背卡.html"
CATEGORIES = {"diagram": "读图题", "short": "简答题", "term": "名词解释",
              "flex": "灵活题型", "cheat": "差异急救表"}

CSS = """
header{position:sticky;top:0;z-index:3;background:var(--glass);backdrop-filter:saturate(180%) blur(20px);
-webkit-backdrop-filter:saturate(180%) blur(20px);box-shadow:inset 0 1px 0 var(--highlight);border-bottom:1px solid var(--line)}
.bar,main{max-width:860px;margin:auto;padding:0 14px}
.header-row{display:flex;align-items:center;gap:8px;height:46px;min-width:0}
.brand{flex:1;min-width:0}h1{font-size:22px;font-weight:650;letter-spacing:-.02em;margin:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.header-row button{flex-shrink:0;min-height:40px;padding:4px 10px;font-size:13px}#theme{width:40px;height:40px;padding:0;display:inline-flex;align-items:center;justify-content:center}
.header-stats{flex-shrink:0;white-space:nowrap;color:var(--muted);font-size:13px;font-variant-numeric:tabular-nums}
#stars::before{content:"  ";white-space:pre}progress{display:block;width:100%;height:3px;
border:0;border-radius:0;accent-color:var(--accent)}progress::-webkit-progress-bar{background:var(--surface-2)}
progress::-webkit-progress-value{background:var(--accent)}
:root[data-embed="1"] .header-row{height:39px}:root[data-embed="1"] .header-stats{flex:1}
h2{font-size:18px;font-weight:700;line-height:1.38;margin:8px 0}h3{font-size:15.5px;font-weight:650;margin:8px 0 4px}
.controls,.categories{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.filters-strip,.categories{flex-wrap:nowrap;overflow-x:auto;overflow-y:hidden;scrollbar-width:none;
padding:5px 0;overscroll-behavior-x:contain;scroll-behavior:smooth}.filters-strip>* ,.categories>*{flex:0 0 auto;white-space:nowrap}
.categories button{border-radius:999px;font-size:13px;min-height:40px;padding:3px 11px}
.filters-strip button{border-radius:999px;font-size:13px;min-height:40px;padding:2px 10px;background:transparent;color:var(--muted)}
.filters-strip button[aria-pressed=true]{background:var(--surface-2);color:var(--ink);border-color:var(--ink);font-weight:650}
.search-tools{display:flex;align-items:center;gap:6px;padding:6px 0 4px;min-width:0}
input[type=search]{flex:1;min-width:0;height:40px}.tools{position:relative;flex-shrink:0}
.tools summary{min-height:40px;list-style:none;border:1px solid var(--line);border-radius:8px;padding:5px 10px;background:var(--surface);font-size:13px}
.tools summary::-webkit-details-marker{display:none}.tools-popover{position:absolute;right:0;top:calc(100% + 5px);
z-index:4;display:grid;grid-template-columns:1fr;gap:5px;width:148px;padding:6px;background:var(--surface);
border:1px solid var(--line);border-radius:var(--radius);box-shadow:var(--shadow)}
.categories button[aria-pressed=true],button.primary{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
article{margin:12px 0;padding:16px;border:1px solid var(--line);border-radius:var(--radius);background:var(--surface)}
.meta,.card-source{font-size:13px;color:var(--muted)}.card-source{border-top:1px solid var(--line);padding-top:9px;margin-top:12px}
.hook,.diff{background:var(--surface-2);margin:10px 0;padding:10px 12px;border-left:3px solid var(--accent);border-radius:10px}
.diff{border-color:var(--warn);background:var(--warn-bg)}.answer-section{border-top:1px solid var(--line);padding:10px 0}
.mask .hook{visibility:hidden}summary{cursor:pointer;padding:4px 0}
.card-actions{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;margin-top:12px}
.card-actions button{width:100%;font-size:13px;min-height:40px}
.card-actions button[aria-pressed=true]{background:var(--surface-2);color:var(--ink);border-color:var(--ink);font-weight:650}
.quiz-controls{justify-content:center}.counter{min-width:55px;text-align:center;font-variant-numeric:tabular-nums}
#quiz-card{touch-action:pan-y;min-height:200px}.quiz-navigation{display:grid;grid-template-columns:1fr auto 1fr;gap:8px;margin-top:10px}
.quiz-navigation span{font-size:13px;color:var(--muted);align-self:center}#quiz-card .front-image img{max-height:230px}
@media(max-width:430px){.bar,main{padding-inline:12px}.header-row{gap:6px}
h1{font-size:18px}article{padding:15px}.header-row .header-stats{font-size:13px}}
"""

BODY = """
<header><div class="bar"><div class="header-row"><div class="brand" data-standalone><h1>__TITLE__</h1></div>
<div class="header-stats"><span id="status" aria-live="polite"></span><span id="stars"></span></div>
<button type="button" id="mode" class="primary">⚡ 自测一下</button>
<button type="button" id="theme" data-icon data-standalone aria-label="切换黑夜模式">☾</button></div></div>
<progress id="progress" value="0" max="1" aria-label="闪卡掌握进度"></progress></header>
<main>
<small class="subtitle" data-standalone>__SUB__</small>
<nav aria-label="题型" class="controls categories" id="categories"></nav>
<div id="filters" class="controls filters-strip">
<button data-filter="all" type="button">全部</button><button data-filter="star" type="button">★ 标星</button>
<button data-filter="unmastered" type="button">还没熟</button><button data-filter="priority" type="button">△ 重点/差异</button></div>
<div class="search-tools"><input id="search" type="search" placeholder="搜题干、答案、出处…" aria-label="搜索卡片">
<button id="clear" type="button">清空</button><details class="tools"><summary>⚙ 工具</summary><div class="tools-popover">
<button id="mask" type="button">👁 隐藏助记</button><button id="expand" type="button">▾ 展开全部</button>
<button id="reset" type="button">↺ 重置</button></div></details></div>
<div id="list"></div><section id="quiz" hidden><div class="controls quiz-controls">
<button type="button" id="shuffle">🔀 乱序</button><span class="counter" id="counter"></span>
<button type="button" id="flip" class="primary">翻到答案</button></div><div id="quiz-card"></div>
<div class="quiz-navigation"><button type="button" id="prev">← 上一张</button><span>左右滑动切卡</span>
<button type="button" id="next">下一张 →</button></div></section>
<p id="empty" hidden>当前筛选没有卡片。</p></main>
<dialog id="reset-dialog"><p>清除本课程的掌握和标星记录？</p><div class="controls">
<button id="cancel-reset" type="button">取消</button><button id="confirm-reset" type="button">确认重置</button>
</div></dialog>
"""

JS = THEME_JS + LIGHTBOX_JS + """
const by=id=>document.getElementById(id);
const config=JSON.parse(by('config').content.textContent);
const prefix='review-cards:'+config.course;
theme(prefix+':theme');
const embedded=location.pathname==='/study/flash'&&window.parent!==window;
const cards=[...document.querySelectorAll('template[data-card]')].map((template,i)=>({
 ...config.cards[i],template,needle:template.content.textContent.toLocaleLowerCase()
}));
let learned=new Set(readSetting(prefix+':learned',cards.filter(c=>c.mastered).map(c=>c.id)));
let stars=new Set(readSetting(prefix+':stars',[]));
let category='all', filter='all', mode=false, mask=false, expanded=false, flipped=false, index=0;
let order=cards.slice(), visible=cards.slice();
const opened=new Set();
const list=by('list'), quiz=by('quiz'), quizCard=by('quiz-card'), tools=document.querySelector('.tools');
const pressed=(el,value)=>el.setAttribute('aria-pressed',String(value));
for(const [name,label] of [['all','全部'],...Object.entries(config.categories)]){
 const count=name==='all'?cards.length:cards.filter(c=>c.cat===name).length;
 if(!count&&name!=='all')continue;
 const btn=document.createElement('button');btn.type='button';btn.dataset.cat=name;
 btn.textContent=label+' ('+count+')';by('categories').append(btn)
}
function record(){
 saveSetting(prefix+':learned',[...learned]);saveSetting(prefix+':stars',[...stars])
}
function cardView(card,quizMode){
 const view=card.template.content.firstElementChild.cloneNode(true);
 const answers=view.querySelector('details');
 answers.open=quizMode?flipped:expanded||opened.has(card.id);
 if(quizMode)answers.hidden=!flipped;
 else answers.addEventListener('toggle',()=>{if(answers.open)opened.add(card.id);else opened.delete(card.id)});
 const actions=view.querySelector('.card-actions');
 actions.querySelector('[data-action=star]').textContent=stars.has(card.id)?'★ 已标星':'☆ 标星';
 actions.querySelector('[data-action=master]').textContent=learned.has(card.id)?'✓ 已搞懂':'搞懂了';
 pressed(actions.querySelector('[data-action=star]'),stars.has(card.id));
 pressed(actions.querySelector('[data-action=master]'),learned.has(card.id));
 for(const button of actions.querySelectorAll('[data-hub]'))button.hidden=!embedded;
 return view
}
function render(){
 const search=by('search').value.trim().toLocaleLowerCase();
 const current=visible[index]?.id;
 visible=order.filter(c=>(category==='all'||c.cat===category)&&(!search||c.needle.includes(search))&&
 (filter==='all'||filter==='star'&&stars.has(c.id)||filter==='unmastered'&&!learned.has(c.id)||
 filter==='priority'&&(c.priority||c.hasDiff)));
 const retained=visible.findIndex(c=>c.id===current);
 index=retained>=0?retained:Math.min(index,Math.max(0,visible.length-1));
 for(const el of by('categories').children)pressed(el,el.dataset.cat===category);
 for(const el of document.querySelectorAll('[data-filter]'))pressed(el,el.dataset.filter===filter);
 document.body.classList.toggle('mask',mask);pressed(by('mask'),mask);
 by('mask').textContent=mask?'👁 显示助记':'👁 隐藏助记';
 by('expand').textContent=expanded?'▴ 收起全部':'▾ 展开全部';
 by('mode').textContent=mode?'列表':'⚡ 自测一下';
 by('empty').hidden=!!visible.length;list.hidden=mode;quiz.hidden=!mode||!visible.length;
 const mastered=cards.filter(c=>learned.has(c.id)).length;
 by('status').textContent='已搞懂 '+mastered+'/'+cards.length;
 by('stars').textContent='★ '+cards.filter(c=>stars.has(c.id)).length;
 by('progress').max=cards.length||1;by('progress').value=mastered;
 if(mode){list.replaceChildren();quizCard.replaceChildren(...(visible.length?[cardView(visible[index],true)]:[]));
 by('counter').textContent=(index+1)+' / '+visible.length;by('flip').textContent=flipped?'翻到题面':'翻到答案'}
 else{quizCard.replaceChildren();list.replaceChildren(...visible.map(c=>cardView(c,false)))}
}
function move(delta){if(!mode||!visible.length)return;index=(index+delta+visible.length)%visible.length;flipped=false;render()}
function flip(){if(mode&&visible.length){flipped=!flipped;render()}}
document.addEventListener('click',e=>{
 if(tools.open&&!tools.contains(e.target))tools.open=false;
 const button=e.target.closest('button');if(!button)return;
 const d=button.dataset;
 if(d.cat||d.filter){category=d.cat||category;filter=d.filter||filter;index=0;visible=[];flipped=false;render()}
 if(d.action){
 const card=cards.find(c=>c.id===button.closest('article').dataset.id);if(!card)return;
 if(d.action==='star'||d.action==='master'){
 const set=d.action==='star'?stars:learned;
 if(set.has(card.id))set.delete(card.id);else set.add(card.id);record();render()
 }else if(embedded){
 const img=button.closest('article').querySelector('figure img');
 window.parent.postMessage({type:'study-card',action:d.action,unit:card.unit,
 title:card.title,text:card.prompt,image:img?.src||''},location.origin)
 }
 }
});
by('search').addEventListener('input',()=>{index=0;visible=[];flipped=false;render()});
by('clear').onclick=()=>{by('search').value='';visible=[];index=0;render();by('search').focus()};
by('mask').onclick=()=>{tools.open=false;mask=!mask;render()};
by('expand').onclick=()=>{tools.open=false;expanded=!expanded;opened.clear();if(mode)flipped=expanded;render()};
by('mode').onclick=()=>{mode=!mode;flipped=false;render()};
by('flip').onclick=flip;
by('prev').onclick=()=>move(-1);by('next').onclick=()=>move(1);
by('shuffle').onclick=()=>{for(let i=order.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));
 [order[i],order[j]]=[order[j],order[i]]}visible=[];index=0;flipped=false;render()};
by('reset').onclick=()=>{tools.open=false;by('reset-dialog').showModal()};
by('cancel-reset').onclick=()=>by('reset-dialog').close();
by('confirm-reset').onclick=()=>{learned.clear();stars.clear();record();by('reset-dialog').close();render()};
document.addEventListener('keydown',e=>{
 if(!mode||e.repeat||e.target.closest('input,textarea,button,select,dialog,summary')||
 document.querySelector('dialog[open]'))return;
 if(e.code==='Space'){e.preventDefault();flip()}else if(e.key==='ArrowLeft')move(-1);else if(e.key==='ArrowRight')move(1)
});
let touch;
quizCard.addEventListener('touchstart',e=>{const t=e.changedTouches[0];touch=[t.clientX,t.clientY]},{passive:true});
quizCard.addEventListener('touchend',e=>{if(!touch)return;const t=e.changedTouches[0],dx=t.clientX-touch[0],dy=t.clientY-touch[1];touch=null;
 if(Math.abs(dx)>50&&Math.abs(dx)>1.4*Math.abs(dy))move(dx<0?1:-1)},{passive:true});
render();
"""


def automatic(workspace):
    guide, chapters, images = course_content(workspace)
    cards, used = [], set()
    for chapter in chapters:
        unit = chapter["unit"]
        main, source = chapter.get("main", {}), unit.get("source")
        hint = text(unit["mnemonic"]) or unit["one_liner"]
        excerpt = chapter["excerpts"][0] if chapter["excerpts"] else {}
        answer = main.get("text") or excerpt.get("snippet") or unit["one_liner"]
        diff = unit["error_notes"]
        notes = [point["name"] for point in chapter["points"]]
        common = {"unit_id": unit["id"], "mastered": unit["mastered_for_learning"],
                  "page": main.get("source") or excerpt.get("anchor") or source,
                  "origin": main.get("origin") or excerpt.get("origin") or "material",
                  "priority": chapter["priority"], "hasDiff": bool(diff)}
        cards.append({**common, "cat": "short", "title": unit["topic"], "hint": hint,
                      "plainLogic": main.get("text"), "reciteItems": notes,
                      "fullAnswer": answer or f"按已确认大纲回看：{source}", "diffNote": diff})
        for point in chapter["points"]:
            for term in point["terms"]:
                cards.append({**common, "cat": "term", "title": term["name"], "page": term["source"],
                              "origin": term["origin"], "fullAnswer": term["definition"]})
        for comparison in chapter["comparisons"]:
            cards.append({**common, "cat": "flex", "title": comparison["left"] + "与" + comparison["right"],
                          "page": comparison["source"], "origin": comparison["origin"],
                          "fullAnswer": comparison["difference"]})
        if diff:
            cards.append({**common, "cat": "cheat", "title": unit["topic"] + " · 易错回看", "diffNote": diff})
        for image in chapter["images"]:
            used.add(image["asset_id"])
            cards.append({**common, "cat": "diagram", "title": unit["topic"] + " · 读图",
                          "asset_id": image["asset_id"], "imageCaption": image["caption"],
                          "page": map_image(image)["source"], "origin": image["origin"], "fullAnswer": answer})
    for image in images:
        if image["asset_id"] not in used:
            used.add(image["asset_id"])
            cards.append({"cat": "diagram", "title": image["caption"], "asset_id": image["asset_id"],
                          "page": map_image(image)["source"], "origin": image["origin"],
                          "fullAnswer": "按图注与出处核对原图。"})
    return {"course": guide["course"], "subtitle": guide.get("focus"), "cards": cards}


def answer_section(title, content):
    return f'<section class="answer-section"><h3>{title}</h3>{content}</section>' if content else ""


def recitation(value):
    if isinstance(value, dict):
        rows = "".join(f"<dt>{esc(key)}</dt><dd>{esc(definition)}</dd>" for key, definition in value.items())
        return f"<dl>{rows}</dl>" if rows else ""
    return bullets(value)


def render(root, data):
    data = source_refs.presentation(data, source_refs.materials_at(root), preserve_refs=True)
    course = text(data.get("course")) or root.name
    title = course + " 考前速记卡"
    body = BODY.replace("__SUB__", esc(data.get("subtitle"))).replace("__TITLE__", esc(title))
    templates, catalog, ids = [], [], set()
    for i, row in enumerate(items(data.get("cards")), 1):
        card_id = text(row.get("id")) or f"C{i:03d}"
        category = row.get("cat", "short")
        if category not in CATEGORIES or card_id in ids:
            raise ValueError("卡片类别无效或卡片 id 重复")
        ids.add(card_id)
        title_text = text(row.get("title"))
        asset = row.get("asset_id")
        page = text(row.get("page"))
        caption = text(row.get("imageCaption"))
        if page and page in caption:
            caption = caption.replace(page, "").strip(" ｜·")
        image = pictures(root, [{"asset_id": asset, "caption": caption}]) if asset else ""
        citation = (f'<footer class="card-source" title="{esc(row.get("pageRef"))}">'
                    f'出处 {esc(page)}</footer>') if page else ""
        hint = paragraphs(row.get("hint"))
        diff = paragraphs(row.get("diffNote"))
        hook = f'<div class="hook"><h3>一句助记</h3>{hint}</div>' if hint else ""
        warning = f'<div class="diff"><h3>差异与易错</h3>{diff}</div>' if diff else ""
        meta = " · ".join(filter(None, map(text, [row.get("catLabel") or CATEGORIES[category], row.get("subType"),
                                                  ORIGINS.get(row.get("origin"))])))
        templates.append(
            f'<template data-card><article data-id="{esc(card_id)}"><span class="meta">{esc(meta)}</span>'
            f'<h2>{esc(row.get("num") or i)}. {esc(title_text)}</h2><div class="front-image">{image}</div>'
            f'{hook}<details><summary>看讲解和答案</summary>'
            f'{answer_section("大白话秒懂", paragraphs(row.get("plainLogic")))}'
            f'{answer_section("极简背诵要点", recitation(row.get("reciteItems")))}'
            f'{answer_section("考场怎么写", paragraphs(row.get("fullAnswer")))}{warning}</details>'
            '<div class="card-actions"><button type="button" data-action="master">搞懂了</button>'
            '<button type="button" data-action="star">☆ 标星</button>'
            '<button type="button" data-action="ask" data-hub hidden>发给 AI 学伴</button>'
            '<button type="button" data-action="photo" data-hub hidden>拍下这张默写</button>'
            f'</div>{citation}</article></template>')
        catalog.append({"id": card_id, "cat": category, "title": title_text, "unit": row.get("unit_id", ""),
                        "priority": bool(row.get("priority")), "hasDiff": bool(row.get("hasDiff") or diff),
                        "mastered": bool(row.get("mastered")), "prompt": text([row.get("title"), row.get("page"),
                                                                            row.get("fullAnswer")])})
    config = json_template({"course": course, "categories": CATEGORIES, "cards": catalog})
    return page_html(f"{PRODUCT} · {title}", body + LIGHTBOX + f'<template id="config">{config}</template>' + "".join(templates),
                     BASE_CSS + CSS, JS)


def build(workspace, write, input_path=None):
    data = load_input(input_path) if input_path else automatic(workspace)
    if input_path and any(card.get("unit_id") for card in items(data.get("cards"))):
        units = {unit["id"]: unit["mastered_for_learning"] for unit in workspace.status().get("units", [])}
        for card in items(data.get("cards")):
            card.setdefault("mastered", units.get(card.get("unit_id"), False))
    path = workspace.root / "导读" / FILENAME
    write(path, render(workspace.root, data))
    return {"files": [str(path)], "cards": len(items(data.get("cards")))}

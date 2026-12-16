"""Markup, style, and navigation for the single-file course reader."""

BODY = """
<header id="topbar">
  <div class="bar-start"><button id="nav-toggle" aria-controls="sidebar" aria-expanded="false" aria-label="展开目录"><span aria-hidden="true" class="nav-icon"></span>目录</button>
  <button id="brand" class="quiet"><svg viewBox="0 0 24 24" class="glyph" aria-hidden="true"><path d="M3 5h5a4 4 0 014 4v11a5 5 0 00-5-3H3z M21 5h-5a4 4 0 00-4 4v11a5 5 0 015-3h4z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg><span class="brand-name">期末复习总册</span></button><span class="mobile-brand">期末复习总册</span></div>
  <div class="bar-end"><button id="palette-open" aria-label="搜索全书" title="搜索全书（Ctrl+K）"><svg viewBox="0 0 24 24" class="glyph" aria-hidden="true"><circle cx="10.5" cy="10.5" r="5.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="m15 15 5 5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></button><button id="guide-open" aria-label="使用说明">说明</button><button id="theme" aria-label="切换明暗主题">暗夜</button>
  <button id="timer-open" aria-controls="timer-panel" aria-label="番茄时钟"><svg viewBox="0 0 24 24" class="glyph" aria-hidden="true"><circle cx="12" cy="12" r="8" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M12 7v5l3 2" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg><span id="timer-clock">25:00</span></button>
  <button id="scratchpad-open" aria-label="悬浮演草纸" title="打开悬浮磨砂演草纸"><svg viewBox="0 0 24 24" class="glyph" aria-hidden="true"><path d="M12 20h9M16.5 3.5a2.12 2.12 0 113 3L7 19l-4 1 1-4z" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="tool-label">演草纸</span></button>
  <button id="settings-open" aria-controls="reader-settings" aria-label="阅读设置" title="阅读设置"><svg viewBox="0 0 24 24" class="glyph" aria-hidden="true"><path d="m10 3-.7 2.3-2 .9-2.2-.9-2 3.4L5 10.3v2.4l-1.9 1.6 2 3.4 2.2-.9 2 .9.7 2.3h4l.7-2.3 2-.9 2.2.9 2-3.4-1.9-1.6v-2.4l1.9-1.6-2-3.4-2.2.9-2-.9L14 3z" fill="none" stroke="currentColor" stroke-width="1.25"/><circle cx="12" cy="11.5" r="3" fill="none" stroke="currentColor" stroke-width="1.4"/></svg><span class="tool-label">设置</span></button>
  <button id="save-html">开启自动覆盖</button><button id="save-desktop">保存到桌面</button></div>
</header>
<div id="layout">
  <nav id="sidebar" aria-label="课程目录"></nav>
  <main id="work">
    <nav id="breadcrumb" class="row" aria-label="当前位置"></nav>
    <div id="content"></div>
  </main>
  <aside id="ai-drawer" aria-label="AI 伴学" hidden>
    <button type="button" id="ai-sheet-handle" class="sheet-handle" aria-label="收起 AI 伴学"></button>
    <div class="panel-head row"><h2>AI 伴学</h2><button id="ai-fold" aria-expanded="true" aria-controls="ai-workbench" hidden>折叠提问区</button><button id="ai-close">收起</button></div>
    <div id="ai-workbench" class="drawer-body">
      <section id="ai-question" class="companion-section">
        <div id="ai-reference" hidden><h3>引用</h3><p id="ask-context" class="muted"></p><button id="clear-ask-context">取消引用</button></div>
        <label for="prompt">我的问题</label>
        <textarea id="prompt" rows="4" spellcheck="false"></textarea>
        <div id="study-actions" aria-label="复制学习资料和保存进度">
          <div class="row primary-ai-actions">
            <button id="copy-prompt" class="primary">复制问题</button>
            <button id="save-study-bundle">下载全书与进度</button>
            <button id="save-chapter-bundle">下载本章与进度</button>
          </div>
          <p id="study-bundle-size" class="muted"></p>
          <details id="more-study-actions"><summary>更多复制与保存</summary>
            <div class="row"><button id="copy-chapter-progress">复制本章文字</button>
            <button id="copy-course-progress">复制全书文字</button><button id="save-study-progress">仅保存进度</button></div>
          </details>
        </div>
        <output id="ai-status" class="muted" role="status" hidden></output>
      </section>
      <section id="ai-sites" class="companion-section">
        <h3>国内 AI</h3>
        <div id="domestic" class="providers"></div>
        <div id="domestic-extra" class="providers" aria-label="国内 AI 独立窗口"></div>
        <details id="other-providers"><summary>国外 AI 官网（点击展开）</summary>
          <div id="international" class="providers"></div>
        </details>
        <a id="popup-link" rel="noopener noreferrer" target="_blank" hidden>直接打开 AI 官网</a>
        <p class="muted dock-title">标有「独立窗」的官网会另开小窗。</p>
        <details id="custom-sites"><summary>自定义网址</summary><div id="sites" class="stack"></div>
          <label for="site-name">名称</label><input id="site-name" maxlength="80" placeholder="AI 名称">
          <label for="site-url">AI 网站地址</label><input id="site-url" type="url" maxlength="2048" placeholder="https://">
          <button id="add-site">添加网站</button>
        </details>
      </section>
      <section id="receipt-area">
        <h3>复习笔记</h3>
        <button id="paste-receipt">读取剪贴板</button>
        <label class="sr-only" for="receipt">AI 学习总结或手写笔记</label>
        <textarea id="receipt" rows="5" maxlength="16000" placeholder="粘贴 AI 的学习总结，也可以写一条自己的笔记"></textarea>
        <button id="apply-receipt" class="primary">保存到我的复习笔记</button>
      </section>
    </div>
  </aside>
  <aside id="ai-companion" aria-label="AI 官网聊天" hidden>
    <div id="ai-resize" role="separator" aria-label="聊天栏宽度" aria-orientation="vertical" tabindex="0" aria-valuemin="360" aria-valuemax="680"></div>
    <div class="companion-toolbar">
      <strong id="ai-frame-title"></strong>
      <div id="ai-frame-sites" class="row" aria-label="切换聊天网站"></div>
      <div class="row"><button id="ai-expand" hidden>展开提问区</button><button id="ai-refresh">刷新</button><a id="ai-external" rel="noopener noreferrer" target="_blank">独立新窗打开</a><button id="ai-frame-close">关闭聊天栏</button></div>
    </div>
    <div id="ai-frame-host"></div>
  </aside>
</div>
<button id="overlay" aria-label="关闭抽屉" hidden></button>
<button id="ai-open" class="primary" aria-label="AI 伴学" aria-controls="ai-drawer" aria-expanded="false">
  <svg viewBox="0 0 24 24" class="glyph ai-open-icon" aria-hidden="true"><path d="M5 5h14a2 2 0 012 2v8a2 2 0 01-2 2h-6l-4 3v-3H5a2 2 0 01-2-2V7a2 2 0 012-2z M12 8l1 2 2 1-2 1-1 2-1-2-2-1 2-1z" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linejoin="round"/></svg>
  <span class="ai-open-label">AI 伴学</span></button>
<button type="button" id="ask-selection" title="用选中文字提问" hidden><span aria-hidden="true">✦</span> 问 AI</button>
<button type="button" id="highlight-selection" hidden>荧光笔</button>
<div id="annotation-tools" class="row" aria-label="荧光笔" hidden></div>
<output id="save-result" role="status" hidden></output>
<output id="notice" role="status" hidden></output>
<div id="undo-toast" class="row" hidden><span id="undo-message" role="status"></span><button id="undo-action">撤销</button></div>
<dialog id="manual-copy-dialog" aria-labelledby="manual-copy-label">
  <label id="manual-copy-label" for="manual-copy">手动复制问题与引用</label>
  <textarea id="manual-copy" rows="7" readonly></textarea>
  <form method="dialog"><button>关闭</button></form>
</dialog>
<dialog id="command-palette" aria-labelledby="palette-title">
  <div class="row panel-head"><h2 id="palette-title">搜索全书</h2><button id="palette-close">关闭</button></div>
  <input id="palette-input" role="combobox" aria-expanded="true" aria-controls="palette-results" aria-autocomplete="list" aria-label="搜索章节、考点、闪卡、插图和快捷命令" autocomplete="off" placeholder="输入考点、闪卡、图注或命令">
  <div id="palette-results" role="listbox" aria-label="搜索结果"></div>
</dialog>
<dialog id="lightbox"><div class="row panel-head"><h2>资料原图</h2><button id="close-image" autofocus>关闭</button></div>
  <div id="light-tools" class="row"></div>
  <div id="light-scroll"><div id="light-stage" class="picture-stage"><img id="light-image" alt=""></div></div>
  <p id="light-caption"></p></dialog>
<section id="print-view" aria-label="打印文档"></section>
<div id="clipboard-fallback" aria-hidden="true"></div>
"""

HANDOUT_CSS = """
.callout.chapter-key{--callout-bg:var(--red-bg);border:0;border-inline-start:3.5px solid var(--red);
  border-radius:0 var(--radius) var(--radius) 0}
.callout.chapter-key>strong:first-child,.inline-answer,.recall-mnemonic{color:var(--red)}
.callout.intuition{--callout-bg:var(--sub);--callout-line:var(--ring)}
.callout.hint{--callout-bg:transparent;--callout-line:var(--line);--callout-text:var(--muted);
  border-inline-start-style:dashed;font-size:.9em}
.callout.warn{--callout-bg:var(--handout-warn);--callout-line:var(--handout-warn-line)}
.callout.warn>strong:first-child{color:var(--ink)}
.handout-table-wrap{max-inline-size:100%;min-inline-size:0;overflow-x:auto;
  overscroll-behavior-inline:contain}
.handout-table-wrap:focus-visible{outline:2px solid var(--link);outline-offset:2px}
.handout-table{inline-size:100%;border-collapse:collapse;text-align:start}
.handout-table caption{text-align:start;padding-block:0 6px;color:var(--muted);font-weight:600}
.handout-table th,.handout-table td{min-inline-size:6em;padding:9px 10px;
  vertical-align:top;text-align:start;overflow-wrap:anywhere}
.handout-table thead{background:var(--handout-head);border-block:1.8px solid var(--rule-strong);
  border-block-end-width:1px}
.handout-table tbody{border-block-end:1.8px solid var(--rule-strong)}
.flow{display:flex;flex-wrap:wrap;gap:7px;margin:0;padding:0;list-style:none;min-inline-size:0}
.flow li{display:flex;align-items:center;gap:7px;min-inline-size:0;max-inline-size:100%}
.flow-step{padding:4px 10px;border:1px solid var(--line);border-radius:999px;background:var(--sub);
  overflow-wrap:anywhere}
.flow-arrow{color:var(--red);font-weight:700;flex:none}
.classification-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.classification-card{padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--surface);
  overflow-wrap:anywhere}
.classification-card h4,.classification-card p,.recall-card h4,.recall-card p{margin:0}
.inline-quiz>p,.recall-detail>.recall-analysis{padding:4px 12px;white-space:pre-line}
.inline-quiz>.handout-source,.recall-detail>.handout-source{margin:4px 12px;padding:3px 8px;
  color:var(--muted);background:var(--sub);border-inline-start:2px solid var(--line);font-size:.9em}
.recall-card,.sprint-aid{display:grid;grid-template-columns:minmax(0,1fr);gap:8px}
.recall-detail h4,.recall-detail .memo-list,.recall-detail .callout{margin:8px 12px}
.recall-mnemonic{font-weight:750}
.sprint-sentences{margin:0;padding-inline-start:1.8em}
.sprint-sentences li{display:list-item;margin-block:5px;padding-inline-start:12px}
.sprint-sentences li::before{content:none}
@media(max-width:768px){.classification-grid{grid-template-columns:minmax(0,1fr)}}
@media print{
  :root,:root[data-theme=dark]{--ink:#111;--muted:#444;--surface:#fff;--paper:#fff;--sub:#f6f7fa;--line:#bbb;
    --red:#931f2c;--red-bg:#fff5f5;--red-line:#a52c36;--link:#24467a;--amber-bg:#fffaee;
    --amber-line:#ac762f;--ring:#24467a;--handout-head:#eef2f7;--handout-warn:#fffaee;
    --handout-warn-line:#c3883c;--rule-strong:#444;color-scheme:light}
  body:not(.print-document)>#layout,body:not(.print-document) #work{display:block!important;width:auto;max-width:none;
    min-height:0;padding:0;margin:0;overflow:visible}
  body:not(.print-document)>#print-view,#sidebar,#ai-drawer,#breadcrumb,#content button,
  #content input,#content select,#content textarea,#content .checkline,#content .filter,
  #content .picture-tools,#content .module-switch,#content label:has(>input){display:none!important}
  #content button.study-art-zoom{display:block!important;padding:0;border:0;background:none}
  #content,#content .reading,#content .reading article,#content .panel,#content .recall-card,
  #content .guided-split{display:block;padding-block:0;box-shadow:none}
  #content .panel,#content .callout,#content details{margin-block:7pt}
  #content h1,#content h2,#content h3,#content h4,#content summary{break-after:avoid}
  #content p{orphans:3;widows:3}
  #content figure,#content tr,#content .classification-card{break-inside:avoid}
  #content figure img{max-block-size:115mm;max-inline-size:100%;object-fit:contain}
  #content .handout-table-wrap{overflow:visible}
  #content .handout-table th,#content .handout-table td{min-inline-size:0}
  #content .handout-table thead{display:table-header-group}
  #content .cloak-mode .hl-answer-zone,#content .cloak-mode .hl-answer-zone *,
  #content .cloak-mode .hl-unit,#content .cloak-mode .hl-note{color:var(--ink)!important;background:none!important}
}
"""

CSS = """
/* Style C paper, ink and midnight surfaces. */
:root{color-scheme:light;--paper:#FAF8F5;--surface:#FFFFFF;--sub:#F2EFE9;--ink:#14171F;--ink-2:#303542;--muted:#5F6573;
--line:#E3DFD6;--rule-strong:#1C2029;--accent:#1D4ED8;--link:var(--accent);
--glass:var(--paper);--glass-side:#F3F0EA;--rail:var(--glass-side);--glass-card:var(--surface);
--glass-border:var(--line);--drawer:var(--surface);--wash:#EBF1FE;--accent-soft:var(--wash);--ring:var(--accent);--ring-wait:#93C5FD;
--shadow:0 0 0 1px rgba(20,23,31,.06),0 1px 2px rgba(20,23,31,.03);
--shadow-hover:0 0 0 1px rgba(29,78,216,.26),0 8px 22px -10px rgba(20,23,31,.12);
--shadow-soft:0 1px 2px rgba(20,23,31,.05);--image-outline:rgba(20,23,31,.10);
--handout-head:#F2EFE9;--handout-warn:#FFF9EC;--handout-warn-line:#C3883C;
--green:#374151;--green-bg:#F8F9FB;--green-line:#659A83;
--amber:#374151;--amber-bg:#F8F9FB;--amber-line:#A48D66;
--red:#B3261E;--red-bg:#FDF2F1;--red-line:#B3261E;
--violet:#1D4ED8;--violet-bg:#EFF6FF;--violet-line:#93C5FD;
--teal:#1D4ED8;--teal-bg:#F8F9FB;--teal-line:#CBD5E1;
--accent-fill:#1D4ED8;--bar:58px;--radius:10px;--panel-radius:14px;--pill-radius:999px;
--font-serif:"Songti SC","Noto Serif CJK SC","Source Han Serif SC","STSong","SimSun",Georgia,serif;
--font-sans:"HarmonyOS Sans SC","PingFang SC","MiSans","Microsoft YaHei UI","Noto Sans CJK SC",system-ui,sans-serif;
font:16px/1.78 var(--font-sans);
font-feature-settings:"kern" 1,"palt" 1;-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;text-rendering:optimizeLegibility}
:root[data-theme=dark]{color-scheme:dark;--paper:#0B0D12;--surface:#13161F;--sub:#151923;
--ink:#F1F5F9;--ink-2:#CBD5E1;--muted:#8B97AA;--line:#232938;--rule-strong:#475569;
--accent:#7AA9FF;--glass-side:#10131A;--wash:#17233B;--ring-wait:#425A80;
--shadow:0 0 0 1px rgba(255,255,255,.08);--shadow-hover:0 0 0 1px rgba(122,169,255,.38);
--shadow-soft:var(--shadow);--image-outline:rgba(255,255,255,.12);
--handout-head:#181E2B;--handout-warn:#262018;--handout-warn-line:#B39360;
--green:#CBD5E1;--green-bg:#191C25;--green-line:#619580;
--amber:#CBD5E1;--amber-bg:#191C25;--amber-line:#B39360;
--red:#FCA5A5;--red-bg:#26171C;--red-line:#F87171;
--violet:#9AC1FF;--violet-bg:#202C43;--violet-line:#425A80;
--teal:#9AC1FF;--teal-bg:#191C25;--teal-line:#4B5563;
--accent-fill:#2563EB}
*{box-sizing:border-box}
body{margin:0;font-variant-numeric:tabular-nums;color:var(--ink);background:var(--paper);overflow-wrap:anywhere;position:relative;min-height:100dvh}
[hidden]{display:none!important}button,input,textarea,select{font:inherit;color:inherit}
button,select,input:not([type=checkbox]):not([type=file]),textarea{border:1px solid var(--line);border-radius:var(--radius);
background:var(--glass-card);min-height:42px;max-width:100%;padding:7px 13px}
button{font-weight:600;cursor:pointer;white-space:normal;text-align:center}button:disabled{opacity:.55;cursor:default}
button:hover:not(:disabled),summary:hover{border-color:var(--ring-wait)}
:focus-visible{outline:2px solid var(--link);outline-offset:3px}
:focus:not(:focus-visible),.quiet-focus:focus{outline:none;box-shadow:none}
button.primary{background:var(--accent-fill);border-color:transparent;color:#fff;font-weight:600;
box-shadow:var(--shadow-soft)}
button.primary:hover:not(:disabled){filter:brightness(1.06)}
button.quiet{background:transparent;border-color:transparent;font-weight:600}
button[aria-pressed=true],button[aria-current=page]{background:var(--wash);color:var(--link);border-color:transparent}
input[type=checkbox],progress{accent-color:var(--accent)}
input[type=search]{width:min(100%,360px);border-radius:999px;padding-inline:16px}textarea{display:block;width:100%;resize:vertical}
a{color:var(--link)}h1,h2,h3,p{margin:0}
h1,h2,#brand .brand-name,.mobile-brand,.ring-value{font-family:var(--font-serif)}
h1,h2,h3,h4{text-wrap:balance}h1,h2,h3{font-weight:650;letter-spacing:-.02em}
h1{font-size:32px;line-height:1.22;letter-spacing:-.03em}h2{font-size:21px;line-height:1.35}
h3{font-size:16.5px;line-height:1.45}small,label,summary,button,output,.muted{font-size:14px}p{white-space:pre-wrap}p,blockquote,.reading li{text-wrap:pretty}
p+p{margin-top:9px}.row{display:flex;align-items:center;flex-wrap:wrap;gap:9px}.stack{display:grid;gap:12px}
.muted,small,output{color:var(--muted)}.sr-only{position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden}
#topbar{height:var(--bar);position:sticky;top:0;z-index:5;background:var(--paper);
background:color-mix(in srgb,var(--paper) 92%,transparent);backdrop-filter:blur(10px);
border-bottom:1px solid var(--line);
padding:0 clamp(12px,2.25vw,30px);display:flex;align-items:center;justify-content:space-between;gap:8px}
.bar-start,.bar-end{display:flex;align-items:center;gap:8px}.bar-start{min-width:0}.bar-end{flex:none}
#brand{padding-inline:6px;min-width:0;letter-spacing:-.015em}
#topbar button:not(.primary){background:transparent;border-color:transparent;box-shadow:none}
#topbar button:not(.primary):is(:hover,[aria-expanded=true]){background:var(--sub)}
#topbar #timer-open{background:var(--sub);color:var(--ink-2)}
#topbar #save-html{border-radius:9px;box-shadow:none}
#nav-toggle{display:inline-flex;gap:7px;align-items:center;flex:none}
#nav-toggle[aria-expanded=true]{color:var(--link)}
.nav-icon{width:7px;height:7px;border:solid currentColor;border-width:0 1.5px 1.5px 0;transform:rotate(-45deg)}
#nav-toggle[aria-expanded=true] .nav-icon{transform:rotate(135deg)}
#layout{display:grid;grid-template-columns:262px minmax(0,1fr);align-items:start;min-height:calc(100dvh - var(--bar))}
#layout.no-nav{grid-template-columns:minmax(0,1fr)}#layout.ai-visible{grid-template-columns:262px minmax(0,1fr) 396px}
#layout.no-nav.ai-visible{grid-template-columns:minmax(0,1fr) 396px}
#sidebar,#ai-drawer{position:sticky;top:var(--bar);height:calc(100dvh - var(--bar));min-width:0;
overflow:auto;overscroll-behavior:contain;scrollbar-width:thin}
#sidebar{border-right:1px solid var(--glass-border);padding:14px 12px 32px;background:var(--glass-side);scrollbar-width:none;}
#sidebar button{width:100%;text-align:left;border-color:transparent;min-height:38px;padding:5px 10px}#sidebar summary{min-height:38px;align-content:center;padding:4px 10px;list-style-position:inside;border-radius:11px}
#sidebar details details{margin-left:11px;border-left:1.5px solid var(--line)}
#sidebar details button{padding-left:14px}#sidebar .nav-point{padding-left:23px;color:var(--muted)}
.dot{display:inline-block;width:9px;height:9px;border:1.5px solid #9aa4b5;border-radius:50%;margin-right:8px}
.dot.mastered{border-color:#20805c;background:#20805c;box-shadow:0 0 0 3px var(--green-bg)}
.dot.review{border-color:#ad6c14;background:#ad6c14;box-shadow:0 0 0 3px var(--amber-bg)}
#work{min-width:0;width:min(100%,1040px);padding:24px clamp(15px,3vw,46px) 104px;margin-inline:auto}
#breadcrumb{margin-bottom:18px;min-height:28px;color:var(--muted);font-size:14px}
#breadcrumb button{border-color:transparent;background:transparent;color:var(--link);padding:4px 8px;min-height:32px;border-radius:999px}
#breadcrumb button:hover{background:var(--wash)}
#breadcrumb span:last-child{color:var(--ink);font-weight:600}
#content{display:grid;gap:22px}.head{display:grid;gap:9px;margin-bottom:2px}.head .muted{max-width:68ch}
.panel{min-width:0;background:var(--glass-card);
border:1px solid var(--glass-border);border-radius:var(--panel-radius);padding:clamp(15px,2.2vw,26px);box-shadow:var(--shadow)}
.panel{display:grid;gap:14px}.reading{display:grid;gap:24px;min-width:0;scroll-margin-top:var(--bar)}
.reading article{padding-top:16px;border-top:1px solid var(--line);display:grid;gap:10px;scroll-margin-top:calc(var(--bar) + 12px)}
.reading article h3{color:var(--ink);display:flex;align-items:center;gap:8px}
.panel-head,.between{justify-content:space-between}.panel-head h2,.row h3{flex:1;min-width:0}
.mastery-bar{display:flex;height:7px;border-radius:999px;overflow:hidden;background:var(--sub);width:100%;max-width:248px}
.mastery-bar .mastered{background:#0071E3}.mastery-bar .review{background:#93C5FD}
:root[data-theme=dark] .mastery-bar .mastered{background:var(--ring)}
:root[data-theme=dark] .mastery-bar .review{background:var(--ring-wait)}
.statline span{text-decoration:none}.exam-label{color:var(--violet);background:var(--violet-bg);padding:2px 8px;border-radius:999px;font-size:13px;font-weight:600;display:inline-block;margin-right:6px}
.statline{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;width:100%;margin-top:8px;color:var(--muted);font-variant-numeric:tabular-nums}
.statline span{min-width:0;text-align:center;display:grid;justify-items:center;gap:3px;border-radius:12px;
background:var(--glass-card);border:1px solid var(--glass-border);padding:8px 4px;box-shadow:var(--shadow-soft)}
.statline span.mastered{background:var(--green-bg);border-color:transparent;color:var(--green)}
.statline span.review{background:var(--amber-bg);border-color:transparent;color:var(--amber)}
.statline small{font-size:13px;color:inherit}.statline strong{color:var(--ink);font-size:21px;font-variant-numeric:tabular-nums;margin:0;line-height:1.2}
.statline span.mastered strong{color:var(--green)}.statline span.review strong{color:var(--amber)}
.statline .mastered .glyph{color:var(--green)}.statline .review .glyph{color:var(--amber)}
.matrix{width:100%;border-collapse:separate;border-spacing:0;table-layout:fixed;text-align:left;
border:1px solid var(--line);border-radius:14px;overflow:hidden;background:var(--surface)}
.matrix th,.matrix td{padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}
.matrix th:nth-child(2){width:16%}.matrix th:nth-child(3){width:45%}
.matrix thead{background:var(--sub);color:var(--muted);font-size:14px}
.matrix tbody tr:hover{background:var(--wash)}
.matrix tbody tr:last-child td{border-bottom:0}
summary{cursor:pointer;padding-block:6px}
mark{background:var(--wash);color:var(--link);border-bottom:1.5px solid var(--ring-wait);border-radius:4px;padding:0 3px}
figure{margin:0;display:grid;gap:6px}figure button{justify-self:start;padding:0;overflow:hidden}
img{display:block;max-width:100%;height:auto}figure img{max-height:430px;object-fit:contain}
figcaption{font-size:14px;color:var(--muted)}
#lightbox{max-width:min(92vw,1040px);max-height:92dvh;min-width:min(300px,92vw);
color:var(--ink);background:var(--drawer);
border:1px solid var(--glass-border);border-radius:20px;padding:18px;box-shadow:var(--shadow)}
#lightbox img{max-height:72dvh;margin:auto;object-fit:contain;border-radius:10px}
#lightbox::backdrop{background:rgba(12,18,30,.58);}
.map-scroll{overflow:auto;max-height:66dvh;min-width:0}.map-scroll svg{display:block}
.map-connector{stroke:var(--ring-wait);stroke-width:2.2;opacity:.75}
.map-node rect{fill:var(--surface);stroke:var(--line);stroke-width:1.5;rx:12}
.map-node text,.map-root text{fill:var(--ink);font-size:21px;font-weight:600}
.map-root rect{fill:var(--wash);stroke:var(--ring);stroke-width:1.6;rx:13}
.map-node{cursor:pointer}.map-node:hover rect,.map-node:focus-visible rect{fill:var(--wash);stroke:var(--ring)}
#ai-drawer{border-left:1px solid var(--glass-border);z-index:8;background:var(--drawer);
box-shadow:var(--shadow)}
#ai-drawer>.panel-head{padding:14px 18px;border-bottom:1px solid var(--glass-border);position:sticky;top:0;
background:var(--glass);z-index:1}
.drawer-body{display:grid;gap:14px;padding:14px 18px 24px}.drawer-body section{display:grid;gap:9px;min-width:0}
.providers{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-block:4px}
.providers button{display:grid;justify-items:center;align-content:center;gap:5px;min-height:68px;padding:8px 6px;
background:var(--glass-card);border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow-soft)}
.providers button:hover{border-color:var(--ring);background:var(--wash)}
.provider-mark{display:grid;place-items:center;width:28px;height:28px;color:var(--link);background:var(--wash);
border-radius:50%;font-weight:700;font-size:13px}
.drawer-body details input,.drawer-body details select{display:block;width:100%;margin-bottom:8px}
#receipt-area{border:1.5px dashed var(--ring-wait);border-radius:14px;background:var(--wash);padding:14px}
#receipt-area button{justify-self:start}
.filter{display:inline-flex;align-items:center;gap:8px;max-width:100%;flex-wrap:wrap}.filter select{min-width:0;max-width:100%}
.memory-entry{display:grid;gap:6px;padding-block:12px;border-bottom:1px solid var(--line)}
.memory-entry:last-child{border-bottom:0}
.drop-zone{padding:16px;border:1.5px dashed var(--ring-wait);border-radius:14px;background:var(--sub)}
.drop-zone.active{background:var(--wash);border-color:var(--ring)}
input[type=file]{max-width:100%}#export-source{min-height:260px;font-family:"Cascadia Code","JetBrains Mono",Consolas,"Microsoft YaHei UI",monospace;font-size:14px}
#ai-open{position:fixed;z-index:4;border-radius:999px;bottom:calc(20px + env(safe-area-inset-bottom));right:20px}
#notice{position:fixed;z-index:24;bottom:calc(20px + env(safe-area-inset-bottom));left:50%;transform:translateX(-50%);
max-width:calc(100% - 24px);width:max-content;padding:9px 16px;border:1px solid var(--ink);border-radius:999px;
background:var(--ink);color:var(--surface);font-weight:600;box-shadow:var(--shadow)}
#overlay{display:none}#print-view{display:none}#clipboard-fallback{position:fixed;left:-10000px;top:0;z-index:-1}
#topbar::after{content:"";position:absolute;inset:auto auto 0 0;height:2px;width:var(--reading-progress,0%);
background:var(--accent);
pointer-events:none}
.glyph{width:16px;height:16px;flex:none;vertical-align:middle}
#brand{display:inline-flex;align-items:center;gap:8px;text-align:left;font-size:15px}
#brand .glyph{width:20px;height:20px;color:var(--ring)}
#sidebar .glyph{margin-right:9px;color:var(--link)}
#sidebar [data-page="overview"] .glyph{color:var(--ring)}
#sidebar [data-page="cards"] .glyph{color:var(--amber-line)}
#sidebar [data-page="map"] .glyph{color:var(--green-line)}
#sidebar [data-page="memory"] .glyph{color:var(--violet-line)}
#sidebar [data-page="export"] .glyph{color:var(--teal-line)}
#sidebar [data-page],#sidebar .study-nav>summary{border-radius:11px;font-size:14.5px}
#sidebar button:not([aria-current=page]):not([aria-pressed=true]){background:transparent}
#sidebar button:not([aria-current=page]):hover,#sidebar summary:hover{background:var(--glass-card)}
#sidebar [aria-current=page]{background:var(--wash);color:var(--link);box-shadow:var(--shadow-soft)}
#sidebar [aria-current=page]:hover{background:var(--wash)}
#sidebar [data-chapter]{margin-left:12px;padding-left:6px}
#work{container-type:inline-size}
#ai-open,#save-html,.hero-intro button{border-radius:999px;padding-inline:17px}
.hero-intro h1{font-size:clamp(2.05rem,1.45rem + 1.9vw,3.15rem);line-height:1.15}

.scope-badge{color:var(--amber);background:var(--amber-bg);border:1px solid var(--line);font-size:13.5px;font-weight:600;padding:4px 12px;border-radius:999px}
.ring-value{font-size:2rem;font-weight:700;color:var(--accent);line-height:1;letter-spacing:-.025em}
.tabs{display:flex;gap:5px;background:var(--sub);padding:5px;border-radius:15px;border:1px solid var(--glass-border)}
.tabs button{flex:1 1 auto;background:transparent;border-color:transparent;border-radius:11px;min-height:38px}
.tabs button[aria-pressed=true]{color:var(--link);background:var(--surface);box-shadow:var(--shadow-soft)}
.callout{display:grid;gap:5px;color:var(--callout-text);background:var(--callout-bg);
border:1px solid transparent;border-inline-start:3.5px solid var(--callout-line);border-radius:12px;padding:12px 15px}
.callout strong{font-size:inherit;letter-spacing:.01em}
.callout.key{--callout-text:var(--ink);--callout-bg:var(--surface);--callout-line:var(--ring)}
.callout.positive{--callout-text:var(--green);--callout-bg:var(--green-bg);--callout-line:var(--green-line)}
.callout.caution{--callout-text:var(--amber);--callout-bg:var(--amber-bg);--callout-line:var(--amber-line)}
.callout.danger{--callout-text:var(--ink);--callout-bg:var(--red-bg);--callout-line:var(--red-line)}
.callout.danger>strong:first-child{color:var(--red)}.callout.key>strong:first-child{color:var(--link)}
.callout.caution,.callout.positive{--callout-text:var(--ink);--callout-bg:var(--surface);--callout-line:var(--line)}
.reading .concept-card{padding:15px 16px;border:1px solid var(--line);border-inline-start:3.5px solid var(--violet-line);
border-radius:14px;background:var(--surface)}
.source-chip{display:inline-block;justify-self:start;width:fit-content;max-width:100%;padding:2px 10px;
border:1px solid var(--line);border-radius:999px;background:var(--teal-bg);color:var(--teal);font-size:13px;font-weight:600;line-height:1.65}
.gallery-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,235px),1fr));gap:15px}
.gallery-card{padding:10px;border:1px solid var(--glass-border);border-radius:16px;background:var(--glass-card);
box-shadow:var(--shadow-soft);align-content:start;gap:9px;max-width:100%;width:fit-content}
.gallery-grid .gallery-card{width:100%}
.gallery-card button{position:relative;background:var(--sub);width:100%;border-radius:10px;border-color:transparent}
.gallery-card img{margin:auto}.gallery-grid img{width:100%;aspect-ratio:1.65;object-fit:contain}
.gallery-card .glyph{position:absolute;right:8px;bottom:8px;padding:6px;width:30px;height:30px;
border-radius:50%;background:var(--glass);color:var(--ink);border:1px solid var(--glass-border)}
.gallery-card figcaption,#light-caption{display:grid;justify-items:start;gap:6px;padding-inline:4px}
#close-image{border-radius:999px;margin-bottom:8px}
.flash-card{width:min(100%,760px);margin-inline:auto;border-radius:22px;padding:clamp(20px,4vw,38px);
background:var(--surface);border:1px solid var(--glass-border);
box-shadow:0 6px 0 -3px var(--sub),0 7px 0 -3px var(--line),var(--shadow)}
.flash-chapter{color:var(--violet);background:var(--violet-bg);padding:3px 11px;border-radius:999px;font-size:13.5px;font-weight:600;margin-right:auto}
.flash-answer{padding:16px 18px;background:var(--glass-card);border:1px solid var(--glass-border);
border-inline-start:3.5px solid var(--ring);border-radius:14px;display:grid;gap:10px}
#card-known{color:var(--green);background:var(--green-bg);border-color:transparent}
#card-again{color:var(--amber);background:var(--amber-bg);border-color:transparent}
#card-known[aria-pressed=true]{border-color:var(--green-line);box-shadow:0 0 0 2px var(--green-bg)}
#card-again[aria-pressed=true]{border-color:var(--amber-line);box-shadow:0 0 0 2px var(--amber-bg)}
.map-canvas{background:var(--glass-card);border:1px solid var(--glass-border);
border-radius:18px;overflow:hidden;min-width:0;box-shadow:var(--shadow)}
.map-tools{position:relative;z-index:1;justify-content:flex-end;padding:9px 14px;background:var(--glass);
border-bottom:1px solid var(--glass-border);}
.map-tools button{min-height:36px;border-radius:999px;padding-inline:13px}
.map-status{stroke:var(--line);stroke-width:4;stroke-linecap:round}
.map-node.mastered .map-status{stroke:var(--green-line)}.map-node.review .map-status{stroke:var(--amber-line)}
@media(max-width:1100px) and (min-width:769px){#layout.ai-visible{grid-template-columns:220px minmax(0,1fr) minmax(310px,36vw)}
#layout.no-nav.ai-visible{grid-template-columns:minmax(0,1fr) minmax(310px,36vw)}}
@media(max-width:768px){
  :root{--bar:58px}button,select,input:not([type=checkbox]):not([type=file]){min-height:44px}
  #topbar{padding:0 10px;gap:4px}.bar-start,.bar-end{gap:5px}
  #topbar button{padding:6px 10px;font-size:13px;white-space:nowrap}
  #brand{font-size:14px;gap:5px;padding-inline:4px;white-space:nowrap}
  #layout,#layout.no-nav,#layout.ai-visible,#layout.no-nav.ai-visible{display:block;min-height:calc(100dvh - var(--bar))}
  #work{padding:14px 14px calc(96px + env(safe-area-inset-bottom))}#breadcrumb{margin-bottom:14px}h1{font-size:26px}
  #sidebar,#ai-drawer{position:fixed;width:100%;left:0;right:0;top:auto;bottom:0;z-index:8;height:auto}
  #sidebar{max-height:calc(80dvh - var(--bar));border:1px solid var(--line);border-bottom:0;border-radius:18px 18px 0 0;background:var(--drawer)}
  #ai-drawer{top:auto;bottom:0;max-height:calc(100dvh - var(--bar));border:0;border-top:1px solid var(--glass-border);
  border-radius:18px 18px 0 0;padding-bottom:env(safe-area-inset-bottom)}
  #overlay{display:block;z-index:7;position:fixed;inset:var(--bar) 0 0;width:100%;background:rgba(10,16,28,.45);border:0;border-radius:0}
  #ai-open{right:12px;bottom:calc(12px + env(safe-area-inset-bottom));min-height:40px;padding:6px 13px}
  .matrix,.matrix tbody,.matrix tr,.matrix td{display:block}.matrix thead{position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden}
  .matrix tr{padding:9px 12px;border-bottom:1px solid var(--line)}.matrix tr:last-child{border:0}.matrix td{padding:3px 0;border:0}
  .matrix td[data-label]::before{content:attr(data-label) "　";color:var(--muted);font-size:13.5px}
  #content>.stack>.tabs{display:flex;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch}
  #content>.stack>.tabs button{flex:0 0 auto;white-space:nowrap;padding-inline:13px}
  .flash-card .row:last-child button{flex:1 1 36%;min-height:46px}
  #brand .glyph{width:16px;height:16px}
}
@media(prefers-reduced-motion:no-preference){
  #ai-drawer:not([hidden]){animation:open-drawer .2s ease-out}
  @keyframes open-drawer{from{opacity:.35;transform:translateX(12px)}to{opacity:1;transform:none}}
  button,.gallery-card button,.providers button{transition:transform .15s ease-out,border-color .15s ease-out,box-shadow .15s ease-out}
  .gallery-card button:hover,.providers button:hover{transform:translateY(-2px)}
  .flash-answer{animation:reveal-answer .22s ease-out}
  @keyframes reveal-answer{from{opacity:.4;transform:translateY(-5px)}to{opacity:1;transform:none}}
}
@media print{
@page{size:A4;margin:16mm}
:root{color-scheme:light;font:11pt/1.55 sans-serif}body{color:#000;background:#fff}body>*{display:none!important}#print-view{display:block!important}
#print-view h1,#print-view h2,#print-view h3{break-after:avoid;margin:10pt 0 5pt}
#print-view p{orphans:3;widows:3;margin:0 0 7pt}#print-view table{width:100%;border-collapse:collapse;table-layout:fixed}
#print-view td,#print-view th{border:1px solid #777;padding:4pt;text-align:left}#print-view tr{break-inside:avoid}
#print-view thead{display:table-header-group}#print-view pre{white-space:pre-wrap}
}
"""

CSS += """
#layout.ai-visible{overflow-x:clip}
.quiz-card,.sync-strip{display:grid;gap:12px;min-inline-size:0;overflow-wrap:anywhere}
.quiz-card h2,.quiz-stats,.sync-strip p{margin:0}
.quiz-card h2{white-space:pre-line}
.quiz-card textarea{width:100%;min-inline-size:0}
.quiz-card details>p{padding:4px 12px 10px;white-space:pre-line}
.quiz-stats{display:flex;flex-wrap:wrap;gap:6px 14px;color:var(--muted);font-size:14px;font-variant-numeric:tabular-nums}
.quiz-stats span{white-space:nowrap}
small.qtype-pill{display:inline-flex;align-items:center;color:var(--violet);background:var(--violet-bg);
  border:1px solid transparent;border-radius:999px;padding:3px 10px;font-size:13px;font-weight:600;white-space:nowrap}
small.qtype-pill:is([data-type="识图题"],[data-type="识图与机制"]){color:var(--teal);background:var(--teal-bg)}
small.qtype-pill[data-type="简答题"]{color:var(--green);background:var(--green-bg)}
small.qtype-pill[data-type="选择题"],small.qtype-pill[data-type="填空题"]{color:var(--link);background:var(--wash)}
small.qtype-pill[data-type="判断题"]{color:var(--amber);background:var(--amber-bg)}
small.qtype-pill[data-type="论述与分析"]{color:var(--red);background:var(--red-bg)}
button.qtype-pill{color:var(--muted);background:var(--glass-card);border:1px solid var(--line);
  border-radius:999px;padding:6px 14px;min-height:38px;font-size:14px;font-weight:600;text-decoration:none;white-space:nowrap}
button.qtype-pill:hover:not(:disabled){color:var(--link);border-color:var(--ring-wait);background:var(--wash)}
button.qtype-pill[aria-pressed=true]{color:#fff;background:var(--accent-fill);border-color:transparent;
  text-decoration:none;box-shadow:var(--shadow-soft)}
.star-btn[aria-pressed=true]{color:var(--amber);background:var(--amber-bg);border-color:var(--amber-line)}
.sync-strip{padding:16px 18px;border:1px solid var(--glass-border);border-radius:16px;
  background:var(--glass-card);box-shadow:var(--shadow-soft)}
.sync-strip p{color:var(--muted);font-size:14px}
.memory-entry input[type=checkbox]{width:17px;height:17px;margin:0;cursor:pointer}
.mistake-row{display:flex;align-items:center;flex-wrap:wrap;gap:8px;padding:9px 12px;border-radius:12px;
  background:var(--sub);border:1px solid var(--line)}
.mistake-row button{background:transparent;border-color:transparent;padding:4px 8px;min-height:36px;text-align:left;flex:1 1 200px}
.mistake-row button:hover{color:var(--link);background:var(--glass-card)}
@media(max-width:768px){
  .sync-strip{margin-bottom:14px}
}
/* Review topics share the reader's existing light and dark surfaces. */
.topic-nav{display:grid;gap:3px;margin:3px 0 9px 9px;padding-inline-start:5px;border-inline-start:1.5px solid var(--line)}
#sidebar .topic-button{display:flex;align-items:center;min-width:0;font-size:14px}
.topic-button .glyph,.topic-shortcuts .glyph{flex:none}
#sidebar .topic-full .glyph{color:var(--link)}
#sidebar .topic-zero .glyph{color:var(--green)}
#sidebar .topic-cram .glyph{color:var(--teal)}
#sidebar .topic-concepts .glyph{color:var(--violet)}
#sidebar .topic-teacher .glyph{color:var(--amber)}
.topic-shortcuts .topic-teacher .glyph{color:var(--amber);background:var(--amber-bg);border-radius:5px}
#sidebar .topic-button[aria-current=page]{font-weight:700;box-shadow:inset 2px 0 var(--link)}
#sidebar .nav-point[aria-current=location]{background:var(--wash);color:var(--link);font-weight:650}
.topic-chapters{margin:5px 0 2px 14px;color:var(--muted);font-size:14px}
.hero .topic-shortcuts{grid-column:1/-1;grid-row:2;display:grid;gap:10px;padding:16px clamp(24px,4vw,50px);
  min-width:0;border-top:1px solid var(--glass-border)}
.topic-shortcuts .topic-button{display:inline-flex;align-items:center;gap:6px;border-radius:999px}
@container (max-width:650px){
  .hero .topic-shortcuts{grid-row:auto}
}
.topic-shortcuts .topic-teacher{color:var(--amber);background:var(--amber-bg);border-color:var(--amber-line)}
.teacher-card,.topic-chapter,.topic-compare{display:grid;gap:10px;min-width:0}
.teacher-card h3,.topic-chapter h3{margin:0;min-width:0}
.teacher-card .topic-chapter-link{color:var(--link);text-align:left}
.teacher-card .topic-chapter-link,.topic-chapter button{white-space:normal;overflow-wrap:anywhere}
.topic-excerpts summary{font-weight:650}
.topic-excerpts article,.topic-compare article{padding-block:10px;border-block-start:1px solid var(--line)}
.teacher-card p,.topic-excerpts p,.topic-compare p,.topic-chapter p{overflow-wrap:anywhere;white-space:pre-line}
.topic-chapter[data-topic]{border-inline-start:3.5px solid var(--ring)}
.topic-chapter[data-topic="cram"]{border-inline-start-color:#C62828}
.topic-chapter[data-topic="zero"]{border-inline-start-color:var(--green-line)}
.topic-chapter[data-topic="concepts"]{border-inline-start-color:var(--violet-line)}
:root[data-theme=dark] .topic-chapter[data-topic="cram"]{border-inline-start-color:#FF8A80}
.topic-title-btn{font-size:15.5px;font-weight:650;border-radius:11px;padding:7px 14px}
.state-badge{display:inline-flex;align-items:center;padding:3px 11px;border-radius:999px;font-size:13px;font-weight:600;
  color:var(--muted);background:var(--sub);white-space:nowrap}
.state-badge.mastered{color:var(--green);background:var(--green-bg)}
.state-badge.review{color:var(--amber);background:var(--amber-bg)}
.memo-list{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:minmax(0,1fr);gap:8px}
.memo-list.compact{gap:6px}
.memo-item{position:relative;padding:9px 13px 9px 26px;border-radius:11px;background:var(--surface);
  border:1px solid rgba(220,227,238,.75);line-height:1.78;color:var(--ink)}
:root[data-theme=dark] .memo-item{background:var(--surface);border-color:rgba(148,163,184,.16)}
.memo-item::before{content:"";position:absolute;left:11px;top:19px;width:6px;height:6px;border-radius:50%;background:#C62828}
:root[data-theme=dark] .memo-item::before{background:#FF8A80}
.topic-chapter[data-topic="zero"] .memo-item::before{background:var(--green-line)}
.topic-chapter[data-topic="concepts"] .memo-item::before,.concept-card .memo-item::before{background:var(--violet-line)}
.hl-term{color:var(--red);font-weight:700;letter-spacing:.01em}
.hl-red{color:var(--red);font-weight:700}
.hl-eq{color:var(--muted);font-weight:600}
.hl-sep{color:var(--muted);margin-inline:3px}
.hl-alert{color:var(--red);background:var(--red-bg);padding:0 4px;border-radius:5px;font-weight:700;
  -webkit-box-decoration-break:clone;box-decoration-break:clone}
.hl-quote{display:inline;color:var(--red);background:var(--red-bg);padding:1px 6px;border-radius:6px;font-weight:650;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.hl-unit{display:inline-block;white-space:nowrap;color:var(--link);background:var(--wash);padding:0 6px;border-radius:6px;
  font:600 13.5px/1.55 "Cascadia Code","JetBrains Mono",Consolas,monospace;margin-inline:2px;vertical-align:baseline}
.hl-note{color:var(--muted);font-size:14.5px}
:root[data-theme=dark] .hl-term,:root[data-theme=dark] .hl-red{color:#FF8A80}
:root[data-theme=dark] .hl-alert{color:var(--red);background:var(--red-bg)}
:root[data-theme=dark] .hl-quote{color:var(--red);background:var(--red-bg)}
.cloak-mode .memo-item{cursor:pointer}
.cloak-mode .hl-answer-zone,.cloak-mode .hl-unit,.cloak-mode .hl-note{color:transparent!important;background:var(--line)!important;border-radius:5px;user-select:none;transition:color .18s ease,background-color .18s ease}
.cloak-mode .hl-answer-zone *{color:transparent!important;background:transparent!important;border-color:transparent!important;box-shadow:none!important;user-select:none}
.cloak-mode .memo-item:hover .hl-answer-zone,.cloak-mode .memo-item.revealed .hl-answer-zone,
.cloak-mode .memo-item:hover .hl-answer-zone *,.cloak-mode .memo-item.revealed .hl-answer-zone *,
.cloak-mode .memo-item:hover .hl-unit,.cloak-mode .memo-item.revealed .hl-unit,
.cloak-mode .memo-item:hover .hl-note,.cloak-mode .memo-item.revealed .hl-note{color:revert!important;background:revert!important;border-color:revert!important;box-shadow:revert!important}
#cloak-toggle{border-radius:999px}
#cloak-toggle[aria-pressed=true]{color:var(--red);background:var(--red-bg);border-color:#F87171}
:root[data-theme=dark] #cloak-toggle[aria-pressed=true]{color:var(--red);background:var(--red-bg);border-color:#C46B6B}
@media(max-width:768px){
  #sidebar .topic-button,.topic-shortcuts .topic-button{min-height:44px}
  .hero .topic-shortcuts{grid-row:auto}
  .topic-shortcuts .row{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}
  .topic-shortcuts .topic-button{justify-content:center;padding-inline:6px;white-space:normal}
}
@media print{
  #print-view .print-fig{break-inside:avoid;margin:0 0 10pt;text-align:center}
  #print-view .print-fig img{display:block;max-width:100%;max-height:115mm;width:auto;height:auto;
    margin-inline:auto;object-fit:contain}
  #print-view figcaption{margin-top:4pt}
}
"""

CSS += """
.term-emphasis{color:var(--accent);font-weight:750}
.map-stage{position:relative;max-width:100%;border:1px solid var(--glass-border);border-radius:16px;cursor:grab;min-height:150px;overscroll-behavior:contain}
.map-stage:active{cursor:grabbing}
.map-track{display:table;min-width:100%;padding:22px;box-sizing:border-box}
.map-tree{position:relative;display:flex;align-items:center;gap:46px;width:max-content;min-width:100%;justify-content:center}
.map-branches,.map-leaves{list-style:none;padding:0;margin:0;display:grid;gap:14px}
.map-branch{display:flex;align-items:center;gap:46px}
.map-card{position:relative;z-index:1;padding:.6rem .75rem;border:1px solid var(--glass-border);border-radius:14px;background:var(--sub);color:var(--ink);overflow-wrap:anywhere}
.map-course{font-weight:800;max-width:12rem}
.map-chapter{width:clamp(240px,26vw,340px);flex-wrap:nowrap;align-items:center;border-inline-start:4px solid var(--accent)}
.map-chapter button:first-child{min-width:0;flex:1;text-align:left}
.map-chapter button:last-child{flex-shrink:0}
.map-chapter button:only-child{flex-shrink:1}
.map-leaf{min-width:210px;max-width:420px;text-align:left}
.map-key{border-inline-start:4px solid var(--accent)}
.map-wires{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.map-wires path{fill:none;stroke:var(--accent);stroke-width:1.7;opacity:.63}
.spotlight{animation:qimo-spotlight 2s ease-out;scroll-margin-top:100px;border-radius:12px}
@keyframes qimo-spotlight{0%,35%{outline:2px solid var(--ring);outline-offset:6px}100%{outline:2px solid transparent;outline-offset:6px}}
.save-status{display:block;font-weight:700}.save-card li+li{margin-top:.35rem}
.guide-grid{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,325px),1fr))}
.guide-card{min-width:0}.guide-card svg{display:block;width:100%;height:auto;margin-top:.8rem;border-radius:12px;background:var(--surface);color:var(--ink)}
.guide-card svg .diagram-card{fill:var(--glass-card);stroke:var(--accent)}
.guide-card svg text{fill:currentColor;font-family:'Microsoft YaHei',sans-serif}
.guide-card svg path{fill:none;stroke:var(--accent);stroke-width:2}
@media(prefers-reduced-motion:reduce){.spotlight{animation:none}}
"""

CSS += """
#annotation-tools{position:fixed;z-index:42;max-width:calc(100vw - 16px);padding:6px;background:var(--surface);border:1px solid var(--line);border-radius:12px;box-shadow:var(--shadow-soft)}
#annotation-tools[hidden]{display:none}
.mark-amber{--mark:#fce4a0;--mark-border:#aa6800}
.mark-mint{--mark:#a9eac8;--mark-border:#147852}
.mark-rose{--mark:#ffd0df;--mark-border:#b43163}
.mark-sky{--mark:#c5e4ff;--mark-border:#1361ae}
.reader-mark,#annotation-tools button[class^=mark-],.panel button[class^=mark-]{background:var(--mark);color:#19232d;border-color:var(--mark-border)}
.reader-mark{cursor:pointer;border-radius:.16em;padding:0 .03em;box-decoration-break:clone}
.cloak-mode .hl-answer-zone .reader-mark,.cloak-mode .hl-mask .reader-mark{color:inherit}
"""

CSS += """
.gallery-card.illustration{width:86%;max-width:100%;margin:16px auto;padding:12px}
.gallery-card.illustration.detail-wide,.gallery-grid .gallery-card.illustration{width:100%}
.illustration .picture-tools{justify-content:flex-end;margin-bottom:8px}
.illustration .picture-tools button{width:auto;max-width:100%;border:1px solid var(--line);padding:.45em .7em}
.illustration figcaption,#light-caption{justify-items:center;text-align:center;margin-top:8px}
.picture-stage{position:relative;display:table;width:fit-content;max-width:100%;margin:auto}
.picture-stage img,.gallery-grid .picture-stage img{display:block;width:auto;max-width:100%;height:auto;aspect-ratio:auto}
.detail-wide .picture-stage,.detail-wide .picture-stage img{width:100%}
.picture-layer{position:absolute;inset:0;pointer-events:none}

.picture-stage{isolation:isolate}
.picture-layer .picture-mark{position:absolute;pointer-events:auto;width:var(--mw);height:var(--mh);
  min-width:0;min-height:0;padding:0;left:var(--mx);top:var(--my);border:0;border-radius:3px;
  box-shadow:none;mix-blend-mode:multiply;background:var(--ink-wash)}
.picture-layer .picture-mark:hover,.picture-layer .picture-mark:focus-visible,.picture-layer .picture-mark[aria-pressed=true]{
  transform:none;background:var(--ink-wash);outline-offset:1px}
.picture-mark.mark-yellow{--ink-wash:rgba(254,240,138,.58)}
.picture-mark.mark-mint{--ink-wash:rgba(167,243,208,.52)}
.picture-mark.mark-pink{--ink-wash:rgba(251,207,232,.55)}
.picture-mark.mark-blue{--ink-wash:rgba(191,219,254,.58)}
:root[data-theme=dark] .picture-layer .picture-mark{mix-blend-mode:normal;opacity:.66}
.picture-note{display:none;position:absolute;z-index:6;left:var(--mx);top:min(calc(var(--my) + var(--mh) + 5px),84%);
  pointer-events:none;padding:6px 10px;background:var(--surface);color:var(--ink);border:1px solid var(--line);
  box-shadow:var(--shadow-soft);border-radius:8px;max-width:min(240px,100%);overflow-wrap:anywhere}
.picture-mark:is(:hover,:focus-visible,[aria-pressed=true])+.picture-note{display:block}
#lightbox{width:min(95vw,1060px)}
#light-scroll{max-height:62dvh;overflow:auto;overscroll-behavior:contain;background:var(--sub);border-radius:12px;cursor:grab}
#lightbox #light-stage{max-width:none;margin:auto}
#lightbox #light-image{max-height:none;max-width:none;width:100%;height:auto;pointer-events:none;user-select:none}
#light-tools{margin-block:8px}
#light-tools label{display:flex;align-items:center;gap:6px;max-width:100%}
#light-tools input[type=range]{width:clamp(78px,19vw,170px)}
@media(max-width:768px){.gallery-card.illustration{width:100%;padding:8px}.picture-tools button{font-size:.82rem}}
"""

CSS += """
@media print {
  @page{size:A4;margin:18mm 17mm}
  body.print-document>*{display:none!important}
  body.print-document>#print-view{display:block!important}
  #print-view{
    font-family:"Songti SC","Noto Serif CJK SC","Source Han Serif SC","STSong","SimSun","Times New Roman",serif;
    color:#14171f;line-height:1.72;font-size:10.8pt;
  }
  #print-view h1{
    font-family:"STZhongsong","Songti SC","Noto Serif CJK SC","SimSun",serif;
    font-size:21pt;color:#14171f;text-align:center;
    border-bottom:1.5pt solid #1c2029;padding-bottom:6pt;margin:4pt 0 14pt;
  }
  #print-view h2{
    font-family:"STZhongsong","Songti SC","Noto Serif CJK SC","SimHei",serif;
    font-size:15pt;color:#14171f;
    border-bottom:0.9pt solid #1d4ed8;padding-bottom:3.5pt;margin:16pt 0 7pt;
  }
  #print-view h3{
    font-family:"SimHei","HarmonyOS Sans SC","PingFang SC","Microsoft YaHei",sans-serif;
    font-size:12pt;color:#1d4ed8;margin:12pt 0 5pt;
  }
  #print-view p{
    text-indent:2em;text-align:justify;orphans:3;widows:3;margin:0 0 6.5pt;
  }
  #print-view p.print-source{
    text-indent:0;text-align:left;
    font-family:"KaiTi","STKaiti","FangSong",serif;
    font-size:9.2pt;color:#64748b;margin:0 0 6pt;
  }
  #print-view p.print-callout,#print-view blockquote{
    text-indent:0;text-align:justify;break-inside:avoid;
    font-family:"KaiTi","STKaiti","Songti SC",serif;
    font-size:10.2pt;color:#1e293b;background:#fff9ec;
    margin:7pt 0 9pt;padding:6pt 10pt;border-left:2.6pt solid #b3261e;
  }
  #print-view ul,#print-view ol{margin:4pt 0 8pt;padding-inline-start:1.9em}
  #print-view li{margin:2.5pt 0;text-align:justify}
  #print-view table{
    width:100%;border-collapse:collapse;table-layout:auto;margin:8pt 0 10pt;
    border-top:1.4pt solid #1c2029;border-bottom:1.4pt solid #1c2029;font-size:9.8pt;
  }
  #print-view th,#print-view td{border:0;border-bottom:0.4pt solid #cbd5e1;padding:5pt 6pt;text-align:left;vertical-align:top}
  #print-view thead th{
    font-family:"SimHei","Microsoft YaHei",sans-serif;
    background:#f3f0ea;border-bottom:0.9pt solid #1c2029;color:#14171f;
  }
  #print-view tbody tr:last-child td{border-bottom:0}
  #print-view figcaption{
    text-indent:0;text-align:center;
    font-family:"KaiTi","STKaiti",serif;font-size:9.2pt;color:#475569;margin-top:4pt;
  }
  #print-view strong{color:#1d4ed8}
  #print-view p.print-callout strong,#print-view blockquote strong{color:#b3261e}
}
"""

CSS += """
#content,.reading,.reading article,.callout{grid-template-columns:minmax(0,1fr)}
.callout{overflow-wrap:anywhere}
.reading .source-chip{white-space:normal;overflow-wrap:anywhere}
.filter,.filter select,.row>*{min-width:0;max-width:100%}
.picture-stage img{max-height:620px}
.detail-wide .picture-stage img{max-height:none}
.illustration figcaption .source-chip{justify-self:center}
.guide-tip{color:var(--muted)}
@media(max-width:768px){
  #brand .brand-name{min-width:0;overflow:hidden;text-overflow:ellipsis}
  #brand .glyph{flex:none}
  #topbar #save-html{padding-inline:8px}
  #topbar #brand{padding-inline:3px}
  .map-tree,.map-branch{gap:24px}
  .map-chapter{width:170px;padding:5px;gap:4px}
  .map-chapter button{padding:6px}
  .map-leaf{min-width:135px;max-width:195px}
  .picture-stage img{max-height:520px}
  .detail-wide .picture-stage img{max-height:none}
}
"""

CSS += """
.save-label-short,#ai-open .ai-open-icon{display:none}
.heading-icon{display:flex;align-items:center;gap:.38em}
.heading-icon>.glyph{width:.85em;height:.85em;color:var(--link);flex:none}
#save-copy{justify-self:start;align-self:start}
#light-caption .source-chip{justify-self:center}
@media(min-width:769px){
  #lightbox{width:min(94vw,1240px);max-width:min(94vw,1240px)}
  #light-scroll{max-height:69dvh}
}
@media(max-width:768px){
  #work{padding-bottom:calc(92px + env(safe-area-inset-bottom))}
  #ai-open{width:44px;height:44px;min-width:44px;min-height:44px;padding:0;right:12px;display:grid;place-items:center}
  #ai-open[hidden]{display:none}
  #ai-open .ai-open-icon{display:block;width:24px;height:24px}
  #ai-open .ai-open-label,.save-label{display:none}
  .save-label-short{display:inline}
  .map-tools{justify-content:flex-start;gap:5px;padding:6px 0}
  .map-tools button{padding-inline:9px;min-height:36px;font-size:13px}
  .map-tools output{font-size:13px;padding-inline:2px}
  .map-track{padding-inline:16px}
  .map-tree{min-width:0;justify-content:flex-start}
  .illustration .picture-tools{justify-content:flex-start;padding-inline-end:32px}
  .illustration .picture-tools button{padding-inline:.46em;font-size:.8rem}
  #content>.sync-strip h2,.save-card h2{max-width:calc(100% - 32px)}
  html{scroll-padding-bottom:92px}
}
"""

CSS += """
.companion-section{display:grid;gap:8px;border-bottom:1px solid var(--line);padding-block:10px 15px}
.companion-section h3,#receipt-area h3{font-size:1rem;margin:0}
#receipt-area{border:1px solid var(--line);background:var(--surface)}
#prompt{resize:vertical}.companion-section #copy-prompt{justify-self:start}
#ai-sites .providers button{display:flex;align-items:center;gap:5px;padding:6px 8px;border-radius:999px;justify-content:flex-start;box-shadow:none}
#ai-sites .provider-mark{flex:none;width:20px;height:20px;font-size:.78em}
.mobile-site-title{display:none}
#annotation-tools{gap:4px;box-shadow:var(--shadow)}
#annotation-tools button{min-height:36px;min-width:32px;padding:4px 7px;border-radius:8px;white-space:nowrap}
@media(max-width:768px){
  .dock-title{display:none}.mobile-site-title{display:block}
  #ai-drawer{max-height:min(82dvh,calc(100dvh - var(--bar)))}
  #ai-sites .providers{grid-template-columns:repeat(2,minmax(0,1fr))}
  #ai-sites .providers button{font-size:13px;white-space:nowrap}
}
"""

CSS += """
#palette-open{display:grid;place-items:center;min-width:40px;padding-inline:8px}
#palette-open .glyph{width:18px;height:18px}
#command-palette{width:min(92vw,620px);max-height:min(590px,85dvh);padding:16px;background:var(--surface);
  color:var(--ink);border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow)}
#command-palette::backdrop{background:#0f172a40}
#command-palette h2{font-size:1.1rem;margin:0}
#palette-input{width:100%;margin:8px 0}
#palette-results{display:grid;gap:5px;max-height:50dvh;overflow:auto;margin-block-start:5px}
#palette-results button{display:flex;align-items:center;gap:8px;text-align:left;flex-wrap:wrap;min-width:0}
#palette-results button[aria-selected=true]{background:var(--wash);border-color:var(--ring-wait)}
#palette-results button small:first-child{color:var(--link)}
#undo-toast{position:fixed;z-index:50;inset:auto auto max(14px,env(safe-area-inset-bottom)) 50%;
  transform:translateX(-50%);max-width:calc(100vw - 24px);width:max-content;padding:6px 10px;
  background:var(--surface);border:1px solid var(--line);border-radius:12px;box-shadow:var(--shadow)}
#undo-toast[hidden],.image-magnifier[hidden]{display:none}
#undo-toast button{color:var(--link);font-weight:700}
.image-magnifier{position:absolute;z-index:5;width:144px;height:144px;max-width:100%;max-height:100%;
  border-radius:50%;border:2px solid var(--surface);box-shadow:var(--shadow);background-repeat:no-repeat;pointer-events:none}
.sheet-handle{display:none}
.save-bento{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:14px}
.save-bento>.sync-strip{grid-column:1/-1}
#content[data-screen=overview]{grid-template-columns:minmax(0,2fr) minmax(0,1fr)}
#content[data-screen=overview]>:is(.hero,.primary-modules,.today-plan){grid-column:1/-1}
#content[data-screen=overview]>.panel{align-content:start}
.topic-shortcuts .topic-button{background:var(--surface)}
#content[data-screen=overview] .overview-exams,#content[data-screen=overview] .overview-recents{min-width:0}
@media (hover:hover) and (pointer:fine){
  .illustration .picture-toggle,.illustration .picture-tools button:last-child,#copy-prompt{opacity:.76}
  .illustration:hover .picture-tools button,.illustration:focus-within .picture-tools button,
  #ai-question:hover #copy-prompt,#ai-question:focus-within #copy-prompt{opacity:1}
  .topic-shortcuts .topic-button:hover,.guide-card:focus-within{border-color:var(--ring-wait);box-shadow:var(--shadow)}
}
@media(max-width:768px){
  #content[data-screen=overview],.save-bento{grid-template-columns:minmax(0,1fr)}
  .save-bento h2{max-width:calc(100% - 32px)}
  #sidebar .sheet-handle,.sheet-handle{display:block;min-height:34px;width:100%;padding:0;border:0;
    background:transparent;border-radius:14px 14px 0 0;text-align:center}
  .sheet-handle::after{content:'';display:block;width:38px;height:4px;border-radius:99px;background:var(--line);margin:auto}
  #sidebar .sheet-handle{position:sticky;top:0;background:var(--drawer);z-index:1}
  #image-magnifier-toggle{display:none}
  #content>.stack>.tabs,.topic-shortcuts .row{display:flex;flex-wrap:nowrap;overflow-x:auto;scroll-snap-type:x mandatory;padding-block:4px}
  #content>.stack>.tabs button,.topic-shortcuts .topic-button{scroll-snap-align:start;flex:0 0 auto}
  #topbar #palette-open{min-width:33px;padding-inline:5px}
  #topbar .bar-end{gap:4px}
}
@media(prefers-reduced-motion:no-preference){
  #topbar::after{transition:width .18s linear}
  .map-stage .map-leaves,.flash-answer,#command-palette[open]{animation:sheet-fade .2s cubic-bezier(.22,1,.36,1)}
  @keyframes sheet-fade{from{opacity:.4;transform:translateY(4px)}to{opacity:1;transform:none}}
  @media(hover:hover) and (pointer:fine){
    .topic-shortcuts .topic-button:hover{transform:translateY(-1px)}
    .picture-tools button,#copy-prompt{transition:opacity .18s cubic-bezier(.22,1,.36,1)}
  }
  @media(max-width:768px){
    #ai-drawer:not([hidden]),#sidebar:not([hidden]){animation:sheet-enter .22s cubic-bezier(.22,1,.36,1)}
    @keyframes sheet-enter{from{opacity:.65;transform:translateY(20px)}to{opacity:1;transform:none}}
  }
}
"""

CSS += """
#save-copy,#share-progress{min-height:44px;padding:7px 13px;border-radius:12px;font-size:1rem}
#palette-results button[aria-selected=false]{border-color:var(--line);background:var(--surface)}
#palette-results button[aria-selected=true]{border-color:var(--ring);background:var(--wash)}
body:has(dialog[open]) #ai-open{visibility:hidden}
@media(min-width:769px){#annotation-tools{flex-wrap:nowrap;width:max-content;max-width:calc(100vw - 16px)}}
@media(max-width:768px){
  .topic-shortcuts{position:relative}
  .topic-shortcuts .row{scrollbar-width:none;padding-inline-end:15px}
  .topic-shortcuts .row::-webkit-scrollbar{display:none}
  .topic-shortcuts::after{content:'';position:absolute;inset:auto 12px 12px auto;width:38px;height:54px;
    background:linear-gradient(to right,transparent,var(--surface) 82%);pointer-events:none}
  #ai-drawer .drawer-body{gap:10px;padding:10px 14px 18px}
  #ai-drawer .companion-section{padding-block:6px 10px;gap:6px}
  #ai-drawer #prompt{min-height:60px;max-height:76px}
  #study-actions{gap:5px;width:100%}
  #study-actions .row{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));width:100%;gap:5px}
  #study-actions button{min-height:32px;padding:4px 7px;font-size:12px;text-align:center}
}
"""

CSS += """
.quiz-numbers{gap:6px}
.quiz-numbers button{min-width:36px;min-height:36px;padding:4px;border-radius:50%;background:var(--sub)}
.quiz-numbers button[data-status=answered]{background:var(--wash);color:var(--link);border-color:var(--ring)}
.quiz-numbers button[data-status=pass]{background:#e8f5ee;color:#135c36;border-color:#71ad8e}
.quiz-numbers button[data-status=miss]{background:var(--red-bg);color:var(--red);border-color:var(--red-line)}
.quiz-card{scroll-margin-top:calc(var(--bar) + 10px)}
.quiz-inputs{display:grid;gap:8px;min-inline-size:0;padding:0;margin:0;border:0}
.quiz-inputs legend{color:var(--muted);padding:0 0 6px;font-weight:600}
.quiz-option,.quiz-blank{display:flex;align-items:center;gap:8px;padding:8px 12px;border:1px solid var(--line);
  border-radius:10px;background:var(--surface);min-height:44px;min-width:0}
.quiz-option input{flex:none;margin:0;accent-color:var(--accent)}
.quiz-option:has(input:checked){background:var(--wash);border-color:var(--ring)}
.quiz-option[data-verdict=pass],.quiz-feedback[data-verdict=pass]{background:#e8f5ee;color:#135c36;border-color:#71ad8e}
.quiz-option[data-verdict=miss]{background:var(--red-bg);color:var(--red);border-color:var(--red-line)}
.quiz-feedback[data-verdict=miss]{background:var(--red-bg);color:var(--ink);border-color:var(--red-line)}
.quiz-feedback[data-verdict=miss] h3{color:var(--red)}
:root[data-theme=dark] .quiz-option[data-verdict=pass],:root[data-theme=dark] .quiz-feedback[data-verdict=pass]{
  background:#193229;color:#c3e6d1;border-color:#639a7a}
.quiz-blank{flex-wrap:wrap}.quiz-blank input{flex:1;min-width:120px}
.quiz-feedback{border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.quiz-feedback h3,.quiz-sheet h2{margin:0}
.quiz-correct{color:#135c36}.quiz-incorrect{color:var(--red)}
:root[data-theme=dark] .quiz-correct{color:#c3e6d1}
.format-item{padding-block:12px;border-top:1px solid var(--line);display:grid;gap:8px}
.format-item h3{margin:0}.format-item button{justify-self:start}
"""

CSS += """
#ai-companion{position:sticky;top:var(--bar);z-index:9;height:calc(100dvh - var(--bar));min-width:0;
  border-left:1px solid var(--line);background:var(--surface);display:grid;grid-template-rows:auto minmax(0,1fr)}
#ai-frame-host,#ai-frame-host iframe{width:100%;height:100%;display:block;border:0;background:white}
.companion-toolbar{display:grid;gap:6px;padding:9px 11px;border-bottom:1px solid var(--line);font-size:14px}
.companion-toolbar .row{gap:6px}
.companion-toolbar a{display:inline-flex;align-items:center;justify-content:center;min-height:36px;padding:6px 11px;
  border:1px solid var(--line);border-radius:10px;background:var(--surface);color:var(--link);text-decoration:none}
.companion-toolbar a:hover{border-color:var(--ring);background:var(--wash)}
#ai-frame-sites [aria-pressed=true],#ai-sites .providers button[aria-pressed=true]{background:var(--wash);border-color:var(--ring);color:var(--link)}
#ai-resize{position:absolute;z-index:2;top:0;bottom:0;left:0;width:8px;cursor:ew-resize;touch-action:none}
#ai-resize::after{content:'';position:absolute;top:50%;left:2px;width:4px;height:44px;transform:translateY(-50%);
  border-radius:999px;background:#94a3b8;transition:background-color .16s ease}
:root[data-theme=dark] #ai-resize::after{background:#64748b}
#ai-resize:is(:hover,:focus-visible){background:transparent}
 #ai-resize:is(:hover,:focus-visible)::after{background:#2563eb}
.provider-external{color:var(--muted);font-size:.8em;margin-left:auto}
.quiz-hits{color:#146344}
:root[data-theme=dark] .quiz-hits{color:#96d7b5}
@media(min-width:1024px){
  #layout.ai-embedded{--frame:clamp(360px,var(--ai-frame-width,440px),min(680px,53vw));--middle:260px;
    grid-template-columns:180px minmax(0,1fr) var(--middle) var(--frame);overflow-x:visible}
  #layout.ai-embedded.no-nav{grid-template-columns:minmax(0,1fr) var(--middle) var(--frame)}
  #layout.ai-embedded.ai-folded{--middle:0px}
  #layout.ai-folded #ai-drawer{visibility:hidden}
  #layout.ai-embedded #work{padding-inline:clamp(12px,2vw,26px)}
  #layout.ai-embedded .drawer-body{padding-inline:12px}
  #layout.ai-embedded #ai-drawer>.panel-head{display:grid;grid-template-columns:1fr auto;padding:10px 12px;gap:6px}
  #layout.ai-embedded #ai-drawer>.panel-head h2{grid-column:1/-1;white-space:nowrap}
  #layout.ai-embedded #ai-fold{justify-self:start}
  #layout.ai-embedded .providers{grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}
  #layout.ai-embedded .providers button{padding-inline:7px;gap:3px;white-space:nowrap;border-radius:12px}
}
@media(min-width:769px) and (max-width:1023px){
  #layout.ai-visible{grid-template-columns:262px minmax(0,1fr)}
  #layout.ai-visible.no-nav{grid-template-columns:minmax(0,1fr)}
  #ai-drawer{position:fixed;inset:auto 0 0;max-height:82dvh;height:auto;border-radius:18px 18px 0 0}
  #overlay:not([hidden]){display:block}
}
@media(max-width:1023px){.dock-title{display:none}.mobile-site-title{display:block}}
"""

CSS += """
#ai-companion .companion-toolbar{padding-left:16px}
#ai-frame-host{padding-left:8px;background:var(--surface)}
#ai-resize{background:var(--sub)}
#ai-resize:is(:hover,:focus-visible){background:var(--wash)}
:root[data-theme=dark] #ai-resize:is(:hover,:focus-visible)::after{background:#2563eb}
#ai-sites .providers{grid-template-columns:repeat(2,minmax(0,1fr))}
#ai-sites .provider-button,#ai-frame-sites .provider-button,#sites .provider-button{
  display:flex;align-items:center;gap:5px;white-space:nowrap;overflow-wrap:normal;word-break:normal;
  line-height:1.25;padding:7px 8px;min-height:42px;border-radius:12px;font-size:13px}
#ai-frame-sites .provider-button{min-height:34px;padding:5px 7px}
#ai-sites .provider-mark,#ai-frame-sites .provider-mark{display:grid;place-items:center;flex:0 0 18px;
  width:18px;height:18px;border-radius:5px;background:transparent;color:var(--link);overflow:hidden}
#ai-sites .provider-icon,#ai-frame-sites .provider-icon{display:block;width:18px;height:18px;
  object-fit:contain;border-radius:4px}
:root[data-theme=dark] .provider-mark[data-light-bg="1"]{background:#fff;padding:1px;border-radius:5px}
.provider-group-label{font-size:.84rem;color:var(--muted);margin:12px 0 6px}
#study-actions{display:grid;justify-items:start;gap:7px;min-width:0}
#study-actions .row{gap:7px}
#study-actions button{min-height:36px;text-align:left;font-size:.83rem;padding:6px 9px}
#ai-status{display:block;margin-top:8px}
#sites .provider-button{max-width:100%;overflow:hidden;text-overflow:ellipsis}
"""

CSS += """
@media(max-width:1023px){
  #ai-companion{position:fixed;inset:var(--bar) 0 0 auto;width:min(100%,600px);
    height:calc(100dvh - var(--bar));z-index:10}
  #layout.ai-embedded #ai-drawer{visibility:hidden}
  #ai-resize,#ai-expand{display:none}
  #ai-companion .companion-toolbar{padding:8px 10px}
  #ai-frame-host{padding-left:0}
  body:has(#ai-companion:not([hidden])) #notice{z-index:11}
}
"""

CSS += """
.primary-module-nav{font-weight:700;color:var(--link)}
.module-switch{gap:5px;width:fit-content;max-width:100%;padding:4px;border:1px solid var(--line);border-radius:13px;background:var(--sub)}
.module-switch button{border:0;border-radius:9px}
.module-switch [aria-pressed=true]{background:var(--surface);box-shadow:0 1px 3px #1d4ed822}
.study-guidance{border:1px solid var(--line);border-inline-start:3px solid var(--accent);border-radius:12px;padding:10px 13px;background:var(--surface)}
.study-guidance h4{margin:0 0 5px;color:var(--link)}
.study-guidance .row{justify-content:space-between;align-items:start;padding:5px 0}
.study-guidance p{flex:1 1 190px}
.study-guidance button{min-height:36px}
.guided-split{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(240px,1fr);gap:16px}
.study-arts{display:grid;gap:10px;align-content:start}
.study-art{padding:10px;border:1px solid var(--line);border-radius:12px;background:var(--surface)}
.study-art-badge{justify-self:start;color:var(--link);font-size:.8rem}
.study-art-zoom{display:block;width:100%;padding:0;border:0;border-radius:8px;background:#fff;overflow:hidden}
.study-art img{display:block;width:100%;height:auto;max-height:280px;object-fit:contain;border-radius:8px}
.study-art figcaption{text-align:left}
.study-hook{color:var(--link);font-size:.86rem!important}
.coverage-appendix,.coverage-source{min-width:0}
.coverage-source{border-top:1px solid var(--line);padding:7px 0}
.coverage-source p{max-height:35dvh;overflow:auto}
@media(max-width:680px){
  .guided-split{grid-template-columns:minmax(0,1fr)}
}
"""

CSS += """
#more-study-actions{width:100%}
#more-study-actions .row{padding-top:6px}
#study-actions .primary-ai-actions{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));width:100%;gap:8px}
#study-actions .primary-ai-actions button,#study-actions #copy-prompt{width:100%;justify-self:stretch;justify-content:center;text-align:center}
#study-actions .primary-ai-actions button{white-space:nowrap}
#domestic-extra{margin-top:6px}
#ai-sites #domestic-extra button{min-height:42px;gap:3px}
#domestic-extra .provider-external{font-size:10px;border:1px solid var(--line);border-radius:4px;padding:2px 3px;margin-left:auto}
#layout.ai-embedded #domestic-extra button{padding-inline:4px;font-size:11px}
#ai-drawer #ai-status:not([hidden]){display:block}
"""

CSS += """
#timer-clock,.qtype-pill,.format-tab,.quiz-numbers,.quiz-stats,.quiz-progress-dock,
#quiz-score,.card-progress,.handout-table{font-variant-numeric:tabular-nums}
.essay-card,.recall-card,.classification-card,.callout{border-radius:var(--radius)}
.quiz-numbers button,.format-tab{border-radius:var(--pill-radius)}
.tabs .format-tab{flex:0 1 auto}
.format-item .picture-stage,.format-item .detail-wide .picture-stage{width:fit-content;max-width:100%}
.format-item .picture-stage img,.format-item .detail-wide .picture-stage img{width:auto;max-width:100%;max-height:460px;object-fit:contain;border-radius:8px}
.quiz-diagram-layout{grid-template-columns:minmax(0,1fr);gap:16px;border:0;border-block-start:1.5px solid var(--rule-strong);
  border-radius:0;background:transparent;box-shadow:none;padding:20px 0}
.quiz-question-head,.quiz-response{display:grid;gap:12px;min-inline-size:0;align-content:start}
.quiz-diagram-layout>.quiz-figure{inline-size:100%;min-inline-size:0;margin:0;padding:clamp(8px,1vw,14px);
  align-self:start;border:0;border-radius:var(--panel-radius);box-shadow:var(--shadow)}
.quiz-figure .picture-stage{inline-size:fit-content;max-inline-size:100%;justify-self:center}
.quiz-figure .picture-stage img{inline-size:auto;max-inline-size:100%;max-height:500px;object-fit:contain;border-radius:8px}
.quiz-figure figcaption{font-size:.8rem}
.quiz-figure .picture-tools{justify-content:space-between;align-items:center}
.quiz-figure .picture-tools button{width:auto}
@media screen and (min-width:960px){
  .quiz-diagram-layout{grid-template-columns:minmax(0,1fr) minmax(min(330px,45%),.92fr);
    grid-template-areas:"question image" "response image";align-items:start;gap:12px clamp(16px,2vw,28px)}
  .quiz-question-head{grid-area:question}
  .quiz-response{grid-area:response}
  .quiz-diagram-layout>.quiz-figure{grid-area:image;position:sticky;top:calc(var(--bar) + var(--quiz-dock-height, 0px) + 14px)}
}
@container (max-width:550px){
  .quiz-diagram-layout{grid-template-columns:minmax(0,1fr);grid-template-areas:none}
  .quiz-diagram-layout>:is(.quiz-question-head,.quiz-response,.quiz-figure){grid-area:auto;position:static}
}
.picture-stage img,.study-art img{outline:1px solid var(--image-outline);outline-offset:-1px}
.handout-table th{white-space:nowrap}
.module-switch button:not([aria-pressed=true]){background:transparent}
:root[data-theme=dark] .picture-tools button[aria-pressed=true]{color:var(--link)}
@media(max-width:767px){input,select,textarea,#export-source{font-size:max(16px,1rem)}}
"""

HANDOUT_CSS += """
#ask-selection,#highlight-selection {
  position:fixed;z-index:42;min-height:36px;padding:.35em .88em;border-radius:999px;white-space:nowrap;
  font:600 .875rem/1.25 var(--font-sans);width:max-content;
}
#ask-selection {
  color:#F8FAFC;background:#14171F;border:1px solid rgba(255,255,255,.16);
  box-shadow:0 8px 24px -6px rgba(15,23,42,.38),0 0 0 1px rgba(20,23,31,.25);
}
#ask-selection:hover {background:#232836;color:#fff}
:root[data-theme=dark] #ask-selection {background:#1D2230;border-color:rgba(255,255,255,.22)}
#ask-selection span {font-size:.82em;margin-inline-end:.2em;color:#93C5FD}
#highlight-selection {color:var(--ink);border:1px solid var(--glass-ring);box-shadow:var(--shadow)}
#ask-selection[hidden],#highlight-selection[hidden] {display:none}
#ask-selection:focus-visible,#highlight-selection:focus-visible {
  outline:2px solid var(--link);outline-offset:2px;
}
@media(pointer:coarse) {
  #ask-selection,#highlight-selection,#annotation-tools button {min-height:44px}
}
@media(prefers-reduced-motion:no-preference) {
  #ask-selection:not([hidden]) {animation:selection-in 120ms ease-out}
  @keyframes selection-in {from {opacity:0} to {opacity:1}}
}
@media print {
  #ask-selection,#highlight-selection {display:none!important}
}
"""

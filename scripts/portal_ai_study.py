"""Study context, private-text filtering and local export for the companion."""

JS = r"""
function privateStudyText(value) {
  let text=readableSources(value);
  // Normalize encoded paths before redaction. Invalid URL escapes remain literal.
  for (let pass=0;pass<2;pass++) {
    text=text.replace(/(?:%[a-f\d]{2})+/gi,part=>{
      try{return decodeURIComponent(part);}catch{return part;}
    });
  }
  const localKey=readLocal(legacyDirectKey)?.key;
  if (typeof localKey==='string'&&localKey.trim()) text=text.replaceAll(localKey,'[已隐去]');
  const withoutPaths=text.replace(/(?:file:\s*\/{1,3}|(?<![\w])[a-z]:[\\/]|\\\\(?:[?.]\\)?|(?<![\w:/])\/\/(?=[\w.-]+\/))[^\r\n"'<>|，。；、）】]*|(?<![^\s（(\[=：:『「])\/(?=[\p{L}._~-])(?:[^\s"'<>|，。；、（）【】]+)(?:[ \t]+[^\r\n"'<>|，。；、（）【】]+\.[a-z\d]{1,8}(?=$|[\s，。；、]))?/giu,'[本机路径已隐去]');
  return plain(withoutPaths)
    .replace(/\b(?:sk-[\w-]{12,}|(?:bearer\s+)[\w.-]{12,})\b/gi,'[已隐去]')
    .replace(/(?:api[_ -]?key|access[_ -]?token|密钥)\s*[:=：]\s*[\w.-]+/gi,'[已隐去]')
    .replace(/note[b]ooklm/gi,'学习助手').replace(/\*{2,}/g,'').trim();
}
const studyList=entries=>entries.filter(Boolean).map(line=>'- '+line).join('\n');
const studyLabel=chapter=>chapter.title;
const studyMastery=chapter=>states[mastery(chapter)]||'未学';
const studyChapter=id=>course.chapters.find(row=>row.id===id&&!row.gallery);
function studyProgress(chapter,snapshot,options={}) {
  const forChapter=id=>chapter?id===chapter.id:true;
  const short=options.short;
  const limit=rows=>short?rows.slice(0,8):rows;
  const wrong=limit(allQuizzes.filter(q=>forChapter(q.chapter)&&snapshot.quizzes[q.id]?.value==='miss'));
  const cards=limit(course.cards.filter(card=>forChapter(card.chapter)&&(
    snapshot.stars[card.id]?.value===true||snapshot.cards[card.id]?.value==='again')));
  const quizStars=limit(allQuizzes.filter(q=>forChapter(q.chapter)&&snapshot.stars[q.id]?.value===true));
  const marks=limit(Object.values(snapshot.annotations).filter(a=>!a.deleted&&a.kind==='text'&&forChapter(a.chapterId)));
  const notes=limit((options.memories||Object.values(snapshot.receipts).filter(n=>!n.deleted&&forChapter(n.unit)))
    .filter(n=>options.memories||!['已标星闪卡','没熟闪卡'].includes(n.provider)));
  const contextual=id=>chapter?'':(studyChapter(id)?.title||'课程笔记')+' · ';
  return {
    wrong:studyList(wrong.map(q=>{
      const saved=snapshot.quizzes[q.id];
      const score=Number.isFinite(saved.score)?'，本题得分 '+Math.round(saved.score*100)+'%':'';
      const explanation=q.explanation||q.hint;
      return contextual(q.chapter)+q.q+score+(q.a?'｜参考答案：'+q.a:'')+(explanation?'｜解析：'+explanation:'');
    })),
    cards:studyList(cards.map(card=>{
      const status=[snapshot.stars[card.id]?.value?'标星':'',snapshot.cards[card.id]?.value==='again'?'待复盘':''].filter(Boolean);
      return contextual(card.chapter)+'['+status.join('、')+'] '+card.title+(card.fullAnswer?'｜'+card.fullAnswer:'');
    }).concat(quizStars.map(q=>contextual(q.chapter)+'[标星试题] '+q.q+(q.a?'｜'+q.a:'')))),
    marks:studyList(marks.map(mark=>contextual(mark.chapterId)+'「'+mark.text+'」'+(mark.note?'｜批注：'+mark.note:''))),
    notes:studyList(notes.map(note=>contextual(note.unit)+(note.conclusion||note.mastered||note.raw)+
      (note.stuck?'｜仍易错：'+note.stuck:'')))
  };
}
function studyMaterial(chapter) {
  const output=['## '+studyLabel(chapter)];
  for(const [label,value] of [['三句话梳理',chapter.intro],['本章要点',chapter.summary],
    ['本章必背',chapter.must],['考前速背',chapter.cram]]) if(value) output.push('### '+label,value);
  for(const section of chapter.full) {
    output.push('### '+(section.heading||'精读材料'));
    if(section.body) output.push(section.body);
    if(section.points.some(Boolean)) output.push(studyList(section.points));
    if(section.source) output.push('出处：'+section.source);
    if(section.warn) output.push('易错提醒：'+section.warn);
    for(const ref of section.pictures) {
      const picture=course.pictures[ref.id];
      if (!picture) continue;
      const caption=ref.caption&&ref.caption!==ref.id?ref.caption:picture.caption;
      output.push('- 插图：'+(caption||'教材配图')+(picture.source?'｜出处：'+picture.source:''));
    }
  }
  for(const term of chapter.concepts||[]) {
    const answer=term.definition||term.answer||term.body||term.fullAnswer;
    if(term.title&&answer) output.push('- 核心概念 '+term.title+'：'+answer);
  }
  if(chapter.warn?.some(Boolean)) output.push('### 易错排雷',studyList(chapter.warn));
  for(const conflict of chapter.conflicts||[]) {
    const note=[conflict.topic,conflict.slide_view,conflict.book_view,conflict.exam_advice].filter(Boolean);
    if(note.length) output.push('- 课堂口径对照：'+note.join('｜'));
  }
  return output.join('\n\n');
}
function questionReference(context) {
  if (!context) return '';
  const chapter=studyChapter(context.id);
  const notes=Array.isArray(context.memories)?context.memories.map(note=>note.raw).filter(Boolean):[];
  return [chapter?'章节：'+plain(studyLabel(chapter)):'',context.excerpt?context.kind+'：\n'+context.excerpt:'',
    ...notes].filter(Boolean).join('\n\n');
}
function buildPrompt() {
  const question=by('prompt').value;
  return [question.trim()?question:'',questionReference(requestContext)].filter(Boolean).join('\n\n');
}
function studyBundle(chapter=null) {
  const chapters=chapter?[chapter]:course.chapters.filter(row=>!row.gallery);
  const snapshot=exportState(),progress=studyProgress(chapter,snapshot);
  timerStats();
  const timer=by('timer-stats').textContent;
  const scope=chapter?'当前章节资料':'完整复习总册';
  const time=new Intl.DateTimeFormat('zh-CN',{dateStyle:'medium',timeStyle:'short'}).format(new Date());
  const status=Object.keys(states).map(key=>states[key]+' '+chapters.filter(row=>mastery(row)===key).length+' 章').join(' · ');
  const review=chapters.map(row=>studyLabel(row)+'｜'+studyMastery(row)+'｜已标为复习 '+row.full.filter(s=>snapshot.checks[s.checkKey]?.value===true).length+'/'+row.full.length+' 节');
  const theme={light:'亮色',dark:'暗夜',system:'跟随系统'}[preference('theme')];
  return privateStudyText([
    '# '+course.course+(chapter?' · 本章与复习进度':' · 全书与复习进度'),
    buildPrompt(),
    '# 课程概览与实时复习进度',course.subtitle,
    '## 章节掌握度\n'+status+'\n'+studyList(review),
    '## 今日番茄专注\n'+timer,
    '## 阅读设置\n字号 '+preference('font')+'px · 行距 '+preference('line')+' · 桌面阅读栏 '+preference('width')+'px · '+theme,
    '## 章节自测错题\n'+(progress.wrong||'暂无错题'),
    '## 标星与待复盘闪卡\n'+(progress.cards||'暂无标星或待复盘闪卡'),
    '## 荧光笔高亮与批注\n'+(progress.marks||'暂无划线或批注'),
    '## 复习笔记\n'+(progress.notes||'暂无笔记'),
    '# '+scope,...chapters.map(studyMaterial)
  ].filter(Boolean).join('\n\n'));
}
function activeStudyChapter() {
  return studyChapter(requestContext?.id)||studyChapter(current()?.id)||course.chapters.find(ch=>!ch.gallery);
}
async function copyStudyBundle(chapter=null) {
  const text=studyBundle(chapter), label=chapter?'本章内容与进度':'全书与全部进度';
  const copied=await copyPrompt(text);
  const length=new Intl.NumberFormat('zh-CN').format([...text].length);
  if(!copied) {notice('浏览器未允许复制。可保存进度并下载资料。');return;}
  notice('已复制'+label+'，约 '+length+' 字'+(chapter?'。去对话框粘贴即可。':'。可在需要时粘贴。'));
}
function paintBundleSize() {
  const chapter=studyChapter(requestContext?.id);
  const approx=new Intl.NumberFormat('zh-CN').format(studyBundle().length);
  by('study-bundle-size').textContent='全书正文与进度约 '+approx+' 字'+(chapter?'':'。进入章节后可只打包本章。');
  by('save-chapter-bundle').disabled=!chapter;
}
async function saveStudyProgress(withFile=false,chapter=null) {
  const local=setLocal(storageKey,state);
  await persist();
  const saved=local||storageMessage.startsWith('已自动保存在');
  if (!withFile) {
    notice(saved?'已保存当前进度。':'浏览器无法保存进度。请下载备份文件。');
    return;
  }
  const data=studyBundle(chapter);
  const base=privateStudyText(course.course).replace(/[<>:"/\\|?*]/g,'_')||'课程';
  download(new Blob([data],{type:'text/markdown;charset=utf-8'}),base+(chapter?'-本章与复习进度-':'-全书与复习进度-')+exportStamp()+'.md');
  notice(saved?'进度已保存，已下载 .md 资料文件，可拖进 AI 对话框。':
    '本机未能保存进度，已下载含当前进度的 .md 资料文件。');
}
"""

"""Native browser Markdown readers and OOXML exporters for the offline portal."""

JS = r"""
const encoder = new TextEncoder();
const xml = value => String(value).replace(/[^\u0009\u000A\u000D\u0020-\uD7FF\uE000-\uFFFD\u{10000}-\u{10FFFF}]/gu, '')
  .replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'})[c]);
const inlineEntities = value => value.replace(/&(lt|gt|amp|quot|apos|nbsp|#39);/g,
  (_, key)=>({lt:'<',gt:'>',amp:'&',quot:'"',apos:"'",nbsp:' ', '#39':"'"})[key]);
const bits = value => {
  const text=inlineEntities(String(value)).replace(/!?\[([^\]\n]+)\]\([^)\n]*\)/g,'$1');
  const tokens=/(\*\*\*([^*\n]+)\*\*\*|\*\*([^*\n]+)\*\*|__([^_\n]+)__|\*([^*\n]+)\*|\x60([^\x60\n]+)\x60)/g;
  const runs=[];
  let offset=0;
  const literal=part=>part.replace(/\\([\\_|#])/g,'$1')
    .replace(/\\?\*{2,}|(?<![\p{L}\p{N}])\\?\*(?![\p{L}\p{N}])/gu,'');
  for (const match of text.matchAll(tokens)) {
    if (match.index>offset) runs.push({text:literal(text.slice(offset,match.index))});
    runs.push({text:match.slice(2).find(part=>part!==undefined),bold:!!(match[2]||match[3]||match[4]),
      italic:!!(match[2]||match[5]),code:!!match[6]});
    offset=match.index+match[0].length;
  }
  if (offset<text.length) runs.push({text:literal(text.slice(offset))});
  return runs;
};
const plain = value => bits(value).map(run => run.text).join('');

const imageLink = /!\[([^\]\r\n]*)\]\((qimo-asset:\/\/[\w.-]+|data:image\/[^)\s]+)\)/gi;
const imageFence = /^\s*(\x60{3,}|~{3,})/;
function pictureFor(link) {
  const id=course.assetAliases?.[link.slice('qimo-asset://'.length)];
  return link.startsWith('qimo-asset://')&&own(course.pictures,id)?course.pictures[id]:null;
}
function imageSource(link) {
  if (link.startsWith('qimo-asset://')) link=pictureFor(link)?.src||'';
  return /^data:image\/(?:png|jpeg|gif|webp|bmp|svg\+xml|avif|x-icon|vnd\.microsoft\.icon)(?:;charset=[\w-]+)?(?:;base64)?,[^\s]*$/i.test(link) ? link : '';
}
function imageMarkdown(source,resolve=false) {
  let fence='';
  return source.replace(/\r\n?/g,'\n').split('\n').map(line=>{
    const code=line.match(imageFence);
    if (fence) {
      if (line.trim().startsWith(fence)) fence='';
      return readableSources(line);
    }
    if (code) {fence=code[1];return line;}
    let output='', offset=0;
    for (const match of line.matchAll(imageLink)) {
      const [,alt,link]=match, caption=plain(readableSources(alt))||'原图';
      output+=readableSources(line.slice(offset,match.index));
      if (resolve) {
        const src=imageSource(link);
        output+=src?'!['+caption+']('+src+')':'[插图：'+caption+']';
      } else output+='!['+caption+']('+link+')';
      offset=match.index+match[0].length;
    }
    return output+readableSources(line.slice(offset));
  }).join('\n');
}
function imageLines(source) {
  let fence='';
  return imageMarkdown(source).split('\n').flatMap(line=>{
    if (fence) {
      if (line.trim().startsWith(fence)) fence='';
      return [line];
    }
    const code=line.match(imageFence);
    if (code) {fence=code[1];return [line];}
    let offset=0;
    const parts=[];
    for (const match of line.matchAll(imageLink)) {
      const [,caption,link]=match;
      if (match.index>offset) parts.push(line.slice(offset,match.index));
      parts.push({kind:'image',text:caption,src:imageSource(link),wide:pictureFor(link)?.layout==='detail-wide'});
      offset=match.index+match[0].length;
    }
    if (offset<line.length || !parts.length) parts.push(line.slice(offset));
    return parts;
  });
}
async function officeImages(blocks) {
  const cache=new Map();
  async function decode(src) {
    const image=new Image();
    image.src=src;
    await image.decode();
    let {naturalWidth:width,naturalHeight:height}=image;
    if (!width || !height) throw new Error('图片尺寸无效');
    let ext=/^data:image\/png[;,]/i.test(src)?'png':/^data:image\/jpeg[;,]/i.test(src)?'jpg':'';
    if (!ext || !/^data:image\/(?:png|jpeg);base64,/i.test(src)) {
      const canvas=document.createElement('canvas');
      const scale=Math.min(1,4096/Math.max(width,height));
      canvas.width=width=Math.max(1,Math.round(width*scale));
      canvas.height=height=Math.max(1,Math.round(height*scale));
      const context=canvas.getContext('2d');
      context.drawImage(image,0,0,width,height);
      src=canvas.toDataURL('image/png');
      ext='png';
    }
    const data=Uint8Array.from(atob(src.slice(src.indexOf(',')+1)),char=>char.charCodeAt(0));
    return {data,width,height,ext};
  }
  return Promise.all(blocks.map(async block=>{
    if (block.kind!=='image' || !block.src) return block;
    if (!cache.has(block.src)) cache.set(block.src,decode(block.src).catch(()=>null));
    const image=await cache.get(block.src);
    if (!image) throw new Error('无法读取插图「'+block.text+'」，请检查图片数据。');
    return {...block,image};
  }));
}
function fitImage({width,height},maxWidth,maxHeight) {
  const scale=Math.min(maxWidth/width,maxHeight/height);
  return [Math.max(1,Math.round(width*scale)),Math.max(1,Math.round(height*scale))];
}
function imagePart(image, entries, folder, parts) {
  if (!parts.has(image)) {
    const name='image'+(parts.size+1)+'.'+image.ext;
    parts.set(image,name);
    entries[folder+'/media/'+name]=image.data;
  }
  return parts.get(image);
}
function markdown(source) {
  const blocks = [];
  const lines = imageLines(source);
  const cells = line => line.trim().replace(/^\||\|$/g,'').split(/(?<!\\)\|/).map(cell=>cell.trim());
  const table = line => /\|/.test(line) && cells(line).every(cell => /^:?-{3,}:?$/.test(cell));
  const heading = /^(#{1,6})\s+(.+)$/;
  const item = /^\s*([-+*]|\d+[.)])\s+(.*)$/;
  const fence = /^\s*(\x60{3,}|~{3,})/;
  const breakBefore = i => typeof lines[i]!=='string' || !lines[i].trim() || heading.test(lines[i]) || item.test(lines[i]) ||
    fence.test(lines[i]) || (lines[i].includes('|') && typeof lines[i+1]==='string' && table(lines[i+1]));
  for (let i = 0; i < lines.length;) {
    const line = lines[i++];
    if (typeof line!=='string') {blocks.push(line);continue;}
    if (!line.trim() || /^ {0,3}([-*_])(?:\s*\1){2,}\s*$/.test(line)) continue;
    const header = line.match(heading), entry = line.match(item), code = line.match(fence);
    if (header) blocks.push({kind:'heading', level:header[1].length, text:header[2].replace(/\s+#+\s*$/,'')});
    else if (code) {
      const body = [];
      while (i < lines.length && !lines[i].trim().startsWith(code[1])) body.push(lines[i++]);
      if (i < lines.length) i++;
      blocks.push({kind:'code', text:body.join('\n')});
    } else if (line.includes('|') && typeof lines[i]==='string' && table(lines[i])) {
      const rows = [cells(line)];
      i++;
      while (typeof lines[i]==='string' && lines[i].trim() && lines[i].includes('|')) rows.push(cells(lines[i++]));
      blocks.push({kind:'table', rows});
    } else if (entry) {
      blocks.push({kind:'item', order:/^\d/.test(entry[1]) ? parseInt(entry[1],10) : null, text:entry[2]});
    } else {
      const quote=line.startsWith('>');
      const body = [line.replace(/^>\s?/, '')];
      while (i < lines.length && !breakBefore(i) && lines[i].startsWith('>')===quote) body.push(lines[i++].replace(/^>\s?/, ''));
      blocks.push({kind:quote?'quote':'paragraph', text:body.join('\n')});
    }
  }
  return blocks;
}
const flattened = block => block.kind==='image' ? '[插图：'+block.text+']' : block.kind === 'table' ? block.rows.map(row=>row.map(plain).join('  |  ')).join('\n') :
  (block.kind === 'item' ? (block.order === null ? '• ' : block.order+'. ') : '') +
  plain(block.text);
const mimeOffice = 'application/vnd.openxmlformats-officedocument.';
const relNS = 'http://schemas.openxmlformats.org/package/2006/relationships';
const officeRel = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships';
const docNS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main';
const pNS = 'http://schemas.openxmlformats.org/presentationml/2006/main';
const aNS = 'http://schemas.openxmlformats.org/drawingml/2006/main';
const wpNS = 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing';
const picNS = 'http://schemas.openxmlformats.org/drawingml/2006/picture';
const pictureGeometry = '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>';
function imageFill(id) {
  return '<a:blip r:embed="rId'+id+'"/><a:stretch><a:fillRect/></a:stretch>';
}
const declaration = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>';
const rels = (...rows) => '<Relationships xmlns="'+relNS+'">'+ rows.map(([id, kind, target]) =>
  '<Relationship Id="rId'+id+'" Type="'+officeRel+'/'+kind+'" Target="'+target+'"/>').join('')+'</Relationships>';
const types = (rows,images) => '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'+
  '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'+
  '<Default Extension="xml" ContentType="application/xml"/>'+
  [...new Set([...images.keys()].map(image=>image.ext))].map(ext=>
    '<Default Extension="'+ext+'" ContentType="image/'+(ext==='jpg'?'jpeg':'png')+'"/>').join('')+rows.map(([path, kind]) =>
    '<Override PartName="/'+path+'" ContentType="'+mimeOffice+kind+'+xml"/>').join('')+'</Types>';
const crcTable = Uint32Array.from({length:256}, (_, n) => {
  for (let bit=0;bit<8;bit++) n=(n>>>1)^((n&1)?0xEDB88320:0);
  return n;
});
function zipStore(entries, mime) {
  const headers = [], bodies = [];
  let offset = 0, directorySize = 0;
  const packageEntries = Object.entries(entries);
  if (packageEntries.length > 65535) throw new Error('文档内容过长，请分批导出。');
  for (const [path, body] of packageEntries) {
    const name = encoder.encode(path), data = typeof body==='string' ? encoder.encode(declaration+body) : body;
    let crc = 0xFFFFFFFF;
    for (const byte of data) crc = (crc>>>8)^crcTable[(crc^byte)&255];
    crc = (crc^0xFFFFFFFF)>>>0;
    const local = new Uint8Array(30+name.length), central = new Uint8Array(46+name.length);
    const l = new DataView(local.buffer), c = new DataView(central.buffer);
    if (offset+local.length+data.length > 0xFFFFFFFF) throw new Error('文档内容过长，请分批导出。');
    l.setUint32(0,0x04034b50,true); l.setUint16(4,20,true); l.setUint16(12,33,true);
    l.setUint32(14,crc,true); l.setUint32(18,data.length,true); l.setUint32(22,data.length,true);
    l.setUint16(26,name.length,true); local.set(name,30);
    c.setUint32(0,0x02014b50,true); c.setUint16(4,20,true); c.setUint16(6,20,true); c.setUint16(14,33,true);
    c.setUint32(16,crc,true); c.setUint32(20,data.length,true); c.setUint32(24,data.length,true);
    c.setUint16(28,name.length,true); c.setUint32(42,offset,true); central.set(name,46);
    headers.push(central); bodies.push(local,data); directorySize+=central.length; offset+=local.length+data.length;
  }
  const end = new DataView(new ArrayBuffer(22));
  end.setUint32(0,0x06054b50,true);
  end.setUint16(8,headers.length,true); end.setUint16(10,headers.length,true);
  end.setUint32(12,directorySize,true); end.setUint32(16,offset,true);
  return new Blob([...bodies,...headers,end.buffer], {type:mime});
}

const wordFonts='<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="SimSun" w:cs="Times New Roman"/>';
const songFonts='<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="SimSun" w:cs="Times New Roman"/>';
const heiFonts='<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="SimHei" w:cs="Times New Roman"/>';
const titleSongFonts='<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="STZhongsong" w:cs="Times New Roman"/>';
const kaiFonts='<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="KaiTi" w:cs="Times New Roman"/>';
const black='<w:color w:val="000000"/>';
const centered='<w:jc w:val="center"/>';
const justified='<w:jc w:val="both"/>';
const noIndent='<w:ind w:firstLineChars="0" w:firstLine="0"/>';
const zhSourceMetaLine=/^(?:课程资料|本地资料|课件|课本|教材|笔记|大纲|原图\s*·)\s*[·｜|：:]/;
const zhCalloutLine=/^(?:易错提醒|核心框架|判读提示|记忆口诀|常见陷阱|常见丢分点|老师强调|答题框架)\s*[：:]/;
const HEADER=(title)=>'<w:hdr xmlns:w="'+docNS+'"><w:p><w:pPr><w:jc w:val="right"/>'+noIndent+
  '<w:pBdr><w:bottom w:val="single" w:sz="4" w:space="3" w:color="CBD5E1"/></w:pBdr></w:pPr>'+
  '<w:r><w:rPr>'+kaiFonts+'<w:color w:val="64748B"/><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr>'+
  '<w:t xml:space="preserve">'+xml(title)+'</w:t></w:r></w:p></w:hdr>';
const FOOTER='<w:ftr xmlns:w="'+docNS+'"><w:p><w:pPr>'+centered+noIndent+'</w:pPr>'+
  '<w:r><w:rPr>'+songFonts+'<w:color w:val="475569"/><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr><w:t xml:space="preserve">第 </w:t></w:r>'+
  '<w:fldSimple w:instr="PAGE"><w:r><w:rPr>'+songFonts+'<w:sz w:val="18"/></w:rPr><w:t>1</w:t></w:r></w:fldSimple>'+
  '<w:r><w:rPr>'+songFonts+'<w:color w:val="475569"/><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr><w:t xml:space="preserve"> 页  共 </w:t></w:r>'+
  '<w:fldSimple w:instr="NUMPAGES"><w:r><w:rPr>'+songFonts+'<w:sz w:val="18"/></w:rPr><w:t>1</w:t></w:r></w:fldSimple>'+
  '<w:r><w:rPr>'+songFonts+'<w:color w:val="475569"/><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr><w:t xml:space="preserve"> 页</w:t></w:r></w:p></w:ftr>';

function wordPackage(blocks,{exam=false,answers=false}={}) {
  function paragraph(text, style='', num=null, raw=false, keepNext=false) {
    const effectiveStyle = (!exam && !style && num !== null) ? 'ListItem' : style;
    const properties = (effectiveStyle ? '<w:pStyle w:val="'+effectiveStyle+'"/>' : '')+(keepNext?'<w:keepNext/>':'')+
      (num === null ? '' : '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="'+num+'"/></w:numPr>');
    const runs = effectiveStyle==='CandidateLine' ? [{text}] : raw ? [{text:plain(text),bold:false}] : bits(text);
    const fontForStyle = exam ? '' : (effectiveStyle==='StudyNote'||effectiveStyle==='SourceMeta') ? kaiFonts : wordFonts;
    const boldColor = exam ? '' : effectiveStyle==='StudyNote' ? '<w:color w:val="B3261E"/>' : '<w:color w:val="1D4ED8"/>';
    return '<w:p>'+(properties?'<w:pPr>'+properties+'</w:pPr>':'')+runs.map(run=>
      '<w:r><w:rPr>'+fontForStyle+(run.bold?'<w:b/>'+boldColor:'')+
      (run.italic?'<w:i/>':'')+(run.code&&!exam?'<w:shd w:fill="F1F5F9"/>':'')+'</w:rPr>'+run.text.split('\n').map(line=>
        '<w:t xml:space="preserve">'+xml(line)+'</w:t>').join('<w:br/>')+'</w:r>').join('')+'</w:p>';
  }
  const numbered = [], entries={}, images=new Map(), imageRelations=[];
  const baseRelOffset = exam ? 4 : 5;
  function drawing(block) {
    if (!block.image) return paragraph(flattened(block));
    const file=imagePart(block.image,entries,'word',images);
    const target='media/'+file;
    const entry=imageRelations.find(row=>row[2]===target);
    const relation=entry?.[0] ?? imageRelations.length+baseRelOffset, id=++drawingCount;
    if (!entry) imageRelations.push([relation,'image',target]);
    const [cx,cy]=fitImage(block.image,Math.round((block.wide?6.3:5.15)*914400),Math.round((exam?3.8:5.4)*914400));
    const extent=' cx="'+cx+'" cy="'+cy+'"', caption=xml(plain(block.text));
    return '<w:p><w:pPr><w:keepNext/>'+centered+noIndent+'<w:spacing w:before="120" w:after="40"/></w:pPr><w:r><w:drawing><wp:inline>'+
      '<wp:extent'+extent+'/><wp:docPr id="'+id+'" name="插图 '+id+'" descr="'+caption+'"/>'+
      '<a:graphic><a:graphicData uri="'+picNS+'"><pic:pic><pic:nvPicPr><pic:cNvPr id="'+id+'" name="'+file+'"/>'+
      '<pic:cNvPicPr><a:picLocks noChangeAspect="1"/></pic:cNvPicPr></pic:nvPicPr>'+
      '<pic:blipFill>'+imageFill(relation)+'</pic:blipFill><pic:spPr>'+
      '<a:xfrm><a:off x="0" y="0"/><a:ext'+extent+'/></a:xfrm>'+pictureGeometry+'</pic:spPr>'+
      '</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'+
      '<w:p><w:pPr>'+centered+noIndent+'<w:spacing w:before="0" w:after="120"/></w:pPr><w:r><w:rPr>'+(exam?songFonts+black:kaiFonts+'<w:color w:val="475569"/>')+
      '<w:sz w:val="19"/><w:szCs w:val="19"/></w:rPr><w:t xml:space="preserve">'+caption+'</w:t></w:r></w:p>';
  }
  let current = 0, previous = null, drawingCount=0;
  const body = blocks.map(block => {
    if (block.kind !== 'item' || block.order === null) previous = null;
    if (block.kind === 'blank') {
      return '<w:p><w:pPr>'+noIndent+'<w:spacing w:after="'+block.space+'"/></w:pPr></w:p>';
    }
    if (block.kind === 'image') return drawing(block);
    if (block.kind === 'heading') return paragraph(block.text,'Heading'+Math.min(3,block.level));
    if (block.kind === 'item' && block.order === null) return paragraph(block.text,'',1);
    if (block.kind === 'item') {
      if (previous === null || block.order !== previous+1) {
        current = numbered.length+2;
        numbered.push('<w:num w:numId="'+current+'"><w:abstractNumId w:val="1"/><w:lvlOverride w:ilvl="0">'+
          '<w:startOverride w:val="'+Math.min(block.order,2147483647)+'"/></w:lvlOverride></w:num>');
      }
      previous = block.order;
      return paragraph(block.text,'',current);
    }
    if (block.kind === 'table') {
      const count = Math.max(...block.rows.map(row => row.length));
      const score=block.score===true;
      const width=Math.floor(9100/count);
      const geometry=score?'<w:tblW w:w="'+width*count+'" w:type="dxa"/>'+centered:'<w:tblW w:w="5000" w:type="pct"/>'+centered;
      const borders=score
        ? ['top','left','bottom','right','insideH','insideV'].map(side=>'<w:'+side+' w:val="single" w:sz="4" w:color="A6A6A3"/>').join('')
        : '<w:top w:val="single" w:sz="12" w:color="1C2029"/><w:bottom w:val="single" w:sz="12" w:color="1C2029"/>'+
          '<w:left w:val="none"/><w:right w:val="none"/><w:insideH w:val="single" w:sz="4" w:color="E2E8F0"/><w:insideV w:val="none"/>';
      const cellMargin='<w:tblCellMar><w:top w:w="90" w:type="dxa"/><w:left w:w="120" w:type="dxa"/><w:bottom w:w="90" w:type="dxa"/><w:right w:w="120" w:type="dxa"/></w:tblCellMar>';
      return '<w:tbl><w:tblPr>'+geometry+'<w:tblBorders>'+borders+'</w:tblBorders>'+cellMargin+'</w:tblPr><w:tblGrid>'+
        (score?'<w:gridCol w:w="'+width+'"/>':'<w:gridCol/>').repeat(count)+'</w:tblGrid>'+
        block.rows.map((row,i)=>'<w:tr>'+(i?'':'<w:trPr><w:tblHeader/></w:trPr>')+
          Array.from({length:count},(_, j)=>{
            const headerCell=!score&&i===0;
            const tcPr=(score?'<w:tcW w:w="'+width+'" w:type="dxa"/>':'')+
              (headerCell?'<w:shd w:val="clear" w:fill="F3F0EA"/><w:tcBorders><w:bottom w:val="single" w:sz="8" w:color="1C2029"/></w:tcBorders>':'');
            const cellStyle=score?'ExamCell':headerCell?'TableHead':'TableCell';
            return '<w:tc>'+(tcPr?'<w:tcPr>'+tcPr+'</w:tcPr>':'')+paragraph(row[j]||'',cellStyle)+'</w:tc>';
          }).join('')+'</w:tr>').join('')+'</w:tbl>';
    }
    const trimmed = plain(block.text || '').trim();
    const isSource = !exam && zhSourceMetaLine.test(trimmed);
    const inferredStyle = block.style || (block.kind==='quote' ? 'StudyNote' :
      isSource ? 'SourceMeta' :
      (!exam && zhCalloutLine.test(trimmed)) ? 'StudyNote' : '');
    const displayText = isSource && !trimmed.startsWith('【') ? '【出处】' + block.text : block.text;
    return paragraph(displayText,inferredStyle,null,block.kind==='code',block.keepNext);
  }).join('');
  const extraParts = exam
    ? [['word/footer1.xml','wordprocessingml.footer']]
    : [['word/header1.xml','wordprocessingml.header'],['word/footer1.xml','wordprocessingml.footer']];
  const content = types([['word/document.xml','wordprocessingml.document.main'],['word/styles.xml','wordprocessingml.styles'],
    ['word/numbering.xml','wordprocessingml.numbering'],...extraParts],images);
  const styles = exam?examWordStyles(answers):'<w:styles xmlns:w="'+docNS+'"><w:docDefaults><w:rPrDefault><w:rPr>'+
    wordFonts+'<w:color w:val="14171F"/><w:sz w:val="22"/><w:szCs w:val="22"/>'+
    '</w:rPr></w:rPrDefault></w:docDefaults>'+
    '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/>'+
    '<w:pPr><w:widowControl/><w:ind w:firstLineChars="200" w:firstLine="440"/><w:spacing w:after="90" w:line="372" w:lineRule="auto"/>'+justified+'</w:pPr></w:style>'+
    '<w:style w:type="paragraph" w:styleId="ListItem"><w:name w:val="列表项"/><w:basedOn w:val="Normal"/>'+
    '<w:pPr>'+noIndent+'<w:spacing w:after="65" w:line="348" w:lineRule="auto"/></w:pPr></w:style>'+
    '<w:style w:type="paragraph" w:styleId="SourceMeta"><w:name w:val="出处眉注"/><w:basedOn w:val="Normal"/>'+
    '<w:pPr><w:keepNext/>'+noIndent+'<w:spacing w:before="100" w:after="45" w:line="300" w:lineRule="auto"/><w:jc w:val="left"/></w:pPr>'+
    '<w:rPr>'+kaiFonts+'<w:color w:val="64748B"/><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr></w:style>'+
    '<w:style w:type="paragraph" w:styleId="StudyNote"><w:name w:val="重点与易错提示"/><w:basedOn w:val="Normal"/>'+
    '<w:pPr><w:keepLines/>'+noIndent+'<w:ind w:left="0" w:right="0" w:firstLineChars="0" w:firstLine="0"/>'+
    '<w:pBdr><w:left w:val="single" w:sz="18" w:space="8" w:color="B3261E"/><w:top w:val="single" w:sz="2" w:space="6" w:color="F3E8D2"/><w:right w:val="single" w:sz="2" w:space="8" w:color="F3E8D2"/><w:bottom w:val="single" w:sz="2" w:space="6" w:color="F3E8D2"/></w:pBdr>'+
    '<w:shd w:val="clear" w:fill="FFF9EC"/><w:spacing w:before="90" w:after="110" w:line="348" w:lineRule="auto"/></w:pPr>'+
    '<w:rPr>'+kaiFonts+'<w:color w:val="1E293B"/><w:sz w:val="21"/><w:szCs w:val="21"/></w:rPr></w:style>'+
    '<w:style w:type="paragraph" w:styleId="TableHead"><w:name w:val="三线表头"/><w:basedOn w:val="Normal"/>'+
    '<w:pPr>'+noIndent+'<w:spacing w:before="30" w:after="30" w:line="300" w:lineRule="auto"/><w:jc w:val="left"/></w:pPr>'+
    '<w:rPr>'+heiFonts+'<w:b/><w:color w:val="14171F"/><w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr></w:style>'+
    '<w:style w:type="paragraph" w:styleId="TableCell"><w:name w:val="三线表单元格"/><w:basedOn w:val="Normal"/>'+
    '<w:pPr>'+noIndent+'<w:spacing w:before="24" w:after="24" w:line="312" w:lineRule="auto"/><w:jc w:val="left"/></w:pPr>'+
    '<w:rPr>'+wordFonts+'<w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr></w:style>'+
    '<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>'+
    '<w:pPr><w:keepNext/>'+noIndent+centered+'<w:pBdr><w:bottom w:val="single" w:sz="12" w:space="8" w:color="1C2029"/></w:pBdr>'+
    '<w:spacing w:before="120" w:after="200"/><w:outlineLvl w:val="0"/></w:pPr>'+
    '<w:rPr>'+titleSongFonts+'<w:b/><w:color w:val="14171F"/><w:sz w:val="44"/><w:szCs w:val="44"/></w:rPr></w:style>'+
    '<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>'+
    '<w:pPr><w:keepNext/>'+noIndent+'<w:jc w:val="left"/><w:pBdr><w:bottom w:val="single" w:sz="8" w:space="5" w:color="1D4ED8"/></w:pBdr>'+
    '<w:spacing w:before="280" w:after="120"/><w:outlineLvl w:val="1"/></w:pPr>'+
    '<w:rPr>'+titleSongFonts+'<w:b/><w:color w:val="14171F"/><w:sz w:val="32"/><w:szCs w:val="32"/></w:rPr></w:style>'+
    '<w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>'+
    '<w:pPr><w:keepNext/>'+noIndent+'<w:jc w:val="left"/><w:spacing w:before="200" w:after="80"/><w:outlineLvl w:val="2"/></w:pPr>'+
    '<w:rPr>'+heiFonts+'<w:b/><w:color w:val="1D4ED8"/><w:sz w:val="25"/><w:szCs w:val="25"/></w:rPr></w:style>'+
    '</w:styles>';
  const numbering = '<w:numbering xmlns:w="'+docNS+'">'+['bullet','decimal'].map((kind,i)=>
    '<w:abstractNum w:abstractNumId="'+i+'"><w:multiLevelType w:val="singleLevel"/>'+
    '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="'+kind+'"/><w:lvlText w:val="'+(i?'%1.':'•')+
    '"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="480" w:hanging="240" w:firstLineChars="0" w:firstLine="0"/></w:pPr></w:lvl></w:abstractNum>').join('')+
    '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'+numbered.join('')+'</w:numbering>';
  const marginV=exam?1247:1360;
  const marginH=exam?1134:1440;
  const docRels=exam
    ? [[1,'styles','styles.xml'],[2,'numbering','numbering.xml'],[3,'footer','footer1.xml'],...imageRelations]
    : [[1,'styles','styles.xml'],[2,'numbering','numbering.xml'],[3,'header','header1.xml'],[4,'footer','footer1.xml'],...imageRelations];
  const sectRefs=exam
    ? '<w:footerReference w:type="default" r:id="rId3"/>'
    : '<w:headerReference w:type="default" r:id="rId3"/><w:footerReference w:type="default" r:id="rId4"/>';
  return zipStore({
    ...entries,
    ...(exam?{'word/footer1.xml':FOOTER}:{'word/header1.xml':HEADER('《'+plain(course.course)+'》 · 期末复习精装讲义'),'word/footer1.xml':FOOTER}),
    '[Content_Types].xml':content, '_rels/.rels':rels([1,'officeDocument','word/document.xml']),
    'word/_rels/document.xml.rels':rels(...docRels),
    'word/document.xml':'<w:document xmlns:w="'+docNS+'" xmlns:r="'+officeRel+'" xmlns:a="'+aNS+
      '" xmlns:wp="'+wpNS+'" xmlns:pic="'+picNS+'"><w:body>'+body+
      '<w:sectPr>'+sectRefs+
      '<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="'+marginV+'" w:right="'+marginH+'" w:bottom="'+marginV+'" '+
      'w:left="'+marginH+'" w:header="680" w:footer="680" w:gutter="0"/></w:sectPr></w:body></w:document>',
    'word/styles.xml':styles, 'word/numbering.xml':numbering
  }, mimeOffice+'wordprocessingml.document');
}

function examWordStyles(answers) {
  const size=value=>'<w:sz w:val="'+value+'"/><w:szCs w:val="'+value+'"/>';
  const style=(id,pPr,rPr='')=>'<w:style w:type="paragraph" w:styleId="'+id+'"><w:name w:val="'+id+'"/>'+
    '<w:basedOn w:val="Normal"/><w:pPr>'+pPr+'</w:pPr>'+(rPr?'<w:rPr>'+rPr+'</w:rPr>':'')+'</w:style>';
  const keep='<w:keepNext/><w:keepLines/>';
  const spacing=(before,after)=>'<w:spacing w:before="'+before+'" w:after="'+after+'"/>';
  return '<w:styles xmlns:w="'+docNS+'"><w:docDefaults><w:rPrDefault><w:rPr>'+songFonts+black+size(21)+
    '</w:rPr></w:rPrDefault></w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal">'+
    '<w:name w:val="Normal"/><w:pPr><w:widowControl/><w:spacing w:after="70" w:line="'+(answers?272:300)+'" w:lineRule="auto"/>'+
    '</w:pPr><w:rPr>'+songFonts+black+size(21)+'</w:rPr></w:style>'+
    style('Heading1',keep+spacing(0,135)+centered,heiFonts+'<w:b/>'+black+size(44))+
    style('Heading2',keep+spacing(230,95),heiFonts+'<w:b/>'+black+size(28))+
    style('Heading3',keep+spacing(95,40),songFonts+'<w:b/>'+black+size(21))+
    style('ExamSubtitle',keep+spacing(0,110)+centered,size(18))+
    style('CandidateLine',keep+spacing(0,160)+centered)+
    style('ExamCell',spacing(45,45)+centered)+
    style('ExamOption','<w:ind w:left="420" w:hanging="220"/>')+
    style('ExamQuestion','<w:keepLines/><w:ind w:left="300" w:hanging="300"/>')+
    style('ExamAnswer',spacing(35,50)+'<w:ind w:left="300"/>',songFonts+'<w:color w:val="A52227"/>')+
    style('ExamAnalysis',spacing(0,85)+'<w:ind w:left="300"/>',songFonts+'<w:color w:val="175090"/>')+'</w:styles>';
}
const defaultExamTypes=['名词解释','选择题','多项选择题','填空题','判断题','简答题','论述与分析','识图题','识图与机制'];
function practiceTypes() {
  const confirmed=(course.exam_type_resolution.question_types||[]).map(item=>item.type).filter(Boolean);
  return confirmed.length?confirmed:course.exam_question_types.types;
}
function practiceBookRows(scope,chapter,type) {
  const quizzes=allQuizzes.filter(item=>!item.generated);
  const essays=essayItems().map(item=>{
    const unit=item.chapter_id||item.unit_id||item.chapter;
    return {...item,chapter:course.chapters.find(ch=>ch.id===unit||ch.unit===unit)?.id||''};
  });
  const candidates=[...quizzes,...essays.filter(essay=>!quizzes.some(quiz=>
    (!essay.chapter||quiz.chapter===essay.chapter)&&quiz.type===essay.type&&
    (quiz.picture?.id||'')===(essay.picture?.id||'')&&quiz.q.trim()===essay.q.trim()))];
  const scoped=candidates.filter(item=>{
    if (scope==='chapter') return item.chapter===chapter;
    if (scope==='wrong') return Boolean(item.id)&&quizResult(item)==='miss';
    if (scope==='must') return item.teacherFocus||course.chapters.some(ch=>
      ch.id===item.chapter&&(ch.high||ch.teacherFocus||ch.teacher_key_points));
    return true;
  });
  if (type==='locked') return practiceTypes().flatMap(kind=>scoped.filter(item=>item.type===kind));
  if (type) return scoped.filter(item=>item.type===type);
  return scoped;
}
const examSourceLine=/^(?:设问出处|教材页码|参考来源|题源|资料来源|原始出处|出处|来源说明|补充资料)\s*(?:[·：:]|$)/;
function readerExamText(value) {
  return String(value||'').split(/\r?\n/).map(line=>line.trim())
    .filter(line=>line&&!/^\|?\s*[-:]+(?:\s*\|\s*[-:]+)+\s*\|?$/.test(line))
    .map(line=>line.replace(/^(?:[>#]+\s*|[-*]\s+|(?:解析|参考答案|完整解析与精确出处|大白话秒懂|采分点|易错提醒)\s*[:：]\s*)/,'')
      .replace(/^\|\s*|\s*\|$/g,'').replace(/\s*\|\s*/g,'；'))
    .filter(line=>line&&!examSourceLine.test(line)&&
      !/^(?:课堂|教材)?(?:与(?:教材|课堂))?口径一致[。.]?$/.test(line))
    .join('\n');
}
function examDistinction(value) {
  return readerExamText(value).replace(/^(?:口径差异与补充|易混辨析)[·：:]\s*/,'')
    .replace(/^(?:教材与课堂|课堂与教材|口径)一致[，、；。]\s*/,'')
    .replace(/，(?:按教材答全并注明过渡阶段最稳)/g,'，答题时可交代过渡阶段')
    .replace(/(?:即拿满分|直接拿高分|直拿满分|是阅卷最高加分点|，漏任一要素即扣大块分)/g,'')
    .replace(/^(?:紧扣老师考纲描述|老师重点要求涵盖)[：:]?\s*/,'');
}
async function practiceWord(rows,answers) {
  const heading=(text,level)=>({kind:'heading',text,level});
  const line=(text,style='',keepNext=false)=>({kind:'paragraph',text,style,keepNext});
  const title='《'+course.course+'》'+(answers?'期末复习 · 答案解析':'期末考试模拟试卷');
  const blocks=[heading(title,1)];
  const order=[...new Set([...practiceTypes(),...defaultExamTypes,...rows.map(item=>item.type)])];
  const groups=order.map(type=>({type,items:rows.filter(item=>item.type===type)})).filter(group=>group.items.length);
  const sectionNumbers=groups.map((_,i)=>{
    const digits='零一二三四五六七八九';
    const n=i+1,tens=Math.floor(n/10);
    return n<10?digits[n]:n<100?(tens===1?'':digits[tens])+'十'+(n%10?digits[n%10]:''):String(n);
  });
  if (!answers) blocks.push(line('（闭卷模拟练习 ｜ 满分 100 分 ｜ 建议用时 120 分钟）','ExamSubtitle'),
      line('学院：____________    专业班级：____________    姓名：____________    学号：____________','CandidateLine'),
      {kind:'table',score:true,rows:[['题号',...sectionNumbers,'总分'],['得分',...Array(groups.length+1).fill('')]]});
  for (const [groupIndex,{type,items}] of groups.entries()) {
    const diagram=type==='识图题'||(type==='识图与机制'&&items.every(item=>item.picture?.id));
    blocks.push(heading(sectionNumbers[groupIndex]+'、'+type+'（本大题共 '+items.length+' 小题'+
      (diagram&&!answers?'，请结合原图作答':'')+'）',2));
    for (const [index,item] of items.entries()) {
      const prompt=type==='填空题'?item.q.replace(/[（(][\s_＿]*[）)]|[_＿]{2,}/g,'（　　）'):item.q;
      const spec=item.spec||{};
      const space=type==='论述与分析'?2700:diagram?2100:type==='简答题'?1680:type==='名词解释'?1120:
        spec.kind==='written'?1400:0;
      const [first,...rest]=markdown(prompt);
      const startsWithText=first?.kind==='paragraph';
      blocks.push(line((index+1)+'. '+(startsWithText?first.text:''),'ExamQuestion',true));
      const remaining=startsWithText?rest:[first,...rest].filter(Boolean);
      for (const block of remaining) {
        if (block.kind==='image') blocks.push(block);
        else blocks.push(line(flattened(block),'ExamQuestion',true));
      }
      if (item.picture?.id) {
        const image=course.pictures[item.picture.id];
        if (!image?.src) throw new Error(sectionNumbers[groupIndex]+'、'+type+'第 '+(index+1)+' 题缺少原图，无法生成完整试卷。');
        blocks.push({kind:'image',text:item.picture.question_caption||'图 '+sectionNumbers[groupIndex]+'-'+(index+1),
          src:image.src,wide:diagram||item.picture.layout==='detail-wide'||image.layout==='detail-wide'});
      } else if (diagram) {
        throw new Error(sectionNumbers[groupIndex]+'、'+type+'第 '+(index+1)+' 题缺少原图，无法生成完整试卷。');
      }
      if (spec.kind!=='fill') {
        const options=spec.options||[];
        for (const [i,option] of options.entries()) {
          blocks.push(line(option.id+'. '+option.text,'ExamOption',i<options.length-1));
        }
      }
      if (!answers) {
        blocks.push({kind:'blank',space:space||190});
        continue;
      }
      const selected=spec.correct?.length?spec.correct.map(id=>[id,spec.options?.find(option=>option.id===id)?.text]
        .filter(Boolean).join(' ')).join('、'):'';
      const blanks=spec.blanks?.length?spec.blanks.map(values=>values.join(' / ')).join('；'):'';
      const answer=selected||blanks||plainList(item.model_answer).join('\n')||item.a||fullRecall(item);
      if (answer) blocks.push(line('答案　'+readerExamText(answer),'ExamAnswer'));
      const seen=new Set();
      const analysis=[];
      const answerKey=plain(answer||'').replace(/\s+/g,'');
      for (const value of [...plainList(item.explanation||item.hint),...plainList(fullRecall(item)),
        ...plainList(item.scoring_points),...plainList(item.common_traps||item.common_mistakes),
        examDistinction(item.source_trace?.diff_note)]) {
        const cleaned=readerExamText(value);
        const key=plain(cleaned).replace(/\s+/g,'');
        if (!key||key===answerKey||seen.has(key)) continue;
        seen.add(key);analysis.push(cleaned);
      }
      if (analysis.length) blocks.push(line('解析　'+analysis.map(value=>
        /[。！？；”！]$/.test(value)?value:value+'。').join(''),'ExamAnalysis'));
    }
  }
  for (const block of blocks) {
    if (block.text) block.text=readableSources(block.text);
    if (block.kind==='table') block.rows=block.rows.map(row=>row.map(value=>readableSources(value||'')));
  }
  return wordPackage(await officeImages(blocks),{exam:true,answers});
}

function wrapSlideRuns(runs,width) {
  const lines=[];
  let line=[],count=0;
  const flush=()=>{if (line.length) lines.push(line);line=[];count=0;};
  for (const run of runs) {
    let part=null;
    for (const char of run.text) {
      const space=/[\x20-\x7e]/.test(char)?.65:1;
      if (char==='\n'||count+space>width) {flush();part=null;}
      if (char==='\n') continue;
      if (!part) {part={...run,text:''};line.push(part);}
      part.text+=char;count+=space;
    }
  }
  flush();
  return lines;
}
const wrapSlide=(text,width)=>wrapSlideRuns([{text}],width).map(line=>line.map(run=>run.text).join(''));

function markdownDocument(source) {
  const lines=imageMarkdown(source,true).split(/\r?\n/), chapters=[], body=[];
  let fenced=false;
  for (const line of lines) {
    if (imageFence.test(line)) {fenced=!fenced;body.push(line);continue;}
    if (fenced) {body.push(line.replace(/\*{2,}/g,''));continue;}
    if (imageLink.test(line)) {imageLink.lastIndex=0;body.push(line);continue;}
    imageLink.lastIndex=0;
    const heading=line.match(/^##\s+(.+)/);
    if (heading) {
      const id='chapter-'+(chapters.length+1);
      chapters.push('- ['+plain(heading[1]).replace(/[\[\]]/g,'')+'](#'+id+')');
      body.push('<a id="'+id+'"></a>');
    }
    body.push(bits(line).map(run=>run.bold?(run.italic?'___':'__')+run.text+(run.italic?'___':'__'):
      run.italic?'_'+run.text+'_':run.code?'\x60'+run.text+'\x60':run.text).join(''));
  }
  return '---\n课程: '+JSON.stringify(plain(course.course))+'\n版本: "4.2"\n---\n\n'+
    (chapters.length?'## 目录\n\n'+chapters.join('\n')+'\n\n':'')+body.join('\n');
}

function slidePackage(blocks, name) {
  const pages = [], images=new Map();
  let title = name, body = [];
  function flush() {
    const titles = wrapSlide(title, 29);
    while (titles.length>2) pages.push({title:titles.splice(0,2),body:[]});
    pages.push({title:titles,body:body.splice(0,11)});
    while (body.length) pages.push({title:[...(titles.slice(0,1)), '续'],body:body.splice(0,11)});
  }
  for (const block of blocks) {
    if (block.kind==='heading' && block.level<=2) {
      if (body.length || (title !== name && block.level===2)) flush();
      title=plain(block.text) || name;
    } else if (block.kind==='image'&&block.image) {
      if (body.length) flush();
      pages.push({title:wrapSlide(title,29).slice(0,2),image:block.image,caption:block.text});
    } else {
      const styled=block.kind==='table'||block.kind==='image'?[{text:flattened(block)}]:bits(block.text);
      body.push(...wrapSlideRuns(styled,42).map((runs,i)=>({runs,bullet:!i})));
    }
  }
  if (body.length||!pages.length) flush();

  const namespaces = ' xmlns:p="'+pNS+'" xmlns:a="'+aNS+'" xmlns:r="'+officeRel+'"';
  const shapeTree = shapes => '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/>'+
    '</p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/>'+
    '<a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'+shapes+'</p:spTree>';
  const common = (shapes='') => '<p:cSld>'+shapeTree(shapes)+'</p:cSld>';
  const colorMap = '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" '+
    'accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>';
  const mapOverride='<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>';
  const slideNS = 'presentationml.';
  const entries = {
    '_rels/.rels':rels([1,'officeDocument','ppt/presentation.xml']),
    'ppt/presentation.xml':'<p:presentation'+namespaces+'><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/>'+
      '</p:sldMasterIdLst><p:sldIdLst>'+pages.map((_,i)=>'<p:sldId id="'+(256+i)+'" r:id="rId'+(i+2)+'"/>').join('')+
      '</p:sldIdLst><p:sldSz cx="12192000" cy="6858000" type="screen16x9"/><p:notesSz cx="6858000" cy="9144000"/></p:presentation>',
    'ppt/_rels/presentation.xml.rels':rels([1,'slideMaster','slideMasters/slideMaster1.xml'],
      ...pages.map((_,i)=>[i+2,'slide','slides/slide'+(i+1)+'.xml'])),
    'ppt/slideMasters/slideMaster1.xml':'<p:sldMaster'+namespaces+'>'+common()+colorMap+
      '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst></p:sldMaster>',
    'ppt/slideMasters/_rels/slideMaster1.xml.rels':rels([1,'slideLayout','../slideLayouts/slideLayout1.xml'],
      [2,'theme','../theme/theme1.xml']),
    'ppt/slideLayouts/slideLayout1.xml':'<p:sldLayout'+namespaces+' type="blank" preserve="1">'+common()+mapOverride+'</p:sldLayout>',
    'ppt/slideLayouts/_rels/slideLayout1.xml.rels':rels([1,'slideMaster','../slideMasters/slideMaster1.xml'])
  };
  const overrides = [['ppt/presentation.xml',slideNS+'presentation.main'],
    ['ppt/slideMasters/slideMaster1.xml',slideNS+'slideMaster'],['ppt/slideLayouts/slideLayout1.xml',slideNS+'slideLayout'],
    ['ppt/theme/theme1.xml','theme']];
  const swatches = {dk1:'14171F',lt1:'FAF8F5',dk2:'475569',lt2:'F3F0EA',accent1:'1D4ED8',accent2:'B3261E',
    accent3:'64748B',accent4:'94A3B8',accent5:'CBD5E1',accent6:'E3DFD6',hlink:'1D4ED8',folHlink:'5F6573'};
  const fill='<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>';
  const titlePptFonts = '<a:latin typeface="Georgia"/><a:ea typeface="STZhongsong"/><a:cs typeface="Georgia"/>';
  const fonts = '<a:latin typeface="Segoe UI"/><a:ea typeface="Microsoft YaHei"/><a:cs typeface="Segoe UI"/>';
  entries['ppt/theme/theme1.xml']='<a:theme xmlns:a="'+aNS+'" name="复习讲义"><a:themeElements>'+
    '<a:clrScheme name="暖纸学术蓝">'+Object.entries(swatches).map(([slot,color])=>'<a:'+slot+'><a:srgbClr val="'+color+
      '"/></a:'+slot+'>').join('')+'</a:clrScheme><a:fontScheme name="讲义"><a:majorFont>'+titlePptFonts+'</a:majorFont>'+
    '<a:minorFont>'+fonts+'</a:minorFont></a:fontScheme><a:fmtScheme name="简洁">'+
    '<a:fillStyleLst>'+fill.repeat(3)+'</a:fillStyleLst><a:lnStyleLst>'+
    [6350,12700,19050].map(w=>'<a:ln w="'+w+'">'+fill+'</a:ln>').join('')+'</a:lnStyleLst>'+
    '<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle>'+
    '<a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>'+
    '<a:bgFillStyleLst>'+fill.repeat(3)+'</a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>';
  // Each line is measured in conservative em units before layout. Continuations retain all text.
  function textbox(id, lines, y, height, size, bold, centered=false) {
    return '<p:sp><p:nvSpPr><p:cNvPr id="'+id+'" name="'+(bold?'标题':'要点')+'"/><p:cNvSpPr txBox="1"/>'+
      '<p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="685800" y="'+y+'"/><a:ext cx="10820400" cy="'+height+
      '"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'+
      '<p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0"/><a:lstStyle/>'+
      lines.map(({line,bullet,runs})=>'<a:p><a:pPr marL="'+(bold||centered?0:270000)+'" indent="'+(bullet?-235000:0)+
        '" algn="'+(centered?'ctr':'l')+'">'+
        (bullet?'<a:buChar char="•"/>':'<a:buNone/>')+'</a:pPr>'+
        (runs||[{text:line}]).map(run=>'<a:r><a:rPr lang="zh-CN" sz="'+size+'" b="'+(+(bold||!!run.bold))+
          '" i="'+(+!!run.italic)+'">'+(run.bold?'<a:solidFill><a:srgbClr val="24467A"/></a:solidFill>':'')+
          fonts+'</a:rPr><a:t>'+xml(run.text)+'</a:t></a:r>').join('')+'</a:p>').join('')+'</p:txBody></p:sp>';
  }
  pages.forEach((page,index)=>{
    const file='slide'+(index+1)+'.xml';
    const path='ppt/slides/'+file;
    overrides.push([path,slideNS+'slide']);
    const relationships=[[1,'slideLayout','../slideLayouts/slideLayout1.xml']];
    let shapes=textbox(2,page.title.map(line=>({line})),460000,1430000,2800,true);
    if (page.image) {
      const image=imagePart(page.image,entries,'ppt',images);
      relationships.push([2,'image','../media/'+image]);
      const captionLines=wrapSlide(page.caption,58).map(line=>({line}));
      const captionHeight=Math.min(captionLines.length,4)*195000;
      const captionTop=6440000-captionHeight, frameTop=1500000, frameHeight=captionTop-frameTop-190000;
      const [cx,cy]=fitImage(page.image,10820400,frameHeight);
      const x=Math.round((12192000-cx)/2), y=frameTop+Math.round((frameHeight-cy)/2);
      shapes+='<p:pic><p:nvPicPr><p:cNvPr id="3" name="'+image+'" descr="'+xml(page.caption)+'"/>'+
        '<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr><p:blipFill>'+
        imageFill(2)+'</p:blipFill><p:spPr><a:xfrm><a:off x="'+x+'" y="'+y+'"/><a:ext cx="'+cx+'" cy="'+cy+
        '"/></a:xfrm>'+pictureGeometry+'</p:spPr></p:pic>'+
        textbox(4,captionLines.slice(0,4),captionTop,captionHeight,1400,false,true);
    } else shapes+=textbox(3,page.body.length?page.body:[{line:''}],1970000,4490000,1900,false);
    entries[path]='<p:sld'+namespaces+'>'+common(shapes)+mapOverride+'</p:sld>';
    entries['ppt/slides/_rels/'+file+'.rels']=rels(...relationships);
  });
  entries['[Content_Types].xml']=types(overrides,images);
  return zipStore(entries,mimeOffice+'presentationml.presentation');
}
"""

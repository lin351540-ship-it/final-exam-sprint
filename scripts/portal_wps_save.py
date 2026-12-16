"""Automatic HTML overwrite for local files, with the existing loopback save route."""

JS = r"""
{
  const direct=location.protocol==='http:' && location.hostname==='127.0.0.1' &&
    /^\/qimo\/[\w-]+\/[^/]+$/.test(location.pathname);
  const localFile=!androidReader&&location.protocol==='file:';
  const permission={mode:'readwrite'};
  const help='首次点「开启自动覆盖」，选一次当前总册 HTML。后续学习进度会自动覆盖原文件，无需启动器。';
  const restoreHandle=restoreHtmlHandle, saveCopy=saveHTML;
  const labels={off:'开启自动覆盖',pending:'恢复自动覆盖',active:'自动覆盖已开'};
  let restoration, overwriteTimer, autoPaused=false;

  function paintAutoSaveBadge(message='', status='active') {
    const button=by('save-html');
    if (!localFile||!button) return;
    const label=button.querySelector('[data-autosave-label]')||
      Array.from(button.childNodes).find(node=>node.nodeType===3&&node.textContent.trim());
    if (label) label.textContent=labels[status];
    else button.append(labels[status]);
    button.dataset.autosave=status;
    button.title=message||labels[status];
  }

  restoreHtmlHandle=()=>{
    if (!localFile) return Promise.resolve();
    return restoration??=restoreHandle().then(async()=>{
      if (!savedHtmlHandle) return;
      const status=await savedHtmlHandle.queryPermission(permission).catch(()=>'prompt');
      if (status==='granted') paintAutoSaveBadge('学习变更会自动覆盖原文件。Ctrl+S 可立即保存。');
      else paintAutoSaveBadge('点击恢复写入授权，然后同步学习进度。','pending');
    });
  };
  paintAutoSaveBadge(help,'off');
  void restoreHtmlHandle();

  async function session() {
    const response=await fetch(location.pathname,{headers:{'X-Qimo-Session':'1'},cache:'no-store',redirect:'error'});
    if (!response.ok) throw new Error('本地直存服务已停止，请直接打开总册 HTML 并开启自动覆盖。');
    return response.text();
  }
  if (direct&&!androidReader) setInterval(()=>{void session().catch(()=>{});},240000);

  function nextDiskIdentity() {
    const [prefix,rev]=diskIdentity.split('.');
    return prefix+'.'+(Number(rev)+1);
  }
  async function saveLocalBridge() {
    const next=nextDiskIdentity();
    const token=await session();
    const response=await fetch('/__qimo_inplace_save',{method:'POST',mode:'same-origin',redirect:'error',
      headers:{'X-Qimo-Token':token,'X-Qimo-File':diskIdentity},body:progressHTML(next)});
    if (response.status===409) throw new Error('磁盘文件已在别处更新。请先备份进度，再重新打开总册。');
    if (response.status!==204) throw new Error('未能写入原文件。请检查文件权限和磁盘空间。');
    diskIdentity=next;
  }

  async function overwriteOriginal(handle) {
    await verifyCurrentFile(handle);
    const next=nextDiskIdentity();
    await writeProgressHTML(handle,next,verifyCurrentFile);
    diskIdentity=next;
    diskStamp=null;
    diskStamp=(await handle.getFile()).lastModified;
  }
  async function forgetMissingFile(error) {
    if (error.name!=='NotFoundError') return;
    savedHtmlHandle=null;
    diskStamp=null;
    paintAutoSaveBadge(help,'off');
    await accessHtmlHandle('delete');
  }

  window.scheduleAutoOverwriteHTML=function() {
    if (!localFile||!savedHtmlHandle||autoPaused) return;
    clearTimeout(overwriteTimer);
    overwriteTimer=setTimeout(async()=>{
      const handle=savedHtmlHandle;
      if (!handle||autoPaused) return;
      if (htmlSaving) {window.scheduleAutoOverwriteHTML();return;}
      htmlSaving=true;
      try {
        if (await handle.queryPermission(permission)!=='granted') {
          paintAutoSaveBadge('点击恢复写入授权，然后同步学习进度。','pending');
          return;
        }
        await overwriteOriginal(handle);
        const now=new Date();
        const time=[now.getHours(),now.getMinutes()].map(value=>String(value).padStart(2,'0')).join(':');
        paintAutoSaveBadge('已自动覆盖 '+time);
      } catch(error) {
        autoPaused=true;
        paintAutoSaveBadge(error.constructor===Error?error.message:'自动覆盖已暂停，点击重试。','pending');
        await forgetMissingFile(error);
      } finally {htmlSaving=false;}
    },1800);
  };

  saveCurrentHTML=async function() {
    if (htmlSaving) return;
    if (androidReader||(!direct&&!localFile)) {
      saveResult('此页面不支持自动覆盖，可在「保存与备份」下载带进度的副本。');return;
    }
    clearTimeout(overwriteTimer);
    htmlSaving=true;
    try {
      if (direct) {
        await saveLocalBridge();
        saveResult('已保存到原文件「'+htmlSourceName()+'」。');
        return;
      }
      await restoreHtmlHandle();
      let handle=savedHtmlHandle;
      if (!handle) {
        if (typeof window.showOpenFilePicker!=='function')
          throw new Error('此浏览器无法原地写入，可在「保存与备份」下载带进度的副本。');
        saveResult('请选择当前总册原文件「'+htmlSourceName()+'」。');
        [handle]=await window.showOpenFilePicker({multiple:false,types:htmlSaveOptions('').types});
        await verifyCurrentFile(handle);
      }
      if (await handle.queryPermission(permission)!=='granted' &&
          await handle.requestPermission(permission)!=='granted')
        throw new Error('未取得写入权限。请重新允许写入，或下载进度备份。');
      await overwriteOriginal(handle);
      savedHtmlHandle=handle;
      autoPaused=false;
      const retained=await accessHtmlHandle('put',handle);
      paintAutoSaveBadge(retained?'学习变更会自动覆盖原文件。Ctrl+S 可立即保存。':
        '本页已开启自动覆盖。浏览器未保留文件绑定，重新打开后可能要再选一次。');
      saveResult('已保存到原文件「'+handle.name+'」。');
    } catch(error) {
      if (error.name!=='AbortError'&&savedHtmlHandle) {
        autoPaused=true;
        paintAutoSaveBadge(error.constructor===Error?error.message:'自动覆盖已暂停，点击重试。','pending');
        await forgetMissingFile(error);
      }
      saveResult(error.name==='AbortError'?'已取消保存。当前学习记录仍在本页。':
        error.constructor===Error?error.message:'未能写入原文件。请检查文件权限，或下载进度备份。');
    } finally {htmlSaving=false;}
  };

  saveHTML=function(event) {
    return ['save-desktop','save-copy'].includes(event?.currentTarget?.id)?saveCopy():saveCurrentHTML();
  };
}
"""

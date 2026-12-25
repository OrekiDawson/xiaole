/* 小鲸童 Live2D 单页面验收器 —— 控制面板。
 * 页面本体与渲染代码复用 DSH Go 伙伴小屋的 index.html / scene.js / stage.js /
 * stage.css 与 App 内置的 Cubism runtime。此脚本只通过 window.stage.command()
 * 驱动官方舞台，外加最小测试按钮；不改 DSH Go 源码，也不实现第二套渲染器。
 */
(() => {
  'use strict';

  const MOODS = [
    ['idle', '待机'], ['listening', '聆听'], ['thinking', '思考'],
    ['speaking', '说话'], ['sleeping', '睡眠'],
  ];
  const EMOTIONS = [
    ['calm', '平静'], ['happy', '开心'], ['shy', '害羞'], ['surprised', '惊讶'],
    ['confused', '困惑'], ['worried', '担心'], ['sad', '难过'], ['sleepy', '困倦'],
    ['angry', '生气'], ['smug', '得意'], ['dizzy', '晕眩'],
  ];
  const ACTIONS = [
    ['nod', '点头'], ['nodSmall', '轻点头'], ['shake', '摇头'], ['tilt', '歪头'],
    ['tiltLeft', '左歪'], ['lookUp', '抬头'], ['recoil', '缩一下'], ['duck', '低头'],
    ['sway', '摇摆'], ['stretch', '伸懒腰'], ['yawn', '打哈欠'],
  ];

  let lastPost = '';
  const state = { ready: false, result: null, loadTimer: 0, sampleRun: 0 };

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function log(s) {
    try { window.AndroidHarness && AndroidHarness.log(String(s)); } catch (_) {}
  }
  function report(s) {
    lastPost = String(s);
    log(s);
    const hint = document.getElementById('harness-hint');
    if (hint) hint.textContent = String(s);
  }

  function syncControls() {
    const panel = document.getElementById('harness-panel');
    if (panel) for (const button of panel.querySelectorAll('button')) button.disabled = !state.ready;
    const compact = state.ready && panel?.classList.contains('h-collapsed');
    document.getElementById('harness')?.classList.toggle('h-compact', !!compact);
  }

  function failStage(message) {
    clearTimeout(state.loadTimer);
    state.ready = false;
    state.sampleRun++;
    state.result = { type: 'error' };
    syncControls();
    report(message);
  }

  // DSH Go WebView bridge: stage.js posts events here (ready/error/mood/touch/...).
  window.DshCompanion = {
    postMessage(raw) {
      let msg = null;
      try { msg = JSON.parse(raw); } catch (_) { return; }
      if (!msg || !msg.type) return;
      log('post ' + msg.type + ' ' + raw.slice(0, 1200));
      if (msg.type === 'ready') {
        clearTimeout(state.loadTimer);
        state.ready = true;
        state.result = msg;
        renderReady(msg);
        syncControls();
        report('模型已加载：' + (msg.name || '(未命名)') + ' ｜ 自带表情 ' + (msg.expressions || []).length + ' ｜ 自带动作 ' + (msg.motions || []).length + ' ｜ 耗时 ' + msg.ms + 'ms');
      } else if (msg.type === 'error') {
        failStage('舞台错误：' + (msg.message || 'unknown'));
      } else if (msg.type === 'mood') {
        report('舞台 mood → ' + msg.mood);
      } else if (msg.type === 'quality') {
        log('quality=' + msg.value);
      }
    },
  };

  function makeBtn(label, onClick, cls) {
    const b = el('button', 'h-btn' + (cls ? ' ' + cls : ''), label);
    b.type = 'button';
    b.addEventListener('click', ev => { ev.preventDefault(); onClick(b); });
    return b;
  }
  function cmd(obj) {
    if (!state.ready) return false;
    state.sampleRun++;
    report('命令 → ' + JSON.stringify(obj));
    try {
      if (typeof window.stage?.command !== 'function') { failStage('舞台命令接口不可用'); return false; }
      window.stage.command(obj);
      setTimeout(readDiag, 350);
      return true;
    } catch (e) { report('命令出错：' + (e && e.message ? e.message : e)); return false; }
  }
  function section(title) {
    const s = el('div', 'h-sec');
    s.appendChild(el('div', 'h-title', title));
    const row = el('div', 'h-row');
    s.appendChild(row);
    return { s, row };
  }
  function rowAppend(row, nodes) { for (const n of nodes) row.appendChild(n); }

  function readDiag() {
    if (!state.ready) return;
    try {
      const d = window.stage && window.stage.debug ? window.stage.debug() : null;
      if (!d) return;
      const parts = [];
      parts.push('mood=' + d.mood, 'emotion=' + d.emotion, 'fps=' + (typeof d.fps === 'number' ? d.fps.toFixed(1) : d.fps));
      parts.push('drawables=' + d.drawables, 'canvas=' + JSON.stringify(d.canvas));
      parts.push('masks=' + (d.masks == null ? 'null' : (typeof d.masks === 'object' ? JSON.stringify(d.masks).slice(0, 140) : d.masks)));
      parts.push('zonesFrom=' + d.zonesFrom, 'quality=' + d.quality);
      const e = document.getElementById('harness-diag');
      if (e) e.textContent = parts.join(' ｜ ');
      log('diag ' + parts.join(' | '));
    } catch (e) { log('diag error ' + e); }
  }

  // 只读抽样官方舞台当前 Core 参数，不注入眨眼或呼吸数值。
  function sample(label, duration, ids) {
    const run = ++state.sampleRun;
    const raw = window.stage?.debug()?.model?.core?.getModel()?.parameters;
    if (!raw) { report(label + '：参数接口不可用'); return; }
    const stats = ids.map(id => ({ id, index: raw.ids.indexOf(id), min: Infinity, max: -Infinity }));
    const start = performance.now();
    let frames = 0;
    function read(now) {
      if (!state.ready || run !== state.sampleRun) return;
      frames++;
      for (const s of stats) {
        const value = raw.values[s.index];
        if (!Number.isFinite(value)) continue;
        s.min = Math.min(s.min, value);
        s.max = Math.max(s.max, value);
      }
      if (now - start < duration) requestAnimationFrame(read);
      else report('采样 ' + label + ' frames=' + frames + ' ' + stats.map(s => s.id + '=' + (Number.isFinite(s.min) ? s.min.toFixed(3) + '–' + s.max.toFixed(3) : '缺失')).join(' '));
    }
    requestAnimationFrame(read);
  }

  function mouth(value) {
    if (cmd({ type: 'mouth', value })) {
      const run = ++state.sampleRun;
      setTimeout(() => {
        if (run === state.sampleRun && state.ready) sample('手动口型 ' + value, 450, ['ParamMouthOpenY']);
      }, 450);
    }
  }

  function renderReady(msg) {
    const wrap = document.getElementById('harness-native');
    if (!wrap) return;
    wrap.textContent = '';
    const exps = Array.isArray(msg.expressions) ? msg.expressions : [];
    const mots = Array.isArray(msg.motions) ? msg.motions : [];
    const { s: s1, row: r1 } = section('模型自带表情（native）');
    if (exps.length) rowAppend(r1, exps.map(n => makeBtn(n, () => cmd({ type: 'emotion', name: n, hold: 5200, native: true }))));
    else r1.appendChild(el('span', 'h-muted', '（模型未提供额外表情）'));
    wrap.appendChild(s1);
    const { s: s2, row: r2 } = section('模型自带动作（native）');
    if (mots.length) rowAppend(r2, mots.map(n => makeBtn(n, () => cmd({ type: 'action', name: n, native: true }))));
    else r2.appendChild(el('span', 'h-muted', '（模型未提供额外动作）'));
    wrap.appendChild(s2);
  }

  function buildUI() {
    const root = el('div', 'harness-root');
    root.id = 'harness';

    const top = el('div', 'h-top');
    const title = el('div', 'h-name', '小鲸童 Live2D 验收器');
    const hint = el('div', 'h-hint', '正在加载舞台…'); hint.id = 'harness-hint';
    const topText = el('div', 'h-top-text'); topText.appendChild(title); topText.appendChild(hint);
    const topBtns = el('div', 'h-top-btns');
    const importBtn = makeBtn('导入模型 ZIP', () => {
      if (window.AndroidHarness && AndroidHarness.pickZip) { AndroidHarness.pickZip(); report('打开 ZIP 选择器…'); }
      else report('此环境没有 Android 文件选择桥');
    }, 'h-primary h-import');
    const toggleBtn = makeBtn('收起面板', () => {
      const collapsed = panel.classList.toggle('h-collapsed');
      toggleBtn.textContent = collapsed ? '展开面板' : '收起面板';
      toggleBtn.setAttribute('aria-expanded', String(!collapsed));
      syncControls();
    });
    topBtns.appendChild(importBtn); topBtns.appendChild(toggleBtn);
    top.appendChild(topText); top.appendChild(topBtns);
    root.appendChild(top);

    const panel = el('div', 'h-panel h-collapsed'); // 默认收起，先看角色；点“展开面板”
    panel.id = 'harness-panel';
    toggleBtn.textContent = '展开面板';
    toggleBtn.setAttribute('aria-controls', panel.id);
    toggleBtn.setAttribute('aria-expanded', 'false');
    const diag = el('div', 'h-diag', '诊断：等待模型 ready…'); diag.id = 'harness-diag';
    panel.appendChild(diag);

    const { s: sMood, row: rMood } = section('场景状态（舞台支持的 mood）');
    rowAppend(rMood, MOODS.map(([id, label]) => makeBtn(label + ' ' + id, () => cmd({ type: 'mood', mood: id }))));
    panel.appendChild(sMood);

    const { s: sEmo, row: rEmo } = section('表情（emotion）');
    rowAppend(rEmo, EMOTIONS.map(([id, label]) => makeBtn(label + ' ' + id, () => cmd({ type: 'emotion', name: id, hold: 5200 }))));
    panel.appendChild(sEmo);

    const { s: sAct, row: rAct } = section('动作（舞台内置 action）');
    rowAppend(rAct, ACTIONS.map(([id, label]) => makeBtn(label + ' ' + id, () => cmd({ type: 'action', name: id }))));
    panel.appendChild(sAct);

    const { s: sAuto, row: rAuto } = section('自动驱动：呼吸 / 眨眼 / 口型');
    rAuto.appendChild(makeBtn('呼吸/眨眼观察', () => {
      if (cmd({ type: 'mood', mood: 'idle' })) {
        report('采样 10 秒：舞台自动呼吸与眨眼，请勿切换状态。');
        sample('自动呼吸/眨眼', 10000, ['ParamBreath', 'ParamEyeLOpen', 'ParamEyeROpen']);
      }
    }));
    rAuto.appendChild(makeBtn('说话口型 say(24)', () => {
      cmd({ type: 'mouth', value: null });
      cmd({ type: 'mood', mood: 'speaking' });
      if (cmd({ type: 'say', chars: 24 })) sample('自动说话', 3000, ['ParamMouthOpenY']);
    }));
    rAuto.appendChild(makeBtn('停口型 quiet', () => {
      cmd({ type: 'quiet' });
      cmd({ type: 'mood', mood: 'idle' });
      mouth(null);
    }));
    for (const value of [0, 0.5, 1]) rAuto.appendChild(makeBtn('口型 ' + value, () => mouth(value)));
    rAuto.appendChild(makeBtn('取消口型覆盖', () => mouth(null)));
    panel.appendChild(sAuto);

    const native = el('div'); native.id = 'harness-native';
    panel.appendChild(native);

    const note = el('div', 'h-note', '说明：working/完成/异常不是 DSH Go 伙伴小屋舞台支持的 mood；工作类表现请用「模型自带动作」或表情/内置动作按钮测试。此验收器只验证模型在复用的舞台中能否加载与响应，不等同于 DSH Go 正式客户端验收。');
    panel.appendChild(note);

    root.appendChild(panel);
    document.body.appendChild(root);
    if (state.ready && state.result) renderReady(state.result);
    syncControls();
    if (lastPost) hint.textContent = lastPost;
    const importError = window.AndroidHarness?.lastImportError?.();
    if (importError) report('导入失败：' + importError);
    else if (window.AndroidHarness?.hasModel && !window.AndroidHarness.hasModel()) {
      report('尚未导入模型：点右上「导入模型 ZIP」选择角色包。');
    } else if (!state.result) {
      state.loadTimer = setTimeout(() => failStage('舞台启动超时：40 秒内未收到 ready。请查看日志或重新导入。'), 40000);
    }
    log('harness UI ready');
  }

  window.harnessOnImported = function () {
    failStage('ZIP 导入成功，正在重载舞台…');
    setTimeout(() => location.reload(), 250);
  };
  window.harnessOnImportError = function (msg) {
    report('导入失败：' + msg);
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', buildUI);
  else buildUI();

  // WebView console -> logcat
  const _consoleError = console.error;
  console.error = function (...args) { log('console.error ' + args.join(' ')); _consoleError.apply(console, args); };

  setInterval(readDiag, 1500);
})();

/* 时代少年团资料库 · 静态站点脚本（无外部依赖） */
(function () {
  'use strict';
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));
  const fmt = (n) => (n == null ? '' : String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','));

  async function fetchJSON(url) {
    const res = await fetch(url, { cache: 'no-cache' });
    if (!res.ok) throw new Error('加载失败：' + url + ' (' + res.status + ')');
    return res.json();
  }
  function debounce(fn, ms) {
    let t; return function () { const a = arguments, c = this; clearTimeout(t); t = setTimeout(() => fn.apply(c, a), ms || 120); };
  }
  function highlight(text, terms) {
    let out = esc(text);
    (terms || []).filter(Boolean).sort((a, b) => b.length - a.length).forEach(t => {
      const re = new RegExp(t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gi');
      out = out.replace(re, m => '<mark>' + m + '</mark>');
    });
    return out;
  }

  /* ---------- 全站：导航自动滚到当前项 ---------- */
  function centerActiveNav() {
    const nav = document.querySelector('.nav');
    const active = nav && nav.querySelector('a.active');
    if (!nav || !active) return;
    const navRect = nav.getBoundingClientRect();
    const aRect = active.getBoundingClientRect();
    if (aRect.left < navRect.left + 4 || aRect.right > navRect.right - 4) {
      nav.scrollLeft += (aRect.left - navRect.left) - (navRect.width - aRect.width) / 2;
    }
  }

  /* ---------- 全站：回到顶部 ---------- */
  const toTop = document.getElementById('to-top');
  if (toTop) {
    window.addEventListener('scroll', () => { toTop.classList.toggle('show', window.scrollY > 600); }, { passive: true });
    toTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  }

  /* ---------- 首页搜索 ---------- */
  const searchIndex = { data: null, loading: null, terms: [] };
  function loadSearchIndex() {
    if (searchIndex.data) return Promise.resolve(searchIndex.data);
    if (!searchIndex.loading) searchIndex.loading = fetchJSON('./data/search-index.json').then(d => { searchIndex.data = d; return d; });
    return searchIndex.loading;
  }
  function snippet(text, terms) {
    const lower = text.toLowerCase();
    let pos = -1;
    for (const t of terms) { const p = lower.indexOf(t.toLowerCase()); if (p >= 0 && (pos < 0 || p < pos)) pos = p; }
    const start = Math.max(0, pos - 46);
    const s = (start > 0 ? '…' : '') + text.slice(start, start + 170) + (start + 170 < text.length ? '…' : '');
    return highlight(s, terms);
  }
  function runGlobalSearch(q) {
    const box = $('#search-results');
    if (!box) return;
    const terms = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    searchIndex.terms = terms;
    if (!terms.length) { box.classList.remove('open'); box.innerHTML = ''; return; }
    box.classList.add('open');
    box.innerHTML = '<div class="sr-head"><span>正在搜索…</span></div>';
    loadSearchIndex().then(data => {
      const hits = [];
      for (const r of data) {
        const hay = (r.t + ' ' + r.h + ' ' + r.x).toLowerCase();
        let ok = true, score = 0;
        for (const t of terms) {
          if (hay.indexOf(t) < 0) { ok = false; break; }
          if (r.t.toLowerCase().indexOf(t) >= 0) score += 14;
          else if (r.h.toLowerCase().indexOf(t) >= 0) score += 7;
          else score += 1;
        }
        if (ok) hits.push({ r, score: score + Math.min(4, (r.x.match(new RegExp(terms[0].replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gi')) || []).length) });
      }
      hits.sort((a, b) => b.score - a.score);
      const top = hits.slice(0, 18);
      let html = '<div class="sr-head"><span>找到 <b>' + fmt(hits.length) + '</b> 个相关段落' + (hits.length > top.length ? '（显示前 ' + top.length + ' 条）' : '') + '</span><button class="chipbtn" id="sr-close">收起</button></div>';
      if (!top.length) {
        html += '<div style="padding:18px 16px;color:#5d6675">没有找到「' + esc(q) + '」。试试：演唱会、安检、F1、高考、马嘉祺、乌托邦、加冠……</div>';
      } else {
        top.forEach(({ r }) => {
          html += '<a class="sr-item" href="pages/' + r.d + '.html#' + r.i + '">' +
            '<div class="sr-title">' + highlight(r.h || r.t, terms) + ' <small>' + esc(r.n) + ' · ' + esc(r.t) + '</small></div>' +
            '<div class="sr-snippet">' + snippet(r.x, terms) + '</div></a>';
        });
      }
      box.innerHTML = html;
      const close = $('#sr-close'); if (close) close.addEventListener('click', () => box.classList.remove('open'));
    }).catch(err => { box.innerHTML = '<div class="sr-head"><span>' + esc(err.message) + '</span></div>'; });
  }
  const heroInput = $('#hero-search-input');
  if (heroInput) {
    const run = debounce(() => runGlobalSearch(heroInput.value), 140);
    heroInput.addEventListener('input', () => { loadSearchIndex(); run(); });
    heroInput.addEventListener('focus', () => { loadSearchIndex(); if (heroInput.value.trim()) runGlobalSearch(heroInput.value); });
    $('#hero-search-btn') && $('#hero-search-btn').addEventListener('click', () => { loadSearchIndex(); runGlobalSearch(heroInput.value); });
    heroInput.addEventListener('keydown', e => { if (e.key === 'Enter') { loadSearchIndex(); runGlobalSearch(heroInput.value); } });
    const params = new URLSearchParams(location.search);
    if (params.get('q')) { heroInput.value = params.get('q'); loadSearchIndex().then(() => runGlobalSearch(heroInput.value)); }
  }

  /* ---------- 成员页 ---------- */
  let SITE_DATA = null;
  function memberModal(m) {
    const modal = $('#member-modal');
    if (!modal) return;
    modal.querySelector('.modal-head').innerHTML =
      '<div class="avatar" style="--c:' + m.color + '">' + esc(m.name.slice(0, 1)) + '</div>' +
      '<div><h3>' + esc(m.name) + ' <span style="font-weight:400;font-size:14px;color:#cfd5e2">' + esc(m.en) + '</span></h3>' +
      '<div class="sub">' + esc(m.birth) + ' · ' + esc(m.birthplace) + ' · ' + esc(m.role) + '</div></div>' +
      '<button class="modal-close" aria-label="关闭">×</button>';
    const rows = [
      ['队内角色', m.role], ['粉丝名 / 应援色', m.fan_name + ' / ' + m.color_name],
      ['身高（公开）', m.height], ['院校 / 学历', m.education],
      ['成团名次', m.rank + '（2019-08-25）'], ['特点标签', (m.tags || []).join('、')]
    ];
    modal.querySelector('.modal-body').innerHTML =
      '<div class="kv">' + rows.map(r => '<div><b>' + esc(r[0]) + '</b>' + esc(r[1]) + '</div>').join('') + '</div>' +
      '<h4>一句话定位</h4><p style="margin:4px 0;font-size:14.5px">' + esc(m.bio) + '</p>' +
      '<h4>关键节点</h4><ul>' + (m.highlights || []).map(x => '<li>' + esc(x) + '</li>').join('') + '</ul>' +
      '<h4>观演/作品提示</h4><p style="margin:4px 0;font-size:14px;color:#4b5363">' + esc(m.tip || '') + '</p>' +
      '<div class="modal-actions">' +
        '<a class="btn" href="pages/' + m.doc + '.html">打开完整档案 →</a>' +
        '<a class="btn ghost" href="timeline.html?actor=' + encodeURIComponent(m.name) + '">看 TA 的时间线</a>' +
      '</div>';
    modal.classList.add('open');
    document.body.style.overflow = 'hidden';
    const close = () => { modal.classList.remove('open'); document.body.style.overflow = ''; };
    modal.querySelector('.modal-close').addEventListener('click', close);
    modal.onclick = e => { if (e.target === modal) close(); };
    document.addEventListener('keydown', function escClose(e) { if (e.key === 'Escape') { close(); document.removeEventListener('keydown', escClose); } });
  }
  async function initMembers() {
    const grid = $('#members-grid');
    if (!grid) return;
    try {
      SITE_DATA = await fetchJSON('./data/site.json');
      grid.innerHTML = SITE_DATA.members.map(m =>
        '<article class="card member-card" data-id="' + m.id + '" style="--c:' + m.color + '">' +
        '<div class="colorbar"></div>' +
        '<div class="m-top"><div class="avatar" style="--c:' + m.color + '">' + esc(m.name.slice(0, 1)) + '</div>' +
        '<div><h3>' + esc(m.name) + '</h3><div class="en"><span class="en-name">' + esc(m.en) + '</span><span class="sep"> · </span><span class="birth">' + esc(m.birth) + '</span></div></div></div>' +
        '<div class="role">' + esc(m.role) + '</div>' +
        '<p>' + esc(m.bio) + '</p>' +
        '<div class="facts">' + (m.tags || []).slice(0, 4).map(t => '<span class="chip">' + esc(t) + '</span>').join('') + '</div>' +
        '<div class="meta" style="margin-top:10px">粉丝名：' + esc(m.fan_name) + ' · 应援色：' + esc(m.color_name) + '</div>' +
        '</article>'
      ).join('');
      $$('.member-card', grid).forEach(c => c.addEventListener('click', () => {
        const m = SITE_DATA.members.find(x => x.id === c.dataset.id);
        if (m) memberModal(m);
      }));
      const hash = location.hash.replace('#', '');
      if (hash) { const m = SITE_DATA.members.find(x => x.id === hash); if (m) memberModal(m); }
    } catch (e) { grid.innerHTML = '<div class="notice">' + esc(e.message) + '</div>'; }
  }

  /* ---------- 年表页 ---------- */
  const CAT_LABEL = { all: '全部', '团体': '团体', '成员': '成员', '作品': '作品', '演出': '演出', '奖项': '奖项', '商务': '商务', '事件': '事件', '前史': '前史' };
  async function initTimeline() {
    const root = $('#timeline-root');
    if (!root) return;
    try {
      const data = await fetchJSON('./data/timeline.json');
      const params = new URLSearchParams(location.search);
      const state = { year: params.get('year') || 'all', cat: 'all', actor: params.get('actor') || 'all', q: '' };
      const years = Array.from(new Set(data.map(x => (x.date || '').slice(0, 4)))).filter(Boolean).sort();
      const actors = Array.from(new Set(data.flatMap(x => (x.actors || '').split(/[\/、,，]/).map(s => s.trim()).filter(Boolean)))).sort();
      const yj = $('#year-jump'), catBox = $('#cat-filters'), actorSel = $('#actor-select'), qInput = $('#timeline-q'), countEl = $('#timeline-count');
      yj.innerHTML = '<button class="chipbtn' + (state.year === 'all' ? ' active' : '') + '" data-year="all">全部</button>' + years.map(y => '<button class="chipbtn' + (state.year === y ? ' active' : '') + '" data-year="' + y + '">' + y + '</button>').join('');
      catBox.innerHTML = Object.keys(CAT_LABEL).map(k => '<option value="' + k + '">' + CAT_LABEL[k] + '</option>').join('');
      actorSel.innerHTML = '<option value="all">全部人物</option>' + actors.map(a => '<option value="' + esc(a) + '">' + esc(a) + '</option>').join('');
      if (state.actor !== 'all') { actorSel.value = state.actor; }
      function render() {
        const terms = state.q.toLowerCase().split(/\s+/).filter(Boolean);
        const list = data.filter(x => {
          if (state.year !== 'all' && !(x.date || '').startsWith(state.year)) return false;
          if (state.cat !== 'all' && x.cat !== state.cat) return false;
          if (state.actor !== 'all' && !(x.actors || '').includes(state.actor) && !(x.event || '').includes(state.actor)) return false;
          if (terms.length) { const hay = (x.date + ' ' + x.event + ' ' + (x.actors || '')).toLowerCase(); if (!terms.every(t => hay.includes(t))) return false; }
          return true;
        });
        countEl.textContent = '共 ' + fmt(list.length) + ' 条（总收录 ' + fmt(data.length) + ' 条）';
        let html = '<div class="timeline">';
        let lastYear = '';
        list.forEach(x => {
          const y = (x.date || '').slice(0, 4);
          if (y && y !== lastYear) { /* handled by CSS gap */ lastYear = y; }
          html += '<div class="tl-item"><div class="tl-date">' + esc(x.date) + ' <span class="chip ' + (x.cat === '事件' ? 'red' : x.cat === '演出' ? 'yellow' : x.cat === '作品' ? 'blue' : '') + '">' + esc(x.cat || '团体') + '</span></div>' +
            '<div class="tl-body"><div class="ev">' + esc(x.event) + '</div>' + (x.actors ? '<div class="actors">' + esc(x.actors) + '</div>' : '') + '</div></div>';
        });
        html += '</div>';
        if (!list.length) html = '<div class="notice">没有匹配的事件，试试清空筛选或换关键词。</div>';
        root.innerHTML = html;
      }
      yj.addEventListener('click', e => { const b = e.target.closest('button[data-year]'); if (!b) return; state.year = b.dataset.year; $$('button', yj).forEach(x => x.classList.toggle('active', x === b)); render(); });
      catBox.addEventListener('change', () => { state.cat = catBox.value; render(); });
      actorSel.addEventListener('change', () => { state.actor = actorSel.value; render(); });
      qInput && qInput.addEventListener('input', debounce(() => { state.q = qInput.value; render(); }, 120));
      render();
    } catch (e) { root.innerHTML = '<div class="notice">' + esc(e.message) + '</div>'; }
  }

  /* ---------- 事件页 ---------- */
  function statusClass(s) {
    s = (s || '').toLowerCase();
    if (/否认|辟谣|道歉|更正|解决|和解|未受伤|落实/.test(s)) return 'solved';
    if (/调查|审查|进行|未结|无最终|待核|未获/.test(s)) return 'ongoing';
    if (/取消|未举办/.test(s)) return 'cancelled';
    return '';
  }
  async function initEvents() {
    const root = $('#events-root');
    if (!root) return;
    try {
      const data = await fetchJSON('./data/controversies.json');
      const qInput = $('#events-q'), yearSel = $('#events-year'), typeSel = $('#events-type'), countEl = $('#events-count');
      const years = Array.from(new Set(data.map(x => (x.date || '').slice(0, 4)))).filter(Boolean).sort();
      const types = Array.from(new Set(data.map(x => x.type).filter(Boolean)));
      yearSel.innerHTML = '<option value="all">全部年份</option>' + years.map(y => '<option value="' + y + '">' + y + '</option>').join('');
      typeSel.innerHTML = '<option value="all">全部类型</option>' + types.map(t => '<option value="' + esc(t) + '">' + esc(t) + '</option>').join('');
      const state = { q: '', year: 'all', type: 'all' };
      function render() {
        const terms = state.q.toLowerCase().split(/\s+/).filter(Boolean);
        const list = data.filter(x => {
          if (state.year !== 'all' && !(x.date || '').startsWith(state.year)) return false;
          if (state.type !== 'all' && x.type !== state.type) return false;
          if (terms.length) { const hay = (x.date + ' ' + x.event + ' ' + x.notes + ' ' + x.type + ' ' + x.status).toLowerCase(); if (!terms.every(t => hay.includes(t))) return false; }
          return true;
        }).slice().sort((a, b) => (b.date || '').localeCompare(a.date || ''));
        countEl.textContent = '共 ' + fmt(list.length) + ' 起（总收录 ' + fmt(data.length) + ' 起）';
        root.innerHTML = list.map(x =>
          '<article class="card event-card">' +
          '<div class="ev-head"><span class="ev-date">' + esc(x.date) + '</span><span class="chip">' + esc(x.type || '事件') + '</span><span class="status ' + statusClass(x.status) + '">' + esc(x.status || '记录') + '</span></div>' +
          '<h3>' + esc(x.event) + '</h3>' +
          (x.notes ? '<p>' + esc(x.notes) + '</p>' : '') +
          '<a class="meta" href="pages/doc-07.html">查看完整档案 →</a>' +
          '</article>'
        ).join('') || '<div class="notice">没有匹配的事件。</div>';
      }
      qInput && qInput.addEventListener('input', debounce(() => { state.q = qInput.value; render(); }, 120));
      yearSel.addEventListener('change', () => { state.year = yearSel.value; render(); });
      typeSel.addEventListener('change', () => { state.type = typeSel.value; render(); });
      render();
    } catch (e) { root.innerHTML = '<div class="notice">' + esc(e.message) + '</div>'; }
  }

  /* ---------- 作品页 ---------- */
  function tableHTML(cols, rows) {
    return '<div class="scroll-hint">← 左右滑动查看完整表格 →</div><div class="table-wrap"><table class="data"><thead><tr>' + cols.map(c => '<th>' + esc(c) + '</th>').join('') + '</tr></thead><tbody>' +
      rows.map(r => '<tr>' + r.map(c => '<td>' + c + '</td>').join('') + '</tr>').join('') + '</tbody></table></div>';
  }
  async function initWorks() {
    const root = $('#works-root');
    if (!root) return;
    try {
      const w = await fetchJSON('./data/works.json');
      const tabs = $$('.tab');
      const panels = {};
      const qInput = $('#works-q');
      const renderers = {
        albums: () => tableHTML(['类型', '专辑', '发行', '曲目/备注'], w.albums.map(a => [esc(a.type), '<b>' + esc(a.title) + '</b>', esc(a.date), esc(a.notes)])),
        singles: () => tableHTML(['日期', '名称', '类型', '备注'], w.singles.map(s => [esc(s.date), '<b>' + esc(s.title) + '</b>', esc(s.type), esc(s.notes)])),
        solo: () => tableHTML(['成员', '日期', '作品', '类型', '备注'], w.solo.map(s => [esc(s.member), esc(s.date), '<b>' + esc(s.title) + '</b>', esc(s.type), esc(s.notes)])),
        concerts: () => tableHTML(['开始', '结束', '名称', '城市', '场馆', '场次', '备注'], w.concerts.map(c => [esc(c.start), esc(c.end), '<b>' + esc(c.name) + '</b>', esc(c.city), esc(c.venue), esc(c.shows), esc(c.notes)])),
        variety: () => tableHTML(['开始', '结束', '节目', '期数', '备注'], w.variety.map(v => [esc(v.start), esc(v.end), '<b>' + esc(v.title) + '</b>', esc(v.episodes), esc(v.notes)])),
        awards: () => tableHTML(['日期', '奖项', '奖项/作品', '结果', '范围'], w.awards.map(a => [esc(a.date), esc(a.award), '<b>' + esc(a.item) + '</b>', esc(a.result), esc(a.scope)])),
        endorsements: () => tableHTML(['日期', '品牌', '身份', '备注'], w.endorsements.map(e => [esc(e.date), '<b>' + esc(e.brand) + '</b>', esc(e.role), esc(e.notes)])),
        magazines: () => tableHTML(['时间', '杂志/项目', '成员/团体', '备注'], w.magazines.map(m => [esc(m.date), '<b>' + esc(m.title) + '</b>', esc(m.who), esc(m.notes)]))
      };
      Object.keys(renderers).forEach(k => { const p = document.getElementById('panel-' + k); if (p) { p.innerHTML = renderers[k](); panels[k] = p; } });
      const ld = document.getElementById('works-loading'); if (ld) ld.style.display = 'none';
      function show(k) {
        tabs.forEach(t => t.classList.toggle('active', t.dataset.tab === k));
        Object.keys(panels).forEach(x => { panels[x].style.display = x === k ? '' : 'none'; });
      }
      tabs.forEach(t => t.addEventListener('click', () => { show(t.dataset.tab); applyFilter(); }));
      const wantTab = new URLSearchParams(location.search).get('tab');
      if (wantTab && panels[wantTab]) show(wantTab);
      function applyFilter() {
        const q = (qInput && qInput.value || '').trim().toLowerCase();
        Object.keys(panels).forEach(k => {
          const active = tabs.find(t => t.classList.contains('active'));
          if (!active || active.dataset.tab !== k) return;
          const terms = q.split(/\s+/).filter(Boolean);
          $$('tbody tr', panels[k]).forEach(tr => {
            const hay = tr.textContent.toLowerCase();
            tr.style.display = (!terms.length || terms.every(t => hay.includes(t))) ? '' : 'none';
          });
        });
      }
      qInput && qInput.addEventListener('input', debounce(applyFilter, 100));
      if (tabs.length) show(tabs[0].dataset.tab);
    } catch (e) { root.innerHTML = '<div class="notice">' + esc(e.message) + '</div>'; }
  }

  /* ---------- 资料库列表 ---------- */
  async function initLibrary() {
    const root = $('#library-root');
    if (!root) return;
    try {
      const docs = await fetchJSON('./data/docs.json');
      const qInput = $('#library-q'), countEl = $('#library-count');
      const groups = {};
      docs.forEach(d => { (groups[d.group] = groups[d.group] || []).push(d); });
      function render(q) {
        const terms = (q || '').trim().toLowerCase().split(/\s+/).filter(Boolean);
        let shown = 0;
        let html = '';
        Object.keys(groups).forEach(g => {
          const list = groups[g].filter(d => !terms.length || terms.every(t => (d.num + ' ' + d.title + ' ' + d.desc + ' ' + g).toLowerCase().includes(t)));
          if (!list.length) return;
          shown += list.length;
          html += '<h2 style="font-size:18px;margin:22px 0 10px">' + esc(g) + '</h2><div class="bookshelf">';
          list.forEach(d => {
            html += '<a class="book" href="pages/' + d.slug + '.html"><div class="num">' + esc(d.num) + '</div><div><h3>' + esc(d.title) + '</h3><p>' + esc(d.desc) + '</p><div class="meta">' + fmt(d.chars) + ' 字符 · ' + fmt(d.cjk) + ' 汉字</div></div></a>';
          });
          html += '</div>';
        });
        root.innerHTML = html || '<div class="notice">没有匹配的文件。</div>';
        if (countEl) countEl.textContent = '显示 ' + shown + ' / ' + docs.length + ' 个文件';
      }
      qInput && qInput.addEventListener('input', debounce(() => render(qInput.value), 100));
      render('');
    } catch (e) { root.innerHTML = '<div class="notice">' + esc(e.message) + '</div>'; }
  }

  document.addEventListener('DOMContentLoaded', () => {
    centerActiveNav();
    initMembers();
    initTimeline();
    initEvents();
    initWorks();
    initLibrary();
  });
})();

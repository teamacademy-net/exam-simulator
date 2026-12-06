/* Excel (.xlsx) exam import for the admin page.
   Reads the workbook in the browser (no outside library) and turns it into the same exam JSON
   that "Upload JSON" accepts, then checks it with ExamFormat.normalize.

   Sheets (names are not case-sensitive; columns are found by their header text, in any order):
     Exam Info     Field | Value            id, title, category, level, provider, description, durationMinutes,
                                            passingScore, shuffleQuestions, shuffleOptions, examOnly, practiceOnly,
                                            breaks (one per line: "30, 10" = 10 min after question 30),
                                            instructions (one per line)
     Domains       key | name
     Questions     one row per question: id, type, domain, caseStudy, text, image, imageAlt,
                   Option A … Option H, optionImages ("A: images/x.png", one per line), answer,
                   explanation, explanationImage, explanationImageAlt, fixedOrder, tilesTitle, slotsTitle, reuse
     Answer Areas  one row per part: questionId | part | text | options | answer
                   part = box (hotspot), slot / tile / distractor (drag and drop), step (sequence or order),
                          statement (Yes/No), pair (match)
     Case Studies  one row per tab: caseId | caseTitle | sectionTitle | sectionText
   New lines inside a cell (Alt+Enter) are kept, so tables and code blocks work as in JSON.
   A row whose first cell starts with # is a note and is skipped. */
(function () {
  'use strict';

  const NOT_XLSX = 'This is not an Excel workbook (.xlsx). In Excel, use File → Save As → Excel Workbook (.xlsx).';

  /* ---------- zip ---------- */
  async function inflate(data) {
    if (typeof DecompressionStream !== 'function') throw new Error('This browser cannot read Excel files. Please use a recent Chrome, Edge, Firefox or Safari.');
    const stream = new Blob([data]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
    return new Uint8Array(await new Response(stream).arrayBuffer());
  }

  function unzip(buf) {
    const u8 = new Uint8Array(buf);
    const dv = new DataView(buf);
    if (u8.length > 8 && u8[0] === 0xd0 && u8[1] === 0xcf && u8[2] === 0x11 && u8[3] === 0xe0) {
      throw new Error('This file is an old .xls workbook or is password-protected. In Excel, remove the password and use File → Save As → Excel Workbook (.xlsx).');
    }
    let eocd = -1;
    for (let i = u8.length - 22; i >= Math.max(0, u8.length - 65557); i--) {
      if (dv.getUint32(i, true) === 0x06054b50) { eocd = i; break; }
    }
    if (eocd < 0) throw new Error(NOT_XLSX);
    const count = dv.getUint16(eocd + 10, true);
    let p = dv.getUint32(eocd + 16, true);
    const files = {};
    const dec = new TextDecoder();
    for (let k = 0; k < count; k++) {
      if (p + 46 > u8.length || dv.getUint32(p, true) !== 0x02014b50) throw new Error(NOT_XLSX);
      const method = dv.getUint16(p + 10, true);
      const csize = dv.getUint32(p + 20, true);
      const nlen = dv.getUint16(p + 28, true), xlen = dv.getUint16(p + 30, true), clen = dv.getUint16(p + 32, true);
      const off = dv.getUint32(p + 42, true);
      files[dec.decode(u8.subarray(p + 46, p + 46 + nlen))] = { method, csize, off };
      p += 46 + nlen + xlen + clen;
    }
    return {
      has: (name) => !!files[name],
      async text(name) {
        const f = files[name];
        if (!f) return null;
        const start = f.off + 30 + dv.getUint16(f.off + 26, true) + dv.getUint16(f.off + 28, true);
        const data = u8.subarray(start, start + f.csize);
        if (f.method === 0) return dec.decode(data);
        if (f.method === 8) return dec.decode(await inflate(data));
        throw new Error(NOT_XLSX);
      }
    };
  }

  /* ---------- workbook ---------- */
  const xml = (s) => new DOMParser().parseFromString(s, 'application/xml');
  const kids = (el, name) => Array.from(el ? el.children : []).filter((c) => c.localName === name);
  const all = (el, name) => (el ? Array.from(el.getElementsByTagNameNS('*', name)) : []);
  // Excel writes some characters as _x000D_; new lines become \n.
  const clean = (s) => String(s).replace(/_x([0-9A-Fa-f]{4})_/g, (m, h) => String.fromCharCode(parseInt(h, 16))).replace(/\r\n?/g, '\n');
  const runText = (el) => {   // text of <si> / <is>, without phonetic hints
    const t = kids(el, 't');
    if (t.length) return t.map((x) => x.textContent).join('');
    return kids(el, 'r').map((r) => kids(r, 't').map((x) => x.textContent).join('')).join('');
  };
  function colIndex(ref) {
    const m = /^([A-Z]+)/i.exec(ref || '');
    if (!m) return -1;
    let n = 0;
    for (const ch of m[1].toUpperCase()) n = n * 26 + (ch.charCodeAt(0) - 64);
    return n - 1;
  }

  async function readWorkbook(buf) {
    const zip = unzip(buf);
    const wbText = await zip.text('xl/workbook.xml');
    if (!wbText) throw new Error(NOT_XLSX);
    const rels = {};
    const relText = await zip.text('xl/_rels/workbook.xml.rels');
    if (relText) all(xml(relText).documentElement, 'Relationship').forEach((r) => { rels[r.getAttribute('Id')] = r.getAttribute('Target'); });
    const shared = [];
    const ssText = await zip.text('xl/sharedStrings.xml');
    if (ssText) kids(xml(ssText).documentElement, 'si').forEach((si) => shared.push(clean(runText(si))));
    const sheets = {};
    const list = all(xml(wbText).documentElement, 'sheet');
    for (let i = 0; i < list.length; i++) {
      const s = list[i];
      const rid = s.getAttributeNS('http://schemas.openxmlformats.org/officeDocument/2006/relationships', 'id') || s.getAttribute('r:id');
      let target = rels[rid] || `worksheets/sheet${i + 1}.xml`;
      target = target.startsWith('/') ? target.slice(1) : 'xl/' + target.replace(/^\.\//, '');
      const text = await zip.text(target);
      if (!text) continue;
      const rows = [];
      all(xml(text).documentElement, 'row').forEach((row, ri) => {
        const r = Number(row.getAttribute('r')) || ri + 1;
        const cells = [];
        let next = 0;
        kids(row, 'c').forEach((c) => {
          const ci = c.getAttribute('r') ? colIndex(c.getAttribute('r')) : next;
          next = ci + 1;
          const t = c.getAttribute('t');
          const v = kids(c, 'v')[0];
          let val = null;
          if (t === 's') val = v ? shared[Number(v.textContent)] : null;
          else if (t === 'inlineStr') { const is = kids(c, 'is')[0]; val = is ? clean(runText(is)) : null; }
          else if (t === 'b') val = v ? v.textContent.trim() === '1' : null;
          else if (t === 'e') val = null;
          else if (v) val = t === 'str' || t === 'd' ? clean(v.textContent) : Number(v.textContent);
          if (val !== null && val !== '' && !(typeof val === 'number' && Number.isNaN(val))) cells[ci] = val;
        });
        rows.push({ r, cells });
      });
      sheets[String(s.getAttribute('name') || `Sheet${i + 1}`)] = rows;
    }
    return sheets;
  }

  /* ---------- workbook → exam JSON ---------- */
  const key = (s) => String(s == null ? '' : s).toLowerCase().replace(/[^a-z0-9]/g, '');
  const txt = (v) => (v == null ? '' : typeof v === 'number' ? String(v) : typeof v === 'boolean' ? (v ? 'TRUE' : 'FALSE') : String(v));
  const trim = (v) => txt(v).trim();
  function bool(v, where) {
    if (v == null || v === '') return undefined;
    if (typeof v === 'boolean') return v;
    const s = key(v);
    if (['true', 'yes', 'y', '1'].includes(s)) return true;
    if (['false', 'no', 'n', '0'].includes(s)) return false;
    throw new Error(`${where}: write TRUE or FALSE (found "${trim(v)}").`);
  }
  const lines = (v) => txt(v).split('\n').map((s) => s.trim()).filter(Boolean);

  function findSheet(sheets, ...names) {
    const want = names.map(key);
    const name = Object.keys(sheets).find((n) => want.includes(key(n)));
    return name ? { name, rows: sheets[name] } : null;
  }

  // Header row → { column key: index }, data rows → [{ r, get(k) }]
  function table(sheet, aliases) {
    const nonEmpty = sheet.rows.filter((x) => x.cells.some((c) => c != null && trim(c) !== ''));
    if (!nonEmpty.length) return [];
    const head = nonEmpty[0];
    const map = {};
    head.cells.forEach((h, i) => {
      const k = key(h);
      for (const [name, al] of Object.entries(aliases)) if (al.includes(k) && map[name] == null) map[name] = i;
    });
    return nonEmpty.slice(1)
      .filter((x) => !trim(x.cells.find((c) => c != null && trim(c) !== '')).startsWith('#'))
      .map((x) => ({ r: x.r, get: (k) => (map[k] == null ? undefined : x.cells[map[k]]), has: (k) => map[k] != null }));
  }

  const Q_COLS = {
    id: ['id', 'questionid'], type: ['type', 'questiontype'], domain: ['domain'], caseStudy: ['casestudy', 'caseid', 'case'],
    text: ['text', 'question', 'questiontext'], image: ['image', 'exhibit', 'questionimage'], imageAlt: ['imagealt', 'exhibitalt'],
    optionImages: ['optionimages', 'optionimage'], answer: ['answer', 'correctanswer', 'answers'],
    explanation: ['explanation', 'justification'], explanationImage: ['explanationimage', 'justificationimage'],
    explanationImageAlt: ['explanationimagealt', 'justificationimagealt'], fixedOrder: ['fixedorder'],
    tilesTitle: ['tilestitle'], slotsTitle: ['slotstitle'], reuse: ['reuse']
  };
  'ABCDEFGH'.split('').forEach((L) => { Q_COLS['opt' + L] = ['option' + L.toLowerCase(), L.toLowerCase(), 'opt' + L.toLowerCase()]; });
  const A_COLS = { q: ['questionid', 'question', 'id'], part: ['part', 'kind', 'parttype'], text: ['text', 'label', 'statement', 'item'],
    options: ['options', 'choices'], answer: ['answer', 'correctanswer', 'match'] };
  const C_COLS = { id: ['caseid', 'id', 'casestudy'], title: ['casetitle', 'title'], st: ['sectiontitle', 'tab', 'tabtitle'], sx: ['sectiontext', 'text'] };
  const PARTS = { box: 'box', boxes: 'box', slot: 'slot', slots: 'slot', tile: 'tile', tiles: 'tile', item: 'tile',
    distractor: 'distractor', extra: 'distractor', step: 'step', steps: 'step', sequence: 'step',
    statement: 'statement', statements: 'statement', pair: 'pair', pairs: 'pair' };
  const PARTS_FOR = { hotspot: ['box'], dragdrop: ['slot', 'tile', 'distractor', 'step'], yesno: ['statement'], order: ['step'], match: ['pair', 'distractor'] };
  const TYPE_KEY = { single: 'single', mcq: 'single', multiplechoice: 'single', multiple: 'multiple', multipleselect: 'multiple',
    multipleresponse: 'multiple', truefalse: 'truefalse', tf: 'truefalse', hotspot: 'hotspot', hotarea: 'hotspot',
    dragdrop: 'dragdrop', draganddrop: 'dragdrop', yesno: 'yesno', order: 'order', ordering: 'order', match: 'match', matching: 'match' };

  // Same list order every upload; mixes tiles so the list does not give the answer order away.
  function mixed(list, seed) {
    let h = 2166136261;
    for (const ch of String(seed)) h = Math.imul(h ^ ch.charCodeAt(0), 16777619);
    const rnd = () => { h += 0x6d2b79f5; let t = h; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    const a = list.slice();
    for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
    return a;
  }

  function examInfo(sheets) {
    const s = findSheet(sheets, 'Exam Info', 'ExamInfo', 'Exam', 'Info', 'Settings');
    if (!s) throw new Error('The workbook needs an "Exam Info" sheet (Field | Value). Start from the Excel template on the Exams tab.');
    const def = {};
    const rows = s.rows.filter((x) => x.cells.some((c) => c != null && trim(c) !== ''));
    const FIELDS = { id: 'id', examid: 'id', title: 'title', category: 'category', level: 'level', provider: 'provider', description: 'description',
      durationminutes: 'durationMinutes', duration: 'durationMinutes', passingscore: 'passingScore', passmark: 'passingScore',
      shufflequestions: 'shuffleQuestions', shuffleoptions: 'shuffleOptions', examonly: 'examOnly', practiceonly: 'practiceOnly',
      breaks: 'breaks', instructions: 'instructions' };
    rows.forEach((x) => {
      const f = FIELDS[key(x.cells[0])];
      if (!f) return;
      const v = x.cells[1];
      const where = `Exam Info sheet, row ${x.r} (${f})`;
      if (v == null || trim(v) === '') return;
      if (['shuffleQuestions', 'shuffleOptions', 'examOnly', 'practiceOnly'].includes(f)) def[f] = bool(v, where);
      else if (f === 'durationMinutes' || f === 'passingScore') {
        const n = Number(trim(v).replace(/%$/, ''));
        if (!(n > 0)) throw new Error(`${where}: write a number (found "${trim(v)}").`);
        def[f] = f === 'passingScore' && n > 0 && n <= 1 && typeof v === 'number' ? Math.round(n * 100) : n;   // 70% typed as a percentage
      } else if (f === 'instructions') def.instructions = lines(v);
      else if (f === 'breaks') {
        def.breaks = lines(v).map((ln) => {
          const nums = ln.match(/\d+/g) || [];
          if (nums.length < 2) throw new Error(`${where}: write each break as "after question, minutes", like "30, 10" (found "${ln}").`);
          return { afterQuestion: Number(nums[0]), minutes: Number(nums[1]) };
        });
      } else def[f] = trim(v);
    });
    if (!def.breaks) def.breaks = [];
    return def;
  }

  function toExam(sheets) {
    const def = examInfo(sheets);

    const dSheet = findSheet(sheets, 'Domains', 'Domain');
    if (dSheet) {
      const domains = {};
      table(dSheet, { k: ['key', 'id', 'domainkey'], n: ['name', 'domainname', 'title'] }).forEach((x) => {
        const k = trim(x.get('k'));
        if (!k) return;
        if (/\s/.test(k)) throw new Error(`Domains sheet, row ${x.r}: the key "${k}" must be one word (no spaces), like "prepare".`);
        domains[k] = trim(x.get('n')) || k;
      });
      if (Object.keys(domains).length) def.domains = domains;
    }

    const qSheet = findSheet(sheets, 'Questions', 'Question');
    if (!qSheet) throw new Error('The workbook needs a "Questions" sheet. Start from the Excel template on the Exams tab.');
    const qRows = table(qSheet, Q_COLS);
    if (qRows.length && !qRows[0].has('text')) throw new Error('Questions sheet: the first row must hold the column names (id, type, text, …). Start from the Excel template.');
    const questions = []; const byId = {}; const rowOf = [];
    qRows.forEach((x) => {
      const where = `Questions sheet, row ${x.r}`;
      const id = trim(x.get('id')) || `q${questions.length + 1}`;
      if (byId[id]) throw new Error(`${where}: the id "${id}" is already used in row ${byId[id].r}.`);
      const rawType = key(x.get('type'));
      const type = TYPE_KEY[rawType];
      if (!type) throw new Error(`${where} (${id}): ${rawType ? `unknown type "${trim(x.get('type'))}"` : 'the type is empty'}. Use single, multiple, truefalse, hotspot, dragdrop, yesno, order or match.`);
      const q = { id, type };
      const put = (k, v) => { if (v !== undefined && v !== '') q[k] = v; };
      put('domain', trim(x.get('domain')));
      put('caseStudy', trim(x.get('caseStudy')));
      put('text', txt(x.get('text')).replace(/^\n+|\s+$/g, ''));
      put('image', trim(x.get('image')));
      put('imageAlt', trim(x.get('imageAlt')));
      put('explanation', txt(x.get('explanation')).replace(/^\n+|\s+$/g, ''));
      put('explanationImage', trim(x.get('explanationImage')));
      put('explanationImageAlt', trim(x.get('explanationImageAlt')));
      put('fixedOrder', bool(x.get('fixedOrder'), `${where}, fixedOrder`));
      put('tilesTitle', trim(x.get('tilesTitle')));
      put('slotsTitle', trim(x.get('slotsTitle')));
      put('reuse', bool(x.get('reuse'), `${where}, reuse`));
      if (!q.text) throw new Error(`${where} (${id}): the question text is empty.`);

      if (type === 'single' || type === 'multiple') {
        const imgs = {};
        lines(x.get('optionImages')).forEach((ln) => {
          const m = /^([A-Ha-h])\s*[:=)\-.]\s*(\S.*)$/.exec(ln);
          if (!m) throw new Error(`${where} (${id}), optionImages: write one image per line, like "A: images/pl300/q5-a.png" (found "${ln}").`);
          imgs[m[1].toUpperCase()] = m[2].trim();
        });
        const letters = 'ABCDEFGH'.split('');
        let last = -1;
        letters.forEach((L, i) => { if (trim(x.get('opt' + L)) || imgs[L]) last = i; });
        if (last < 1) throw new Error(`${where} (${id}): a ${type} question needs at least 2 options (columns Option A, Option B, …).`);
        const texts = [];
        q.options = letters.slice(0, last + 1).map((L, i) => {
          const t = txt(x.get('opt' + L)).replace(/^\n+|\s+$/g, '');
          if (!t && !imgs[L]) throw new Error(`${where} (${id}): Option ${L} is empty, but a later option is filled. Fill the options from A without gaps.`);
          texts.push(t);
          return imgs[L] ? { text: t, image: imgs[L] } : t;
        });
        const raw = x.get('answer');
        const a = trim(raw);
        if (!a) throw new Error(`${where} (${id}): the answer is empty. Write the letter of the correct option${type === 'multiple' ? 's, like "A, C"' : ', like "B"'}.`);
        let ans;
        const exact = texts.findIndex((t) => t && t === a);
        if (exact >= 0) ans = [String.fromCharCode(97 + exact)];
        else if (/^[a-h](\s*[,;/&+ ]\s*(and\s+)?[a-h])*$/i.test(a)) ans = a.toLowerCase().match(/[a-h]/g);
        else if (/^[a-h]{2,8}$/i.test(a)) ans = a.toLowerCase().split('');
        else throw new Error(`${where} (${id}): the answer "${a}" is not an option letter. Write ${type === 'multiple' ? '"A, C"' : '"B"'} (letters of the correct options).`);
        const bad = ans.find((L) => L.charCodeAt(0) - 97 > last);
        if (bad) throw new Error(`${where} (${id}): the answer uses ${bad.toUpperCase()}, but there is no Option ${bad.toUpperCase()}.`);
        q.answer = type === 'single' ? ans[0] : ans;
        if (type === 'single' && ans.length > 1) throw new Error(`${where} (${id}): type "single" has one answer, but "${a}" lists ${ans.length}. Use type "multiple".`);
      } else if (type === 'truefalse') {
        const v = x.get('answer');
        const b = bool(v, `${where} (${id}), answer`);
        if (b === undefined) throw new Error(`${where} (${id}): a truefalse question needs TRUE or FALSE in the answer column.`);
        q.answer = b;
      }
      questions.push(q); byId[id] = { q, r: x.r, type, parts: [] };
      rowOf.push(x.r);
    });
    if (!questions.length) throw new Error('The Questions sheet has no questions. Add one row per question under the column names.');

    // Answer Areas
    const aSheet = findSheet(sheets, 'Answer Areas', 'AnswerAreas', 'Answers', 'Parts');
    if (aSheet) {
      table(aSheet, A_COLS).forEach((x) => {
        const where = `Answer Areas sheet, row ${x.r}`;
        const qid = trim(x.get('q'));
        if (!qid) throw new Error(`${where}: the questionId is empty. Write the id of the question this row belongs to.`);
        const owner = byId[qid];
        if (!owner) throw new Error(`${where}: there is no question with id "${qid}" in the Questions sheet.`);
        const part = PARTS[key(x.get('part'))];
        if (!part) throw new Error(`${where}: the part "${trim(x.get('part'))}" is not known. Use box, slot, tile, distractor, step, statement or pair.`);
        if (!(PARTS_FOR[owner.type] || []).includes(part)) {
          throw new Error(`${where}: a "${part}" row cannot belong to ${qid}, which is a ${owner.type} question${PARTS_FOR[owner.type] ? ` (use ${PARTS_FOR[owner.type].join(', ')})` : ' (its options and answer go in the Questions sheet)'}.`);
        }
        owner.parts.push({ part, r: x.r, text: txt(x.get('text')).replace(/^\n+|\s+$/g, ''), options: x.get('options'), answer: x.get('answer') });
      });
    }

    Object.values(byId).forEach(({ q, r, type, parts }) => {
      const where = `Questions sheet, row ${r} (${q.id})`;
      const of = (p) => parts.filter((x) => x.part === p);
      const need = (p, what) => { if (!of(p).length) throw new Error(`${where}: a ${type} question needs ${what} in the Answer Areas sheet (questionId "${q.id}").`); };
      const rowWhere = (x) => `Answer Areas sheet, row ${x.r}`;
      if (type === 'hotspot') {
        need('box', '"box" rows (one per drop-down)');
        q.boxes = of('box').map((x) => {
          const options = lines(x.options);
          if (options.length < 2) throw new Error(`${rowWhere(x)}: a box needs at least 2 options in the options cell, one per line (Alt+Enter between them).`);
          const a = trim(x.answer);
          if (!a) throw new Error(`${rowWhere(x)}: the answer is empty. Copy the correct option exactly, or write its letter.`);
          if (!options.includes(a) && !(/^[a-z]$/i.test(a) && a.toLowerCase().charCodeAt(0) - 97 < options.length)) {
            throw new Error(`${rowWhere(x)}: the answer "${a}" is not one of this box's options. Copy it exactly (same spaces and capitals).`);
          }
          return { label: x.text, options, answer: a };
        });
      } else if (type === 'yesno') {
        need('statement', '"statement" rows');
        q.statements = of('statement').map((x) => {
          const a = typeof x.answer === 'boolean' ? (x.answer ? 'Yes' : 'No') : trim(x.answer);
          if (!['yes', 'no', 'y', 'n', 'true', 'false'].includes(a.toLowerCase())) throw new Error(`${rowWhere(x)}: write Yes or No in the answer column.`);
          if (!x.text) throw new Error(`${rowWhere(x)}: the statement text is empty.`);
          return { text: x.text, answer: /^(yes|y|true)$/i.test(a) ? 'Yes' : 'No' };
        });
      } else if (type === 'order') {
        need('step', '"step" rows, in the correct order');
        q.steps = of('step').map((x) => x.text);
      } else if (type === 'match') {
        need('pair', '"pair" rows (text = item, answer = its match)');
        q.pairs = of('pair').map((x) => {
          if (!x.text || !trim(x.answer)) throw new Error(`${rowWhere(x)}: a pair needs the item in "text" and its match in "answer".`);
          return [x.text, trim(x.answer)];
        });
        const d = of('distractor').map((x) => x.text).filter(Boolean);
        if (d.length) q.distractors = d;
      } else if (type === 'dragdrop') {
        const steps = of('step'), slots = of('slot'), tiles = of('tile').map((x) => x.text), extra = of('distractor').map((x) => x.text);
        if (steps.length && slots.length) throw new Error(`${where}: use "slot" rows (answer boxes) or "step" rows (a sequence), not both.`);
        if (!steps.length && !slots.length) throw new Error(`${where}: a dragdrop question needs "slot" rows (answer boxes) or "step" rows (a sequence) in the Answer Areas sheet.`);
        const answers = steps.length ? steps.map((x) => x.text) : slots.map((x) => trim(x.answer));
        if (tiles.length) {
          // Full list given: keep its order; every answer must be in it.
          (steps.length ? steps : slots).forEach((x, k) => {
            const a = answers[k];
            if (!tiles.includes(a)) throw new Error(`${rowWhere(x)}: "${a}" is not one of the "tile" rows for ${q.id}. Copy the tile text exactly, or remove the tile rows to build the list from the answers.`);
          });
          extra.forEach((t) => { if (!tiles.includes(t)) tiles.push(t); });
          q.tiles = tiles;
        } else {
          const set = [];
          answers.concat(extra).forEach((t) => { if (t && !set.includes(t)) set.push(t); });
          q.tiles = mixed(set, q.id);
        }
        if (steps.length) q.sequence = answers;
        else q.slots = slots.map((x) => {
          if (!trim(x.answer)) throw new Error(`${rowWhere(x)}: the slot's answer is empty. Write the tile that belongs in this box.`);
          return { label: x.text, answer: trim(x.answer) };
        });
      }
    });

    // Case studies
    const cSheet = findSheet(sheets, 'Case Studies', 'CaseStudies', 'Case Study', 'Cases');
    if (cSheet) {
      const cases = []; let cur = null;
      table(cSheet, C_COLS).forEach((x) => {
        const id = trim(x.get('id'));
        if (id && (!cur || cur.id !== id)) {
          if (cases.some((c) => c.id === id)) throw new Error(`Case Studies sheet, row ${x.r}: keep all the tabs of case "${id}" together, one row under the other.`);
          cur = { id, title: trim(x.get('title')) || id, sections: [] }; cases.push(cur);
        } else if (!cur) throw new Error(`Case Studies sheet, row ${x.r}: the caseId is empty.`);
        if (trim(x.get('title')) && cur.title === cur.id) cur.title = trim(x.get('title'));
        const text = txt(x.get('sx')).replace(/^\n+|\s+$/g, '');
        if (!text) throw new Error(`Case Studies sheet, row ${x.r}: the sectionText is empty.`);
        cur.sections.push({ title: trim(x.get('st')) || `Part ${cur.sections.length + 1}`, text });
      });
      if (cases.length) def.caseStudies = cases;
    }

    def.questions = questions;
    // Run the same checks as a JSON upload; point to the Excel row.
    try { window.ExamFormat.normalize(def); } catch (e) {
      const m = /^Question (\d+)/.exec(e.message);
      throw new Error(m && rowOf[m[1] - 1] ? `${e.message} (Questions sheet, row ${rowOf[m[1] - 1]})` : e.message);
    }
    return def;
  }

  async function fromFile(file) {
    const buf = await file.arrayBuffer();
    return toExam(await readWorkbook(buf));
  }

  window.XlsxImport = { readWorkbook, toExam, fromFile };
})();

'use strict';

// ─── Navigation ───────────────────────────────
function navigateTo(id) {
  document.querySelectorAll('.section').forEach(s => s.classList.add('hidden'));
  document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
  const sec = document.getElementById(id);
  if (sec) { sec.classList.remove('hidden'); sec.style.animation='none'; requestAnimationFrame(()=>sec.style.animation=''); }
  const nl = document.getElementById('nav-'+id);
  if (nl) nl.classList.add('active');
  document.getElementById('sidebar').classList.remove('open');
  document.getElementById('sidebar-overlay').classList.remove('open');
  if (id === 'analysis') {
    loadStats(); // Reload stats from backend when navigating to analysis
  }
}

document.querySelectorAll('.nav-link').forEach(l =>
  l.addEventListener('click', e => { e.preventDefault(); navigateTo(l.dataset.section); }));

document.getElementById('hamburger').addEventListener('click', () => {
  document.getElementById('sidebar').classList.toggle('open');
  document.getElementById('sidebar-overlay').classList.toggle('open');
});
document.getElementById('sidebar-overlay').addEventListener('click', () => {
  document.getElementById('sidebar').classList.remove('open');
  document.getElementById('sidebar-overlay').classList.remove('open');
});

// ─── Utilities ────────────────────────────────
function formatBytes(b) {
  let str = b.toLocaleString() + ' Bytes';
  if (b >= 1048576) str += ` (${(b/1048576).toFixed(2)} MB)`;
  else if (b >= 1024) str += ` (${(b/1024).toFixed(1)} KB)`;
  return str;
}
function formatTime(s) {
  if (s < 0.001) return (s*1e6).toFixed(0) + ' µs';
  if (s < 1)     return (s*1000).toFixed(2) + ' ms';
  return s.toFixed(3) + ' s';
}
function setText(id, v) { const el=document.getElementById(id); if(el) el.textContent=v; }

function makeUploadZone(zoneId, inputId, onFile) {
  const zone  = document.getElementById(zoneId);
  const input = document.getElementById(inputId);
  if (!zone || !input) return;

  zone.addEventListener('click', () => input.click());
  zone.addEventListener('dragover', e => { e.preventDefault(); zone.classList.add('drag-over'); });
  zone.addEventListener('dragleave', () => zone.classList.remove('drag-over'));
  zone.addEventListener('drop', e => {
    e.preventDefault(); zone.classList.remove('drag-over');
    const f = e.dataTransfer.files[0];
    if (f) onFile(f);
  });
  input.addEventListener('change', () => { if (input.files[0]) onFile(input.files[0]); });
}

function setResult(containerId, msg, isError=false) {
  const el = document.getElementById(containerId);
  if (!el) return;
  el.innerHTML = msg;
  el.className = 'op-result ' + (isError ? 'err' : 'ok');
  el.style.display = 'block';
}

function renderMetrics(containerId, items) {
  const c = document.getElementById(containerId);
  if (!c) return;
  c.innerHTML = items.map(m => `
    <div class="metric-card" style="--accent:linear-gradient(90deg,${m.color},${m.color}88)">
      <div class="metric-icon">${m.icon}</div>
      <div class="metric-value ${m.cls||''}">${m.value}</div>
      <div class="metric-label">${m.label}</div>
      <div class="metric-sub">${m.sub}</div>
    </div>`).join('');
}

// ─── Server API Calls ─────────────────────────
async function processFileOnServer(endpoint, file, extraData = {}) {
  const formData = new FormData();
  formData.append('file', file);
  for (const k in extraData) {
    formData.append(k, extraData[k]);
  }
  
  const response = await fetch(endpoint, {
    method: 'POST',
    body: formData
  });
  
  if (!response.ok) {
    const err = await response.json();
    throw new Error(err.error || "Server error");
  }
  return response;
}

// ═══════════════════════════════════════════════
//  HUFFMAN PAGE
// ═══════════════════════════════════════════════
let huffFile = null;

makeUploadZone('huff-drop', 'huff-input', f => {
  huffFile = f;
  document.getElementById('huff-filename').textContent = f.name + ' (' + formatBytes(f.size) + ')';
  document.getElementById('huff-ops').style.display = 'flex';
  document.getElementById('huff-result').style.display = 'none';
});

document.getElementById('btn-huff-compress')?.addEventListener('click', async () => {
  if (!huffFile) return;
  const btn = document.getElementById('btn-huff-compress');
  btn.textContent = '⏳ Compressing via Python…'; btn.disabled = true;
  try {
    const t0 = performance.now();
    const res = await processFileOnServer('/api/huffman/compress', huffFile);
    const blob = await res.blob();
    const t1 = performance.now();
    const timeSec = (t1 - t0) / 1000;
    
    const outName = huffFile.name + '.huff';
    const ratio = huffFile.size / blob.size;
    const saved = ((huffFile.size - blob.size) / huffFile.size * 100);

    renderMetrics('huffman-metrics', [
      { icon:'📄', label:'Original Size',     value: formatBytes(huffFile.size), sub: 'uncompressed', color:'#6366f1' },
      { icon:'🗜️', label:'Compressed Size',   value: formatBytes(blob.size),     sub: outName, color:'#8b5cf6' },
      { icon:'📊', label:'Compression Ratio', value: ratio.toFixed(2)+'x',       sub: 'Higher = better', cls: ratio>=1?'metric-positive':'metric-negative', color:'#a78bfa' },
      { icon:'💾', label:'Space Saved',       value: saved.toFixed(1)+'%',       sub: saved>=0?'reduction':'expansion', cls: saved>=0?'metric-positive':'metric-negative', color:'#c084fc' },
      { icon:'⏱️', label:'Time',              value: formatTime(timeSec),        sub: 'total roundtrip', color:'#6366f1' },
    ]);

    // Auto download the result for convenience
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = outName; a.click();
    URL.revokeObjectURL(url);
    
    setResult('huff-result', `✅ Success! File compressed using Python backend.\nSaved to 'results' folder and downloaded as: ${outName}`);
  } catch(e) { setResult('huff-result', '❌ Error: ' + e.message, true); }
  btn.textContent = '🗜️ Compress → .huff'; btn.disabled = false;
});

document.getElementById('btn-huff-decompress')?.addEventListener('click', async () => {
  if (!huffFile) return;
  if (!huffFile.name.toLowerCase().endsWith('.huff')) {
    setResult('huff-result', '❌ Error: You must upload a .huff file to decompress. You uploaded: ' + huffFile.name, true);
    return;
  }
  const btn = document.getElementById('btn-huff-decompress');
  btn.textContent = '⏳ Decompressing via Python…'; btn.disabled = true;
  try {
    const t0 = performance.now();
    const res = await processFileOnServer('/api/huffman/decompress', huffFile);
    const blob = await res.blob();
    const t1 = performance.now();
    
    const outName = huffFile.name.replace(/\.huff$/i, '') || huffFile.name + '.decoded';
    
    renderMetrics('huffman-metrics', [
      { icon:'🗜️', label:'Compressed Size',   value: formatBytes(huffFile.size), sub: huffFile.name, color:'#8b5cf6' },
      { icon:'📄', label:'Restored Size',     value: formatBytes(blob.size),     sub: 'decompressed', color:'#6366f1' },
      { icon:'✅', label:'Status',            value: 'Restored',                 sub: '100% Match', color:'#10b981' },
      { icon:'⏱️', label:'Time',              value: formatTime((t1-t0)/1000),   sub: 'total roundtrip', color:'#6366f1' },
    ]);

    // Auto download
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = 'decompressed_' + outName; a.click();
    URL.revokeObjectURL(url);
    
    setResult('huff-result', `✅ Success! File decompressed using Python backend.\nSaved to 'results' folder and downloaded.`);
  } catch(e) { setResult('huff-result', '❌ Error: ' + e.message, true); }
  btn.textContent = '📂 Decompress (.huff file)'; btn.disabled = false;
});

// ═══════════════════════════════════════════════
//  LZW PAGE
// ═══════════════════════════════════════════════
let lzwFile = null;

makeUploadZone('lzw-drop', 'lzw-input', f => {
  lzwFile = f;
  document.getElementById('lzw-filename').textContent = f.name + ' (' + formatBytes(f.size) + ')';
  document.getElementById('lzw-ops').style.display = 'flex';
  document.getElementById('lzw-result').style.display = 'none';
});

document.getElementById('btn-lzw-compress')?.addEventListener('click', async () => {
  if (!lzwFile) return;
  const btn = document.getElementById('btn-lzw-compress');
  btn.textContent = '⏳ Compressing via Python…'; btn.disabled = true;
  try {
    const t0 = performance.now();
    const res = await processFileOnServer('/api/lzw/compress', lzwFile);
    const blob = await res.blob();
    const t1 = performance.now();
    const timeSec = (t1 - t0) / 1000;

    const outName = lzwFile.name + '.lzw';
    const ratio = lzwFile.size / blob.size;
    const saved = ((lzwFile.size - blob.size) / lzwFile.size * 100);

    renderMetrics('lzw-metrics', [
      { icon:'📄', label:'Original Size',     value: formatBytes(lzwFile.size), sub: 'uncompressed', color:'#06b6d4' },
      { icon:'🗜️', label:'Compressed Size',   value: formatBytes(blob.size),    sub: outName, color:'#0891b2' },
      { icon:'📊', label:'Compression Ratio', value: ratio.toFixed(2)+'x',      sub: 'Higher = better', cls: ratio>=1?'metric-positive':'metric-negative', color:'#22d3ee' },
      { icon:'💾', label:'Space Saved',       value: saved.toFixed(1)+'%',      sub: saved>=0?'reduction':'expansion', cls: saved>=0?'metric-positive':'metric-negative', color:'#67e8f9' },
      { icon:'⏱️', label:'Time',              value: formatTime(timeSec),       sub: 'total roundtrip', color:'#06b6d4' },
    ]);

    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = outName; a.click();
    URL.revokeObjectURL(url);
    
    setResult('lzw-result', `✅ Success! File compressed using Python backend.\nSaved to 'comp' folder and downloaded as: ${outName}`);
  } catch(e) { setResult('lzw-result', '❌ Error: ' + e.message, true); }
  btn.textContent = '🗜️ Compress → .lzw'; btn.disabled = false;
});

document.getElementById('btn-lzw-decompress')?.addEventListener('click', async () => {
  if (!lzwFile) return;
  if (!lzwFile.name.toLowerCase().endsWith('.lzw')) {
    setResult('lzw-result', '❌ Error: You must upload a .lzw file to decompress. You uploaded: ' + lzwFile.name, true);
    return;
  }
  const btn = document.getElementById('btn-lzw-decompress');
  btn.textContent = '⏳ Decompressing via Python…'; btn.disabled = true;
  try {
    const t0 = performance.now();
    const res = await processFileOnServer('/api/lzw/decompress', lzwFile);
    const blob = await res.blob();
    const t1 = performance.now();
    const outName = 'restored_' + lzwFile.name.replace(/\.lzw$/i, '');
    
    renderMetrics('lzw-metrics', [
      { icon:'🗜️', label:'Compressed Size',   value: formatBytes(lzwFile.size), sub: lzwFile.name, color:'#0891b2' },
      { icon:'📄', label:'Restored Size',     value: formatBytes(blob.size),    sub: 'decompressed', color:'#06b6d4' },
      { icon:'✅', label:'Status',            value: 'Restored',                sub: '100% Match', color:'#10b981' },
      { icon:'⏱️', label:'Time',              value: formatTime((t1-t0)/1000),  sub: 'total roundtrip', color:'#06b6d4' },
    ]);

    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = outName; a.click();
    URL.revokeObjectURL(url);
    
    setResult('lzw-result', `✅ Success! File decompressed using Python backend.\nSaved to 'comp' folder and downloaded.`);
  } catch(e) { setResult('lzw-result', '❌ Error: ' + e.message, true); }
  btn.textContent = '📂 Decompress (.lzw file)'; btn.disabled = false;
});

// ═══════════════════════════════════════════════
//  HAMMING PAGE
// ═══════════════════════════════════════════════
let hammingFile = null;

makeUploadZone('hamming-drop', 'hamming-input', f => {
  hammingFile = f;
  document.getElementById('hamming-filename').textContent = f.name + ' (' + formatBytes(f.size) + ')';
  document.getElementById('hamming-ops').style.display = 'flex';
  document.getElementById('hamming-result').style.display = 'none';
});

// Channel Config UI logic
const hmMode = document.getElementById('hamming-error-mode');
const hmNoiseGroup = document.getElementById('noise-control-group');
const hmNoiseSlider = document.getElementById('noise-slider');
const hmNoiseVal = document.getElementById('noise-val');

if (hmMode && hmNoiseGroup) {
  hmMode.addEventListener('change', () => {
    if (hmMode.value === 'noisy') {
      hmNoiseGroup.style.display = 'block';
      setTimeout(() => hmNoiseGroup.style.opacity = '1', 10);
    } else {
      hmNoiseGroup.style.opacity = '0';
      setTimeout(() => hmNoiseGroup.style.display = 'none', 300);
    }
  });
}
if (hmNoiseSlider && hmNoiseVal) {
  hmNoiseSlider.addEventListener('input', () => {
    hmNoiseVal.textContent = hmNoiseSlider.value + '%';
  });
}

document.getElementById('btn-hamming-process')?.addEventListener('click', async () => {
  if (!hammingFile) return;
  const btn = document.getElementById('btn-hamming-process');
  btn.textContent = '⏳ Running Hamming Process via Python…'; btn.disabled = true;
  try {
    const errMode = document.getElementById('hamming-error-mode')?.value || 'single';
    const nProb = document.getElementById('noise-slider')?.value || '1';

    const res = await processFileOnServer('/api/hamming/process', hammingFile, {
      error_mode: errMode,
      noise_prob: nProb
    });
    const data = await res.json();
    
    setText('h-stat-detected', data.errors_fixed);
    if (data.integrity !== undefined) {
      setText('h-stat-integrity', data.integrity.toFixed(1) + '%');
    }
    
    const corruptedFileName = data.corrupted_path.split(/[\\/]/).pop();
    const correctedFileName = data.corrected_path.split(/[\\/]/).pop();
    
    const corruptedUrl = `/api/download/results/${corruptedFileName}`;
    const correctedUrl = `/api/download/results/${correctedFileName}`;

    let extraHtml = '';
    if (errMode === 'noisy' && data.multiple_errors > 0) {
      extraHtml = `<div style="margin-top:10px; padding:10px; background:rgba(239, 68, 68, 0.1); border-left:3px solid #ef4444; color:#fca5a5; font-size:0.85rem;">
        ⚠️ <strong>Warning:</strong> The noise level was high enough that ${data.multiple_errors} blocks suffered from multiple bit flips. Hamming(7,4) cannot correct these! Check your data integrity score.
      </div>`;
    }

    setResult('hamming-result', `✅ <strong>Success!</strong> ${data.errors_fixed} errors injected and processed.<br>
      ${extraHtml}
      <div style="display:flex; gap:12px; margin-top:10px;">
        <a href="${corruptedUrl}" download class="btn-ghost" style="text-decoration:none; text-align:center; flex:1;">💀 Download Corrupted</a>
        <a href="${correctedUrl}" download class="btn-primary" style="text-decoration:none; text-align:center; flex:1;">🛡️ Download Restored</a>
      </div>
      <p style="margin-top:12px; font-size:0.85rem; color:#94a3b8; line-height:1.4;">
        <strong>How to verify:</strong> Open the <i>Corrupted</i> file to see what happens when 1 bit is flipped per byte. Then open the <i>Restored</i> file to verify that the Hamming Code successfully repaired all data to perfectly match your original file!
      </p>
    `);
  } catch(e) { setResult('hamming-result', '❌ Error: ' + e.message, true); }
  btn.textContent = '⚡ Run Hamming Process'; btn.disabled = false;
});

// ═══════════════════════════════════════════════
//  ANALYSIS — load stats from Python backend
// ═══════════════════════════════════════════════
let statsData = null;
let charts = {};

async function loadStats() {
  const status = document.getElementById('load-status');
  if (status) { status.textContent = '⏳ Running Python Analysis...'; status.className = 'load-status'; }
  try {
    const res = await fetch('/api/analyze');
    if (!res.ok) throw new Error("Backend analysis failed. Make sure you ran at least one compression in Huffman/LZW.");
    statsData = await res.json();
    if (status) { status.textContent = '✓ Loaded from Python'; status.classList.add('ok'); }
  } catch(e) {
    if (status) { status.textContent = '⚠ ' + e.message; status.classList.add('err'); }
  }
  populateHome();
  populateResultsTable();
  initCharts();
}

function populateHome() {
  if(!statsData || !statsData.files) return;
  const files = statsData.files;
  const bestR = Math.max(...files.map(f => f.huffman_ratio || 0));
  const avgE  = (files.reduce((a,f) => a + (f.entropy||0), 0) / (files.length || 1)).toFixed(2);
  
  // Update old overview stats
  setText('ov-files',    files.length);
  setText('ov-best-ratio', isFinite(bestR) && bestR > 0 ? bestR.toFixed(2)+'x' : '—');
  setText('ov-entropy',  avgE);

  // Update new dashboard stats
  setText('dash-total-files', files.length);
  setText('dash-best-ratio', isFinite(bestR) && bestR > 0 ? bestR.toFixed(2)+'x' : '—');
}

function populateResultsTable() {
  if (!statsData || !statsData.files) return;
  const tbody = document.getElementById('results-tbody');
  if (!tbody) return;
  tbody.innerHTML = statsData.files.map(f => {
    const hr = f.huffman_ratio, lr = f.lzw_ratio;
    const winner = hr > lr ? 'Huffman' : lr > hr ? 'LZW' : 'Tie';
    const bc = winner==='Huffman'?'winner-huff':winner==='LZW'?'winner-lzw':'winner-tie';
    return `<tr>
      <td>${f.name}</td>
      <td>${f.original_size ? formatBytes(f.original_size) : '—'}</td>
      <td>${f.huffman_compressed_size ? formatBytes(f.huffman_compressed_size) : '—'}</td>
      <td style="color:${hr>=1?'#34d399':'#f87171'}">${hr ? hr.toFixed(2)+'x' : '—'}</td>
      <td>${f.lzw_compressed_size ? formatBytes(f.lzw_compressed_size) : '—'}</td>
      <td style="color:${lr>=1?'#34d399':'#f87171'}">${lr ? lr.toFixed(2)+'x' : '—'}</td>
      <td>${f.entropy ? f.entropy.toFixed(2)+' b/B' : '—'}</td>
      <td><span class="winner-badge ${bc}">${winner}</span></td>
    </tr>`;
  }).join('');
}

// ─── Charts ──────────────────────────────────
Chart.defaults.color = '#94a3b8';
Chart.defaults.borderColor = '#1e2530';

function initCharts() {
  if (!statsData || !statsData.files || statsData.files.length === 0) return;
  destroyCharts();
  const files = statsData.files;
  const labels = files.map(f => f.name.length > 18 ? f.name.slice(0,16)+'…' : f.name);
  const gridColor = '#1e2530';
  const ticks = { color:'#64748b' };

  charts.ratio = new Chart(document.getElementById('ratioChart'), {
    type:'bar',
    data:{ labels, datasets:[
      { label:'Huffman', data:files.map(f=>f.huffman_ratio||0), backgroundColor:'rgba(99,102,241,0.75)', borderColor:'#6366f1', borderWidth:2, borderRadius:6 },
      { label:'LZW',     data:files.map(f=>f.lzw_ratio||0),     backgroundColor:'rgba(6,182,212,0.75)',  borderColor:'#06b6d4', borderWidth:2, borderRadius:6 },
    ]},
    options:{ responsive:true, maintainAspectRatio:false,
      scales:{ x:{grid:{color:gridColor},ticks}, y:{title:{display:true,text:'Ratio (x)',color:'#94a3b8'},grid:{color:gridColor},ticks} },
      plugins:{ legend:{labels:{color:'#94a3b8',usePointStyle:true}} } }
  });

  // Calculate winner distribution
  let huffWins = 0, lzwWins = 0, ties = 0;
  files.forEach(f => {
    if (f.huffman_ratio > f.lzw_ratio) huffWins++;
    else if (f.lzw_ratio > f.huffman_ratio) lzwWins++;
    else ties++;
  });
  
  charts.winner = new Chart(document.getElementById('winnerChart'), {
    type:'doughnut',
    data:{ labels: ['Huffman', 'LZW', 'Tie'], datasets:[{
      data: [huffWins, lzwWins, ties],
      backgroundColor: ['rgba(99,102,241,0.8)', 'rgba(6,182,212,0.8)', 'rgba(148,163,184,0.5)'],
      borderColor: ['#6366f1', '#06b6d4', '#94a3b8'],
      borderWidth: 2,
      hoverOffset: 10
    }]},
    options:{ responsive:true, maintainAspectRatio:false, cutout: '65%',
      plugins:{ legend:{position:'bottom', labels:{color:'#94a3b8',usePointStyle:true}} } }
  });

  // Calculate average reduction
  const avgHuffRed = files.reduce((a,f) => a + (f.huffman_reduction||0), 0) / (files.length || 1);
  const avgLzwRed  = files.reduce((a,f) => a + (f.lzw_reduction||0), 0) / (files.length || 1);

  charts.reduction = new Chart(document.getElementById('reductionChart'), {
    type:'bar',
    data:{ labels: ['Average Space Saved'], datasets:[
      { label:'Huffman (%)', data:[avgHuffRed], backgroundColor:'rgba(167,139,250,0.8)', borderColor:'#a78bfa', borderWidth:2, borderRadius:8 },
      { label:'LZW (%)',     data:[avgLzwRed],  backgroundColor:'rgba(52,211,153,0.8)', borderColor:'#34d399',  borderWidth:2, borderRadius:8 },
    ]},
    options:{ responsive:true, maintainAspectRatio:false,
      scales:{ x:{display:false}, y:{title:{display:true,text:'Reduction %',color:'#94a3b8'},grid:{color:gridColor},ticks} },
      plugins:{ legend:{position:'bottom', labels:{color:'#94a3b8',usePointStyle:true}} } }
  });

  charts.time = new Chart(document.getElementById('timeChart'), {
    type:'bar',
    data:{ labels, datasets:[
      { label:'Huffman (s)', data:files.map(f=>f.huffman_time||0), backgroundColor:'rgba(167,139,250,0.75)', borderColor:'#a78bfa', borderWidth:2, borderRadius:6 },
      { label:'LZW (s)',     data:files.map(f=>f.lzw_time||0),     backgroundColor:'rgba(52,211,153,0.75)', borderColor:'#34d399',  borderWidth:2, borderRadius:6 },
    ]},
    options:{ responsive:true, maintainAspectRatio:false,
      scales:{ x:{grid:{color:gridColor},ticks}, y:{title:{display:true,text:'Seconds',color:'#94a3b8'},grid:{color:gridColor},ticks} },
      plugins:{ legend:{labels:{color:'#94a3b8',usePointStyle:true}} } }
  });

  charts.size = new Chart(document.getElementById('sizeChart'), {
    type:'bar',
    data:{ labels, datasets:[
      { label:'Original', data:files.map(f=>f.original_size||0),             backgroundColor:'rgba(148,163,184,0.4)', borderColor:'#94a3b8', borderWidth:2, borderRadius:6 },
      { label:'Huffman',  data:files.map(f=>f.huffman_compressed_size||0),   backgroundColor:'rgba(99,102,241,0.7)', borderColor:'#6366f1',  borderWidth:2, borderRadius:6 },
      { label:'LZW',      data:files.map(f=>f.lzw_compressed_size||0),       backgroundColor:'rgba(6,182,212,0.7)',  borderColor:'#06b6d4',  borderWidth:2, borderRadius:6 },
    ]},
    options:{ responsive:true, maintainAspectRatio:false,
      scales:{ x:{grid:{color:gridColor},ticks}, y:{title:{display:true,text:'Bytes',color:'#94a3b8'},grid:{color:gridColor},ticks} },
      plugins:{ legend:{labels:{color:'#94a3b8',usePointStyle:true}},
        tooltip:{ callbacks:{ label:ctx=>`${ctx.dataset.label}: ${formatBytes(ctx.raw)}` } } } }
  });

  charts.scatter = new Chart(document.getElementById('scatterChart'), {
    type:'scatter',
    data:{ datasets:[
      { label:'Huffman', data:files.filter(f=>f.entropy&&f.huffman_ratio).map(f=>({x:f.entropy,y:f.huffman_ratio,name:f.name})),
        backgroundColor:'rgba(99,102,241,0.85)', borderColor:'#6366f1', pointRadius:10, pointHoverRadius:14 },
      { label:'LZW',     data:files.filter(f=>f.entropy&&f.lzw_ratio).map(f=>({x:f.entropy,y:f.lzw_ratio,name:f.name})),
        backgroundColor:'rgba(6,182,212,0.85)',  borderColor:'#06b6d4', pointRadius:10, pointHoverRadius:14 },
    ]},
    options:{ responsive:true, maintainAspectRatio:false,
      scales:{
        x:{title:{display:true,text:'Entropy (bits/byte)',color:'#94a3b8'},grid:{color:gridColor},ticks},
        y:{title:{display:true,text:'Compression Ratio (x)',color:'#94a3b8'},grid:{color:gridColor},ticks},
      },
      plugins:{ legend:{labels:{color:'#94a3b8',usePointStyle:true}},
        tooltip:{ callbacks:{ label:ctx=>`${ctx.dataset.label} — ${ctx.raw.name}: E=${ctx.parsed.x.toFixed(2)}, R=${ctx.parsed.y.toFixed(2)}x` } } } }
  });
}

function destroyCharts() { Object.values(charts).forEach(c=>c&&c.destroy()); charts={}; }

// ─── Boot ────────────────────────────────────
loadStats();

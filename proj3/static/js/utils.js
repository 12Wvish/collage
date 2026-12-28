/* =============================================
   utils.js  — shared across ALL pages
   ============================================= */

/* ---- Toast ---- */
function showToast(msg, type = 'info') {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.className = `toast ${type} show`;
  setTimeout(() => t.classList.remove('show'), 3500);
}

/* ---- Rupees formatter ---- */
function rupees(n) {
  return '₹' + Number(n).toLocaleString('en-IN', { minimumFractionDigits: 2 });
}

/* ---- Status badge ---- */
function statusBadge(s) {
  const map = {
    'Confirmed':   'badge-confirmed',
    'Checked In':  'badge-checkin',
    'Completed':   'badge-completed',
    'Cancelled':   'badge-cancelled',
  };
  return `<span class="badge ${map[s] || ''}">${s}</span>`;
}

/* ---- Table keyword filter ---- */
function filterTable(tableId, term) {
  const tbl = document.getElementById(tableId);
  if (!tbl) return;
  const q = term.toLowerCase();
  tbl.querySelectorAll('tbody tr').forEach(tr => {
    tr.style.display = tr.textContent.toLowerCase().includes(q) ? '' : 'none';
  });
}

/* ---- Password toggle ---- */
function togglePwd(inputId, btn) {
  const inp = document.getElementById(inputId);
  if (inp.type === 'password') { inp.type = 'text';     btn.textContent = '🙈'; }
  else                         { inp.type = 'password'; btn.textContent = '👁';  }
}

/* ---- Modal helpers (home page) ---- */
function openModal(id) {
  const el = document.getElementById(id);
  if (el) { el.classList.add('open'); document.body.style.overflow = 'hidden'; }
}
function closeModal(id) {
  const el = document.getElementById(id);
  if (el) { el.classList.remove('open'); document.body.style.overflow = ''; }
}
function switchModal(closeId, openId) {
  closeModal(closeId);
  setTimeout(() => openModal(openId), 150);
}

/* Close modal on overlay click */
document.querySelectorAll('.modal-overlay').forEach(overlay => {
  overlay.addEventListener('click', e => {
    if (e.target === overlay) closeModal(overlay.id);
  });
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape')
    document.querySelectorAll('.modal-overlay.open').forEach(m => closeModal(m.id));
});

/* ---- Role tab switcher (home page modals) ---- */
function switchTab(btn, hiddenId) {
  btn.closest('.role-tabs').querySelectorAll('.role-tab').forEach(t => t.classList.remove('active'));
  btn.classList.add('active');
  document.getElementById(hiddenId).value = btn.dataset.role;
}

/* ---- API fetch wrapper ---- */
async function api(method, url, body = null) {
  const opts = {
    method,
    headers: { 'Content-Type': 'application/json' },
    credentials: 'same-origin',
  };
  if (body) opts.body = JSON.stringify(body);
  const res  = await fetch(url, opts);
  const data = await res.json();
  return { ok: res.ok, status: res.status, data };
}

/* ---- Date min helper ---- */
function setMinDates(inId, outId) {
  const today = new Date().toISOString().split('T')[0];
  const inEl  = document.getElementById(inId);
  const outEl = document.getElementById(outId);
  if (inEl)  inEl.min  = today;
  if (outEl) outEl.min = today;
  if (inEl && outEl) {
    inEl.addEventListener('change', () => { outEl.min = inEl.value; });
  }
}

/* ---- Contact form (home page) ---- */
function handleContact(e) {
  e.preventDefault();
  showToast('Message sent! We will get back to you soon.', 'success');
  e.target.reset();
}

/* =============================================
   dashboard.js  — shared dashboard logic
   (included on all 3 dashboard pages)
   ============================================= */

/* ---- Section switcher ---- */
const SECTION_TITLES = {
  overview: 'Dashboard', customers: 'All Customers', owners: 'Hotel Owners',
  hotels: 'Hotels', rooms: 'Rooms', bookings: 'Bookings',
  'delete-customer': 'Delete Customer', 'delete-owner': 'Delete Owner',
  'delete-hotel': 'Delete Hotel', search: 'Search Records', reports: 'System Reports',
  'all-hotels': 'All Hotels', 'search-hotels': 'Search Hotels',
  'available-rooms': 'Check Availability', 'book-room': 'Book a Room',
  'my-bookings': 'My Bookings', 'cancel-booking': 'Cancel Booking',
  profile: 'My Profile', 'update-profile': 'Update Profile',
  'change-password': 'Change Password',
  'register-hotel': 'Register Hotel', 'view-hotel': 'View Hotel',
  'update-hotel': 'Update Hotel', 'add-room': 'Add Room',
  'view-rooms': 'View Rooms', 'update-room': 'Update Room',
  'delete-room': 'Delete Room', 'view-bookings': 'All Bookings',
  'update-status': 'Update Booking Status', revenue: 'Revenue Report',
};

function showSection(id, clickedItem) {
  document.querySelectorAll('.dashboard-section').forEach(s => s.classList.remove('active'));
  const sec = document.getElementById(`section-${id}`);
  if (sec) { sec.classList.add('active'); }

  document.querySelectorAll('.sidebar-nav-item').forEach(i => i.classList.remove('active'));
  if (clickedItem) clickedItem.classList.add('active');

  const titleEl = document.getElementById('page-title');
  if (titleEl) titleEl.textContent = SECTION_TITLES[id] || id;

  // close sidebar on mobile after navigation
  const sidebar  = document.getElementById('sidebar');
  const overlay  = document.getElementById('sidebar-overlay');
  if (window.innerWidth <= 1024) {
    sidebar?.classList.remove('open');
    overlay?.classList.remove('show');
  }

  if (typeof onSectionOpen === 'function') onSectionOpen(id);
}

/* ---- Sidebar toggle (mobile) ---- */
function toggleSidebar() {
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('sidebar-overlay');
  const isOpen  = sidebar.classList.toggle('open');
  overlay.classList.toggle('show', isOpen);
}

/* ---- Logout ---- */
async function doLogout() {
  if (!confirm('Log out?')) return;
  await api('POST', '/api/logout');
  window.location.href = '/';
}

/* ---- Profile row helper ---- */
function profileRow(label, val) {
  return `
    <div style="display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid var(--border)">
      <span style="font-size:.85rem;color:var(--text-light);font-weight:600;text-transform:uppercase;letter-spacing:.05em">${label}</span>
      <span style="font-weight:500;text-align:right;max-width:65%">${val}</span>
    </div>`;
}

/* ---- Booking summary row helper ---- */
function summaryRow(label, val) {
  return `
    <div style="background:var(--off-white);border-radius:8px;padding:12px 16px">
      <div style="font-size:.75rem;color:var(--text-light);text-transform:uppercase;letter-spacing:.05em;margin-bottom:4px">${label}</div>
      <div style="font-weight:600">${val}</div>
    </div>`;
}

/* ---- Empty table row ---- */
function emptyRow(cols, icon, msg) {
  return `<tr><td colspan="${cols}">
    <div class="empty-state"><div class="empty-icon">${icon}</div><h4>${msg}</h4></div>
  </td></tr>`;
}

/* ---- Load session info into sidebar/topbar ---- */
async function initDashboard() {
  const { ok, data } = await api('GET', '/api/session');
  if (!ok || !data.logged_in) {
    window.location.href = '/';
    return;
  }
  const initials = data.full_name
    ? data.full_name.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2)
    : '?';
  ['user-avatar', 'topbar-avatar'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.textContent = initials;
  });
  const unEl = document.getElementById('user-name');
  if (unEl) unEl.textContent = data.full_name || data.email;
  const tnEl = document.getElementById('topbar-name');
  if (tnEl) tnEl.textContent = `Welcome, ${data.full_name}!`;

  // store for page scripts
  window._session = data;
}

/* Change password (shared by all dashboards) */
async function changePassword(e) {
  e.preventDefault();
  const current = document.getElementById('pwd-current').value;
  const newPwd  = document.getElementById('pwd-new').value;
  const confirm = document.getElementById('pwd-confirm').value;

  if (newPwd !== confirm) { showToast('New passwords do not match.', 'error'); return; }

  const { ok, data } = await api('PUT', '/api/profile/change-password', {
    current_password: current,
    new_password:     newPwd,
    confirm_password: confirm,
  });
  if (ok) { showToast(data.message, 'success'); e.target.reset(); }
  else    { showToast(data.error,   'error'); }
}

/* ---- Init ---- */
initDashboard();

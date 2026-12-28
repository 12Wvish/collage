/* =============================================
   admin.js  — Admin dashboard (API-driven)
   ============================================= */

function onSectionOpen(id) {
  switch (id) {
    case 'overview':        loadOverview();        break;
    case 'customers':       loadCustomers();       break;
    case 'owners':          loadOwners();          break;
    case 'hotels':          loadHotels();          break;
    case 'rooms':           loadRooms();           break;
    case 'bookings':        loadBookings();        break;
    case 'delete-customer': loadDeleteCustomers(); break;
    case 'delete-owner':    loadDeleteOwners();    break;
    case 'delete-hotel':    loadDeleteHotels();    break;
    case 'reports':         loadReports();         break;
  }
}

/* =============================================  OVERVIEW  */
async function loadOverview() {
  const [statsRes, bRes] = await Promise.all([
    api('GET', '/api/admin/stats'),
    api('GET', '/api/admin/bookings'),
  ]);
  if (!statsRes.ok) return;
  const s = statsRes.data;

  document.getElementById('overview-stats').innerHTML = `
    <div class="stat-card"><div class="stat-card-icon blue">👥</div>
      <div class="stat-card-body"><div class="stat-card-label">Customers</div><div class="stat-card-value">${s.customers}</div></div></div>
    <div class="stat-card"><div class="stat-card-icon gold">🏨</div>
      <div class="stat-card-body"><div class="stat-card-label">Hotel Owners</div><div class="stat-card-value">${s.hotel_owners}</div></div></div>
    <div class="stat-card"><div class="stat-card-icon navy">🏢</div>
      <div class="stat-card-body"><div class="stat-card-label">Hotels</div><div class="stat-card-value">${s.hotels}</div></div></div>
    <div class="stat-card"><div class="stat-card-icon green">💰</div>
      <div class="stat-card-body"><div class="stat-card-label">Total Revenue</div><div class="stat-card-value">${rupees(s.total_revenue)}</div></div></div>`;

  const bookings = bRes.ok ? bRes.data.slice(0, 6) : [];
  const el = document.getElementById('recent-bookings');
  if (!bookings.length) { el.innerHTML = `<div class="empty-state"><div class="empty-icon">📋</div><h4>No bookings yet</h4></div>`; return; }
  el.innerHTML = bookings.map(b => `
    <div style="display:flex;align-items:center;justify-content:space-between;padding:12px 0;border-bottom:1px solid var(--border)">
      <div>
        <div style="font-weight:600;font-size:.9rem">${b.customer} → ${b.hotel_name}</div>
        <div style="font-size:.8rem;color:var(--text-light)">Room ${b.room_number} · ${b.check_in} → ${b.check_out}</div>
      </div>
      <div style="text-align:right">${statusBadge(b.status)}
        <div style="font-size:.82rem;color:var(--text-light);margin-top:4px">${rupees(b.total_amount)}</div>
      </div>
    </div>`).join('');
}

/* =============================================  RECORDS  */
async function loadCustomers() {
  const tbody = document.getElementById('customers-tbody');
  const { ok, data } = await api('GET', '/api/admin/customers');
  if (!ok || !data.length) { tbody.innerHTML = emptyRow(5, '👥', 'No customers yet'); return; }
  tbody.innerHTML = data.map(u => `
    <tr><td>${u.user_id}</td><td><strong>${u.full_name}</strong></td>
    <td>${u.email}</td><td>${u.phone}</td><td>${u.created_at}</td></tr>`).join('');
}

async function loadOwners() {
  const tbody = document.getElementById('owners-tbody');
  const { ok, data } = await api('GET', '/api/admin/owners');
  if (!ok || !data.length) { tbody.innerHTML = emptyRow(5, '🏨', 'No hotel owners yet'); return; }
  tbody.innerHTML = data.map(u => `
    <tr><td>${u.user_id}</td><td><strong>${u.full_name}</strong></td>
    <td>${u.email}</td><td>${u.phone}</td><td>${u.created_at}</td></tr>`).join('');
}

async function loadHotels() {
  const tbody = document.getElementById('hotels-tbody');
  const { ok, data } = await api('GET', '/api/admin/hotels');
  if (!ok || !data.length) { tbody.innerHTML = emptyRow(6, '🏢', 'No hotels yet'); return; }
  tbody.innerHTML = data.map(h => `
    <tr><td>${h.hotel_id}</td><td><strong>${h.hotel_name}</strong></td>
    <td>${h.city}</td><td>${h.state}</td><td>${h.contact_number}</td><td>${h.owner}</td></tr>`).join('');
}

async function loadRooms() {
  const tbody = document.getElementById('rooms-tbody');
  const { ok, data } = await api('GET', '/api/admin/rooms');
  if (!ok || !data.length) { tbody.innerHTML = emptyRow(6, '🛏', 'No rooms yet'); return; }
  tbody.innerHTML = data.map(r => `
    <tr><td>${r.room_id}</td><td>${r.hotel_name}</td><td>${r.room_number}</td>
    <td>${r.room_type}</td><td>${rupees(r.price_per_night)}</td><td>${r.capacity}</td></tr>`).join('');
}

async function loadBookings() {
  const tbody = document.getElementById('bookings-tbody');
  const { ok, data } = await api('GET', '/api/admin/bookings');
  if (!ok || !data.length) { tbody.innerHTML = emptyRow(9, '📋', 'No bookings yet'); return; }
  tbody.innerHTML = data.map(b => `
    <tr><td>${b.booking_id}</td><td>${b.customer}</td><td>${b.hotel_name}</td>
    <td>${b.room_number}</td><td>${b.check_in}</td><td>${b.check_out}</td>
    <td>${rupees(b.total_amount)}</td><td>${statusBadge(b.status)}</td><td>${b.booked_at}</td></tr>`).join('');
}

/* =============================================  DELETE  */
async function loadDeleteCustomers() {
  const { ok, data } = await api('GET', '/api/admin/customers');
  const el = document.getElementById('delete-customers-list');
  if (!ok || !data.length) { el.innerHTML = `<div class="empty-state"><div class="empty-icon">👥</div><h4>No customers found</h4></div>`; return; }
  el.innerHTML = data.map(u => `
    <div style="display:flex;align-items:center;justify-content:space-between;padding:16px;background:var(--white);border:1.5px solid var(--border);border-radius:var(--radius);margin-bottom:12px;gap:12px;flex-wrap:wrap">
      <div>
        <div style="font-weight:700">${u.full_name}</div>
        <div style="font-size:.85rem;color:var(--text-light)">${u.email} · ${u.phone}</div>
      </div>
      <button class="btn btn-danger btn-sm" onclick="deleteCustomer(${u.user_id},'${u.full_name.replace(/'/g,"\\'")}')">🗑 Delete</button>
    </div>`).join('');
}

async function deleteCustomer(userId, name) {
  if (!confirm(`Delete customer "${name}" and all their bookings?`)) return;
  const { ok, data } = await api('DELETE', `/api/admin/delete/customer/${userId}`);
  if (ok) { showToast(data.message, 'success'); loadDeleteCustomers(); }
  else    { showToast(data.error,   'error'); }
}

async function loadDeleteOwners() {
  const { ok, data } = await api('GET', '/api/admin/owners');
  const el = document.getElementById('delete-owners-list');
  if (!ok || !data.length) { el.innerHTML = `<div class="empty-state"><div class="empty-icon">🏨</div><h4>No owners found</h4></div>`; return; }
  el.innerHTML = data.map(u => `
    <div style="display:flex;align-items:center;justify-content:space-between;padding:16px;background:var(--white);border:1.5px solid var(--border);border-radius:var(--radius);margin-bottom:12px;gap:12px;flex-wrap:wrap">
      <div>
        <div style="font-weight:700">${u.full_name}</div>
        <div style="font-size:.85rem;color:var(--text-light)">${u.email} · ${u.phone}</div>
      </div>
      <button class="btn btn-danger btn-sm" onclick="deleteOwner(${u.user_id},'${u.full_name.replace(/'/g,"\\'")}')">🗑 Delete</button>
    </div>`).join('');
}

async function deleteOwner(userId, name) {
  if (!confirm(`Delete owner "${name}", their hotel, all rooms, and related bookings?`)) return;
  const { ok, data } = await api('DELETE', `/api/admin/delete/owner/${userId}`);
  if (ok) { showToast(data.message, 'success'); loadDeleteOwners(); }
  else    { showToast(data.error,   'error'); }
}

async function loadDeleteHotels() {
  const { ok, data } = await api('GET', '/api/admin/hotels');
  const el = document.getElementById('delete-hotels-list');
  if (!ok || !data.length) { el.innerHTML = `<div class="empty-state"><div class="empty-icon">🏢</div><h4>No hotels found</h4></div>`; return; }
  el.innerHTML = data.map(h => `
    <div style="display:flex;align-items:center;justify-content:space-between;padding:16px;background:var(--white);border:1.5px solid var(--border);border-radius:var(--radius);margin-bottom:12px;gap:12px;flex-wrap:wrap">
      <div>
        <div style="font-weight:700">${h.hotel_name}</div>
        <div style="font-size:.85rem;color:var(--text-light)">${h.city}, ${h.state} · Owner: ${h.owner}</div>
      </div>
      <button class="btn btn-danger btn-sm" onclick="deleteHotel(${h.hotel_id},'${h.hotel_name.replace(/'/g,"\\'")}')">🗑 Delete</button>
    </div>`).join('');
}

async function deleteHotel(hotelId, name) {
  if (!confirm(`Delete hotel "${name}" and all its rooms?`)) return;
  const { ok, data } = await api('DELETE', `/api/admin/delete/hotel/${hotelId}`);
  if (ok) { showToast(data.message, 'success'); loadDeleteHotels(); }
  else    { showToast(data.error,   'error'); }
}

/* =============================================  SEARCH  */
async function adminSearch() {
  const term = document.getElementById('admin-search-term').value.trim();
  if (!term) { showToast('Enter a search term.', 'error'); return; }
  const { ok, data } = await api('GET', `/api/admin/search?q=${encodeURIComponent(term)}`);
  const el = document.getElementById('admin-search-results');
  if (!ok || !data.length) {
    el.innerHTML = `<div class="panel"><div class="empty-state"><div class="empty-icon">🔍</div><h4>No results for "${term}"</h4></div></div>`; return;
  }
  el.innerHTML = `
    <div class="table-wrap">
      <div class="table-header"><h3>${data.length} result(s) for "${term}"</h3></div>
      <div style="overflow-x:auto"><table>
        <thead><tr><th>Type</th><th>ID</th><th>Name</th><th>Email</th><th>Extra</th></tr></thead>
        <tbody>${data.map(r => `
          <tr>
            <td><span class="badge ${r.type==='Customer'?'badge-customer':r.type==='Owner'?'badge-owner':'badge-confirmed'}">${r.type}</span></td>
            <td>${r.id}</td><td><strong>${r.name}</strong></td>
            <td>${r.email||'—'}</td><td>${r.extra||'—'}</td>
          </tr>`).join('')}
        </tbody>
      </table></div>
    </div>`;
}

/* =============================================  REPORTS  */
async function loadReports() {
  const [statsRes, repRes, bRes] = await Promise.all([
    api('GET', '/api/admin/stats'),
    api('GET', '/api/admin/reports'),
    api('GET', '/api/admin/bookings'),
  ]);

  if (statsRes.ok) {
    const s = statsRes.data;
    document.getElementById('report-stats').innerHTML = `
      <div class="stat-card"><div class="stat-card-icon blue">👥</div>
        <div class="stat-card-body"><div class="stat-card-label">Customers</div><div class="stat-card-value">${s.customers}</div></div></div>
      <div class="stat-card"><div class="stat-card-icon gold">🏨</div>
        <div class="stat-card-body"><div class="stat-card-label">Hotel Owners</div><div class="stat-card-value">${s.hotel_owners}</div></div></div>
      <div class="stat-card"><div class="stat-card-icon navy">🏢</div>
        <div class="stat-card-body"><div class="stat-card-label">Hotels</div><div class="stat-card-value">${s.hotels}</div></div></div>
      <div class="stat-card"><div class="stat-card-icon navy">🛏</div>
        <div class="stat-card-body"><div class="stat-card-label">Rooms</div><div class="stat-card-value">${s.rooms}</div></div></div>
      <div class="stat-card"><div class="stat-card-icon blue">📋</div>
        <div class="stat-card-body"><div class="stat-card-label">Total Bookings</div><div class="stat-card-value">${s.total_bookings}</div></div></div>
      <div class="stat-card"><div class="stat-card-icon green">💰</div>
        <div class="stat-card-body"><div class="stat-card-label">Total Revenue</div><div class="stat-card-value">${rupees(s.total_revenue)}</div></div></div>`;

    // Status distribution
    const statusColors = { Confirmed:'#3498db','Checked In':'#2ecc71', Completed:'#95a5a6', Cancelled:'#e74c3c' };
    const total = s.total_bookings || 1;
    document.getElementById('status-chart').innerHTML = [
      ['Confirmed', s.confirmed], ['Checked In', s.checked_in],
      ['Completed', s.completed], ['Cancelled',  s.cancelled],
    ].map(([st, cnt]) => {
      const pct = Math.round(cnt / total * 100);
      return `<div style="flex:1;min-width:140px;background:var(--off-white);border-radius:var(--radius);padding:20px;text-align:center;border:1.5px solid var(--border)">
        <div style="font-size:1.8rem;font-weight:700;color:${statusColors[st]}">${cnt}</div>
        <div style="font-size:.85rem;font-weight:600;margin:4px 0;color:var(--navy)">${st}</div>
        <div style="font-size:.8rem;color:var(--text-light)">${pct}% of total</div>
        <div style="margin-top:10px;height:6px;background:#e0e0e0;border-radius:3px;overflow:hidden">
          <div style="height:100%;width:${pct}%;background:${statusColors[st]};border-radius:3px;transition:.5s ease"></div>
        </div>
      </div>`;
    }).join('');
  }

  if (repRes.ok) {
    const rep = repRes.data;

    document.getElementById('hotel-revenue-table').innerHTML = rep.hotel_wise.length
      ? `<div style="overflow-x:auto"><table>
          <thead><tr><th>Hotel</th><th>City</th><th>Bookings</th><th>Revenue</th></tr></thead>
          <tbody>${rep.hotel_wise.map(r => `<tr><td><strong>${r.hotel_name}</strong></td><td>${r.city}</td><td>${r.bookings}</td><td>${rupees(r.revenue)}</td></tr>`).join('')}</tbody>
        </table></div>`
      : `<div class="empty-state"><div class="empty-icon">🏨</div><h4>No hotel data</h4></div>`;

    document.getElementById('monthly-report-table').innerHTML = rep.monthly.length
      ? `<div style="overflow-x:auto"><table>
          <thead><tr><th>Month</th><th>Bookings</th><th>Revenue</th></tr></thead>
          <tbody>${rep.monthly.map(m => `<tr><td>${m.month}</td><td>${m.bookings}</td><td>${rupees(m.revenue)}</td></tr>`).join('')}</tbody>
        </table></div>`
      : `<div class="empty-state"><div class="empty-icon">📅</div><h4>No monthly data</h4></div>`;

    document.getElementById('customer-report-table').innerHTML = rep.customer_wise.length
      ? `<div style="overflow-x:auto"><table>
          <thead><tr><th>Customer</th><th>Email</th><th>Bookings</th><th>Total Spent</th></tr></thead>
          <tbody>${rep.customer_wise.map(c => `<tr><td><strong>${c.customer}</strong></td><td>${c.email}</td><td>${c.bookings}</td><td>${rupees(c.total_spent)}</td></tr>`).join('')}</tbody>
        </table></div>`
      : `<div class="empty-state"><div class="empty-icon">👥</div><h4>No customer data</h4></div>`;
  }
}

/* ---- Init ---- */
loadOverview();

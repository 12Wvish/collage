/* =============================================
   owner.js  — Owner dashboard (API-driven)
   ============================================= */

function onSectionOpen(id) {
  switch (id) {
    case 'overview':       loadOverview();       break;
    case 'register-hotel': checkHotelStatus();   break;
    case 'view-hotel':     loadViewHotel();      break;
    case 'update-hotel':   prefillHotel();       break;
    case 'view-rooms':     loadViewRooms();      break;
    case 'update-room':    initUpdateRoom();     break;
    case 'delete-room':    loadDeleteRooms();    break;
    case 'view-bookings':  loadOwnerBookings();  break;
    case 'update-status':  loadStatusUpdate();   break;
    case 'revenue':        loadRevenue();        break;
  }
}

/* =============================================  OVERVIEW  */
async function loadOverview() {
  const [hotelRes, bookRes, revRes] = await Promise.all([
    api('GET', '/api/hotels/my'),
    api('GET', '/api/bookings/hotel'),
    api('GET', '/api/revenue'),
  ]);

  const hotel    = hotelRes.ok  ? hotelRes.data  : null;
  const bookings = bookRes.ok   ? bookRes.data   : [];
  const revenue  = revRes.ok    ? revRes.data    : { total: 0 };
  const rooms    = hotel ? (await api('GET', '/api/rooms/my')).data || [] : [];

  const confirmed = bookings.filter(b => b.status === 'Confirmed').length;
  const checkedIn = bookings.filter(b => b.status === 'Checked In').length;

  document.getElementById('overview-stats').innerHTML = `
    <div class="stat-card"><div class="stat-card-icon gold">🏨</div>
      <div class="stat-card-body"><div class="stat-card-label">Hotel Status</div>
      <div class="stat-card-value">${hotel ? 'Registered' : 'None'}</div></div></div>
    <div class="stat-card"><div class="stat-card-icon navy">🛏</div>
      <div class="stat-card-body"><div class="stat-card-label">Total Rooms</div>
      <div class="stat-card-value">${rooms.length}</div></div></div>
    <div class="stat-card"><div class="stat-card-icon blue">📋</div>
      <div class="stat-card-body"><div class="stat-card-label">Active Bookings</div>
      <div class="stat-card-value">${confirmed + checkedIn}</div></div></div>
    <div class="stat-card"><div class="stat-card-icon green">💰</div>
      <div class="stat-card-body"><div class="stat-card-label">Total Revenue</div>
      <div class="stat-card-value">${rupees(revenue.total)}</div></div></div>`;

  const el = document.getElementById('recent-bookings');
  if (!bookings.length) {
    el.innerHTML = `<div class="empty-state"><div class="empty-icon">📋</div><h4>No bookings yet</h4></div>`;
    return;
  }
  el.innerHTML = bookings.slice(0, 5).map(b => `
    <div style="display:flex;align-items:center;justify-content:space-between;padding:12px 0;border-bottom:1px solid var(--border)">
      <div>
        <div style="font-weight:600;font-size:.9rem">${b.customer}</div>
        <div style="font-size:.8rem;color:var(--text-light)">Room ${b.room_number} · ${b.check_in} → ${b.check_out}</div>
      </div>
      <div style="text-align:right">${statusBadge(b.status)}
        <div style="font-size:.82rem;color:var(--text-light);margin-top:4px">${rupees(b.total_amount)}</div>
      </div>
    </div>`).join('');
}

/* =============================================  HOTEL  */
async function checkHotelStatus() {
  const { ok, data } = await api('GET', '/api/hotels/my');
  const hasHotel = ok && data !== null;
  document.getElementById('hotel-already-msg').style.display    = hasHotel ? 'block' : 'none';
  document.getElementById('register-hotel-form').style.display  = hasHotel ? 'none'  : 'block';
}

async function registerHotel(e) {
  e.preventDefault();
  const payload = {
    hotel_name:     document.getElementById('h-name').value.trim(),
    hotel_email:    document.getElementById('h-email').value.trim(),
    address:        document.getElementById('h-address').value.trim(),
    city:           document.getElementById('h-city').value.trim(),
    state:          document.getElementById('h-state').value.trim(),
    pincode:        document.getElementById('h-pincode').value.trim(),
    contact_number: document.getElementById('h-contact').value.trim(),
    description:    document.getElementById('h-desc').value.trim(),
  };
  const { ok, data } = await api('POST', '/api/hotels/register', payload);
  if (ok) { showToast(data.message, 'success'); e.target.reset(); checkHotelStatus(); }
  else    { showToast(data.error,   'error'); }
}

async function loadViewHotel() {
  const { ok, data } = await api('GET', '/api/hotels/my');
  const el = document.getElementById('hotel-details');
  if (!ok || !data) {
    el.innerHTML = `<div class="empty-state"><div class="empty-icon">🏨</div><h4>No hotel registered</h4></div>`; return;
  }
  el.innerHTML = `<div style="display:flex;flex-direction:column;gap:4px">
    ${profileRow('Hotel ID',   data.hotel_id)}
    ${profileRow('Name',       data.hotel_name)}
    ${profileRow('Address',    data.address)}
    ${profileRow('City',       data.city)}
    ${profileRow('State',      data.state)}
    ${profileRow('Pincode',    data.pincode)}
    ${profileRow('Contact',    data.contact_number)}
    ${profileRow('Email',      data.hotel_email)}
    ${profileRow('Description', data.description)}
  </div>`;
}

async function prefillHotel() {
  const { ok, data } = await api('GET', '/api/hotels/my');
  if (!ok || !data) { showToast('No hotel to update.', 'error'); return; }
  document.getElementById('uh-name').value    = data.hotel_name;
  document.getElementById('uh-email').value   = data.hotel_email;
  document.getElementById('uh-address').value = data.address;
  document.getElementById('uh-city').value    = data.city;
  document.getElementById('uh-state').value   = data.state;
  document.getElementById('uh-pincode').value = data.pincode;
  document.getElementById('uh-contact').value = data.contact_number;
  document.getElementById('uh-desc').value    = data.description;
}

async function updateHotel(e) {
  e.preventDefault();
  const payload = {
    hotel_name:     document.getElementById('uh-name').value.trim(),
    hotel_email:    document.getElementById('uh-email').value.trim(),
    address:        document.getElementById('uh-address').value.trim(),
    city:           document.getElementById('uh-city').value.trim(),
    state:          document.getElementById('uh-state').value.trim(),
    pincode:        document.getElementById('uh-pincode').value.trim(),
    contact_number: document.getElementById('uh-contact').value.trim(),
    description:    document.getElementById('uh-desc').value.trim(),
  };
  const { ok, data } = await api('PUT', '/api/hotels/update', payload);
  if (ok) showToast(data.message, 'success');
  else    showToast(data.error,   'error');
}

/* =============================================  ROOMS  */
async function addRoom(e) {
  e.preventDefault();
  const { ok, data } = await api('POST', '/api/rooms/add', {
    room_number:     document.getElementById('r-number').value.trim(),
    room_type:       document.getElementById('r-type').value,
    price_per_night: document.getElementById('r-price').value,
    capacity:        document.getElementById('r-capacity').value,
    description:     document.getElementById('r-desc').value.trim(),
  });
  if (ok) { showToast(data.message, 'success'); e.target.reset(); }
  else    { showToast(data.error,   'error'); }
}

async function loadViewRooms() {
  const tbody = document.getElementById('view-rooms-tbody');
  const { ok, data } = await api('GET', '/api/rooms/my');
  if (!ok || !data.length) { tbody.innerHTML = emptyRow(6, '🛏', 'No rooms added yet'); return; }
  tbody.innerHTML = data.map(r => `
    <tr><td>${r.room_id}</td><td>${r.room_number}</td><td>${r.room_type}</td>
    <td>${rupees(r.price_per_night)}</td><td>${r.capacity}</td><td>${r.description}</td></tr>`).join('');
}

async function initUpdateRoom() {
  const { ok, data } = await api('GET', '/api/rooms/my');
  const sel = document.getElementById('update-room-select');
  sel.innerHTML = '<option value="">— Select a room —</option>';
  if (ok && data.length) {
    sel.innerHTML += data.map(r => `<option value="${r.room_id}">${r.room_number} – ${r.room_type}</option>`).join('');
  }
  document.getElementById('update-room-form').style.display = 'none';
}

async function loadRoomForEdit() {
  const roomId = document.getElementById('update-room-select').value;
  const form   = document.getElementById('update-room-form');
  if (!roomId) { form.style.display = 'none'; return; }

  const { ok, data } = await api('GET', '/api/rooms/my');
  const room = ok ? data.find(r => r.room_id == roomId) : null;
  if (!room) { form.style.display = 'none'; return; }

  document.getElementById('ur-type').value     = room.room_type;
  document.getElementById('ur-price').value    = room.price_per_night;
  document.getElementById('ur-capacity').value = room.capacity;
  document.getElementById('ur-desc').value     = room.description;
  form.style.display = 'block';
}

async function updateRoom(e) {
  e.preventDefault();
  const roomId = document.getElementById('update-room-select').value;
  const { ok, data } = await api('PUT', `/api/rooms/update/${roomId}`, {
    room_type:       document.getElementById('ur-type').value,
    price_per_night: document.getElementById('ur-price').value,
    capacity:        document.getElementById('ur-capacity').value,
    description:     document.getElementById('ur-desc').value.trim(),
  });
  if (ok) showToast(data.message, 'success');
  else    showToast(data.error,   'error');
}

async function loadDeleteRooms() {
  const { ok, data } = await api('GET', '/api/rooms/my');
  const el = document.getElementById('delete-rooms-list');
  if (!ok || !data.length) { el.innerHTML = `<div class="empty-state"><div class="empty-icon">🛏</div><h4>No rooms to delete</h4></div>`; return; }
  el.innerHTML = data.map(r => `
    <div style="display:flex;align-items:center;justify-content:space-between;padding:16px;background:var(--white);border:1.5px solid var(--border);border-radius:var(--radius);margin-bottom:12px;gap:12px;flex-wrap:wrap">
      <div>
        <div style="font-weight:700">${r.room_number} — ${r.room_type}</div>
        <div style="font-size:.85rem;color:var(--text-light)">${rupees(r.price_per_night)}/night · ${r.capacity} person(s)</div>
      </div>
      <button class="btn btn-danger btn-sm" onclick="deleteRoom(${r.room_id}, '${r.room_number}')">🗑 Delete</button>
    </div>`).join('');
}

async function deleteRoom(roomId, roomNum) {
  if (!confirm(`Delete room ${roomNum}?`)) return;
  const { ok, data } = await api('DELETE', `/api/rooms/delete/${roomId}`);
  if (ok) { showToast(data.message, 'success'); loadDeleteRooms(); }
  else    { showToast(data.error,   'error'); }
}

/* =============================================  BOOKINGS  */
async function loadOwnerBookings() {
  const tbody = document.getElementById('owner-bookings-tbody');
  const { ok, data } = await api('GET', '/api/bookings/hotel');
  if (!ok || !data.length) { tbody.innerHTML = emptyRow(9, '📋', 'No bookings yet'); return; }
  tbody.innerHTML = data.map(b => `
    <tr><td>${b.booking_id}</td><td>${b.customer}</td>
    <td>${b.room_number}</td><td>${b.room_type}</td>
    <td>${b.check_in}</td><td>${b.check_out}</td>
    <td>${b.total_nights}</td><td>${rupees(b.total_amount)}</td>
    <td>${statusBadge(b.status)}</td></tr>`).join('');
}

async function loadStatusUpdate() {
  const { ok, data } = await api('GET', '/api/bookings/hotel');
  const eligible = ok ? data.filter(b => ['Confirmed', 'Checked In'].includes(b.status)) : [];
  const el = document.getElementById('status-update-list');
  if (!eligible.length) {
    el.innerHTML = `<div class="empty-state"><div class="empty-icon">✅</div><h4>No pending status updates</h4></div>`; return;
  }
  const nextMap = { 'Confirmed': 'Checked In', 'Checked In': 'Completed' };
  el.innerHTML = eligible.map(b => `
    <div style="display:flex;align-items:center;justify-content:space-between;padding:16px;background:var(--white);border:1.5px solid var(--border);border-radius:var(--radius);margin-bottom:12px;gap:12px;flex-wrap:wrap">
      <div>
        <div style="font-weight:700">#${b.booking_id} — ${b.customer}</div>
        <div style="font-size:.85rem;color:var(--text-light)">Room ${b.room_number} · ${b.check_in} → ${b.check_out}</div>
        <div style="margin-top:6px">${statusBadge(b.status)}</div>
      </div>
      <button class="btn btn-primary btn-sm" onclick="advanceStatus(${b.booking_id})">→ Mark as ${nextMap[b.status]}</button>
    </div>`).join('');
}

async function advanceStatus(bookingId) {
  const { ok, data } = await api('PUT', `/api/bookings/status/${bookingId}`);
  if (ok) { showToast(data.message, 'success'); loadStatusUpdate(); }
  else    { showToast(data.error,   'error'); }
}

/* =============================================  REVENUE  */
async function loadRevenue() {
  const { ok, data } = await api('GET', '/api/revenue');
  if (!ok) { showToast('Failed to load revenue.', 'error'); return; }

  const { ok: bOk, data: bookings } = await api('GET', '/api/bookings/hotel');
  const completed = bOk ? bookings.filter(b => b.status === 'Completed').length : 0;
  const confirmed = bOk ? bookings.filter(b => b.status === 'Confirmed').length : 0;
  const { ok: rOk, data: rooms } = await api('GET', '/api/rooms/my');

  document.getElementById('revenue-stats').innerHTML = `
    <div class="stat-card"><div class="stat-card-icon gold">💰</div>
      <div class="stat-card-body"><div class="stat-card-label">Total Revenue</div><div class="stat-card-value">${rupees(data.total)}</div></div></div>
    <div class="stat-card"><div class="stat-card-icon green">✅</div>
      <div class="stat-card-body"><div class="stat-card-label">Completed</div><div class="stat-card-value">${completed}</div></div></div>
    <div class="stat-card"><div class="stat-card-icon blue">📋</div>
      <div class="stat-card-body"><div class="stat-card-label">Confirmed</div><div class="stat-card-value">${confirmed}</div></div></div>
    <div class="stat-card"><div class="stat-card-icon navy">🛏</div>
      <div class="stat-card-body"><div class="stat-card-label">Total Rooms</div><div class="stat-card-value">${rOk ? rooms.length : '—'}</div></div></div>`;

  const tbl = document.getElementById('monthly-revenue-table');
  if (!data.monthly.length) {
    tbl.innerHTML = `<div class="empty-state"><div class="empty-icon">📅</div><h4>No revenue data yet</h4></div>`; return;
  }
  tbl.innerHTML = `<div style="overflow-x:auto"><table>
    <thead><tr><th>Month</th><th>Bookings</th><th>Revenue</th></tr></thead>
    <tbody>${data.monthly.map(m => `<tr><td>${m.month}</td><td>${m.bookings}</td><td>${rupees(m.revenue)}</td></tr>`).join('')}</tbody>
  </table></div>`;
}

/* ---- Init ---- */
loadOverview();

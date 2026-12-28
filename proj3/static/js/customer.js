/* =============================================
   customer.js  — Customer dashboard (API-driven)
   ============================================= */

function onSectionOpen(id) {
  switch (id) {
    case 'overview':        loadOverview();        break;
    case 'all-hotels':      loadAllHotels();       break;
    case 'available-rooms': initAvailability();    break;
    case 'book-room':       initBookRoom();        break;
    case 'my-bookings':     loadMyBookings();      break;
    case 'cancel-booking':  loadCancellable();     break;
    case 'profile':         loadProfile();         break;
    case 'update-profile':  prefillProfile();      break;
  }
}

/* =============================================  OVERVIEW  */
async function loadOverview() {
  const [bRes] = await Promise.all([api('GET', '/api/bookings/my')]);
  if (!bRes.ok) return;
  const bookings  = bRes.data;
  const confirmed = bookings.filter(b => b.status === 'Confirmed').length;
  const checkedIn = bookings.filter(b => b.status === 'Checked In').length;
  const spent     = bookings.filter(b => b.status !== 'Cancelled').reduce((s,b) => s + b.total_amount, 0);

  document.getElementById('overview-stats').innerHTML = `
    <div class="stat-card"><div class="stat-card-icon gold">📋</div>
      <div class="stat-card-body"><div class="stat-card-label">Total Bookings</div><div class="stat-card-value">${bookings.length}</div></div></div>
    <div class="stat-card"><div class="stat-card-icon blue">✅</div>
      <div class="stat-card-body"><div class="stat-card-label">Confirmed</div><div class="stat-card-value">${confirmed}</div></div></div>
    <div class="stat-card"><div class="stat-card-icon green">🏨</div>
      <div class="stat-card-body"><div class="stat-card-label">Checked In</div><div class="stat-card-value">${checkedIn}</div></div></div>
    <div class="stat-card"><div class="stat-card-icon gold">💰</div>
      <div class="stat-card-body"><div class="stat-card-label">Total Spent</div><div class="stat-card-value">${rupees(spent)}</div></div></div>`;

  const recent = bookings.slice(0, 5);
  const el = document.getElementById('recent-bookings');
  if (!recent.length) {
    el.innerHTML = `<div class="empty-state"><div class="empty-icon">📋</div><h4>No bookings yet</h4><p>Start by booking a room!</p></div>`;
    return;
  }
  el.innerHTML = recent.map(b => `
    <div style="display:flex;align-items:center;justify-content:space-between;padding:12px 0;border-bottom:1px solid var(--border)">
      <div>
        <div style="font-weight:600;font-size:.9rem">${b.hotel_name}</div>
        <div style="font-size:.8rem;color:var(--text-light)">Room ${b.room_number} · ${b.check_in} → ${b.check_out}</div>
      </div>
      <div style="text-align:right">${statusBadge(b.status)}
        <div style="font-size:.82rem;color:var(--text-light);margin-top:4px">${rupees(b.total_amount)}</div>
      </div>
    </div>`).join('');
}

/* =============================================  ALL HOTELS  */
async function loadAllHotels() {
  const tbody = document.getElementById('hotels-tbody');
  tbody.innerHTML = `<tr><td colspan="7" class="loading-cell">Loading…</td></tr>`;
  const { ok, data } = await api('GET', '/api/hotels');
  if (!ok || !data.length) {
    tbody.innerHTML = emptyRow(7, '🏨', 'No hotels registered yet'); return;
  }
  tbody.innerHTML = data.map(h => `
    <tr>
      <td>${h.hotel_id}</td><td><strong>${h.hotel_name}</strong></td>
      <td>${h.city}</td><td>${h.state}</td>
      <td>${h.contact_number}</td><td>${h.hotel_email}</td>
      <td style="max-width:200px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="${h.description}">${h.description}</td>
    </tr>`).join('');
}

/* =============================================  SEARCH HOTELS  */
async function searchHotels() {
  const term = document.getElementById('search-term').value.trim();
  const by   = document.getElementById('search-by').value;
  if (!term) { showToast('Enter a search term.', 'error'); return; }

  const { ok, data } = await api('GET', `/api/hotels/search?q=${encodeURIComponent(term)}&by=${by}`);
  const wrap  = document.getElementById('search-results-wrap');
  const tbody = document.getElementById('search-results-tbody');
  wrap.style.display = 'block';
  document.getElementById('search-result-title').textContent = `Results for "${term}" (${ok ? data.length : 0} found)`;

  if (!ok || !data.length) {
    tbody.innerHTML = emptyRow(6, '🔍', 'No hotels found'); return;
  }
  tbody.innerHTML = data.map(h => `
    <tr><td>${h.hotel_id}</td><td><strong>${h.hotel_name}</strong></td>
    <td>${h.city}</td><td>${h.state}</td><td>${h.contact_number}</td>
    <td>${h.description}</td></tr>`).join('');
}

/* =============================================  AVAILABILITY  */
async function initAvailability() {
  const { ok, data } = await api('GET', '/api/hotels');
  const sel = document.getElementById('avail-hotel-id');
  sel.innerHTML = ok && data.length
    ? data.map(h => `<option value="${h.hotel_id}">${h.hotel_name} – ${h.city}</option>`).join('')
    : '<option>No hotels available</option>';
  setMinDates('avail-checkin', 'avail-checkout');
}

async function checkAvailability() {
  const hotelId  = document.getElementById('avail-hotel-id').value;
  const checkIn  = document.getElementById('avail-checkin').value;
  const checkOut = document.getElementById('avail-checkout').value;
  if (!checkIn || !checkOut) { showToast('Select both dates.', 'error'); return; }
  if (checkIn >= checkOut)   { showToast('Check-out must be after check-in.', 'error'); return; }

  const { ok, data } = await api('GET', `/api/rooms/${hotelId}/available?check_in=${checkIn}&check_out=${checkOut}`);
  const el = document.getElementById('avail-results');
  if (!ok) { el.innerHTML = `<div class="panel"><p style="color:var(--danger)">${data.error}</p></div>`; return; }
  if (!data.length) {
    el.innerHTML = `<div class="panel"><div class="empty-state"><div class="empty-icon">😔</div><h4>No rooms available</h4><p>Try different dates.</p></div></div>`;
    return;
  }
  el.innerHTML = `
    <div class="table-wrap">
      <div class="table-header"><h3>Available Rooms (${checkIn} → ${checkOut})</h3></div>
      <div style="overflow-x:auto"><table>
        <thead><tr><th>Room ID</th><th>Room No.</th><th>Type</th><th>Capacity</th><th>Price/Night</th><th>Description</th></tr></thead>
        <tbody>${data.map(r => `
          <tr><td>${r.room_id}</td><td>${r.room_number}</td><td>${r.room_type}</td>
          <td>${r.capacity} person(s)</td><td>${rupees(r.price_per_night)}</td><td>${r.description}</td></tr>`).join('')}
        </tbody>
      </table></div>
    </div>`;
}

/* =============================================  BOOK A ROOM  */
async function initBookRoom() {
  const { ok, data } = await api('GET', '/api/hotels');
  const sel = document.getElementById('book-hotel-id');
  sel.innerHTML = ok && data.length
    ? data.map(h => `<option value="${h.hotel_id}">${h.hotel_name} – ${h.city}</option>`).join('')
    : '<option>No hotels available</option>';
  setMinDates('book-checkin', 'book-checkout');
  loadRoomsForBooking();
}

async function loadRoomsForBooking() {
  const hotelId = document.getElementById('book-hotel-id').value;
  if (!hotelId) return;
  const { ok, data } = await api('GET', `/api/rooms/${hotelId}`);
  const sel = document.getElementById('book-room-id');
  sel.innerHTML = ok && data.length
    ? data.map(r => `<option value="${r.room_id}">${r.room_number} – ${r.room_type} (${rupees(r.price_per_night)}/night)</option>`).join('')
    : '<option value="">No rooms in this hotel</option>';
  updateBookingSummary();
}

function updateBookingSummary() {
  const checkIn  = document.getElementById('book-checkin').value;
  const checkOut = document.getElementById('book-checkout').value;
  const roomSel  = document.getElementById('book-room-id');
  const roomId   = roomSel.value;
  const panel    = document.getElementById('booking-summary-panel');

  if (!checkIn || !checkOut || !roomId || checkIn >= checkOut) {
    panel.style.display = 'none'; return;
  }

  // Parse price from option text
  const optText = roomSel.options[roomSel.selectedIndex]?.text || '';
  const priceMatch = optText.match(/₹([\d,]+\.?\d*)/);
  if (!priceMatch) { panel.style.display = 'none'; return; }
  const price  = parseFloat(priceMatch[1].replace(/,/g, ''));
  const nights = Math.round((new Date(checkOut) - new Date(checkIn)) / 86400000);
  const total  = price * nights;

  const hotelSel  = document.getElementById('book-hotel-id');
  const hotelText = hotelSel.options[hotelSel.selectedIndex]?.text || '';

  panel.style.display = 'block';
  document.getElementById('booking-summary-content').innerHTML = `
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
      ${summaryRow('Hotel',       hotelText)}
      ${summaryRow('Room',        optText.split(' (')[0])}
      ${summaryRow('Check-in',    checkIn)}
      ${summaryRow('Check-out',   checkOut)}
      ${summaryRow('Nights',      nights)}
      ${summaryRow('Total',       `<strong style="color:var(--gold-dark);font-size:1.1rem">${rupees(total)}</strong>`)}
    </div>`;
}

async function confirmBooking() {
  const checkIn  = document.getElementById('book-checkin').value;
  const checkOut = document.getElementById('book-checkout').value;
  const roomId   = document.getElementById('book-room-id').value;
  if (!checkIn || !checkOut || !roomId || checkIn >= checkOut) {
    showToast('Fill in all booking details.', 'error'); return;
  }
  const { ok, data } = await api('POST', '/api/bookings/create', {
    room_id: Number(roomId), check_in: checkIn, check_out: checkOut,
  });
  if (ok) {
    showToast(`${data.message} · Total: ${rupees(data.total)}`, 'success');
    document.getElementById('booking-summary-panel').style.display = 'none';
    document.getElementById('book-checkin').value  = '';
    document.getElementById('book-checkout').value = '';
  } else {
    showToast(data.error, 'error');
  }
}

/* =============================================  MY BOOKINGS  */
async function loadMyBookings() {
  const tbody = document.getElementById('my-bookings-tbody');
  tbody.innerHTML = `<tr><td colspan="10" class="loading-cell">Loading…</td></tr>`;
  const { ok, data } = await api('GET', '/api/bookings/my');
  if (!ok || !data.length) { tbody.innerHTML = emptyRow(10, '📋', 'No bookings yet'); return; }
  tbody.innerHTML = data.map(b => `
    <tr>
      <td>${b.booking_id}</td><td>${b.hotel_name}</td>
      <td>${b.room_number}</td><td>${b.room_type}</td>
      <td>${b.check_in}</td><td>${b.check_out}</td>
      <td>${b.total_nights}</td><td>${rupees(b.total_amount)}</td>
      <td>${statusBadge(b.status)}</td><td>${b.booked_at}</td>
    </tr>`).join('');
}

/* =============================================  CANCEL BOOKING  */
async function loadCancellable() {
  const { ok, data } = await api('GET', '/api/bookings/my');
  const today = new Date().toISOString().split('T')[0];
  const eligible = ok ? data.filter(b => b.status === 'Confirmed' && b.check_in > today) : [];
  const el = document.getElementById('cancellable-list');
  if (!eligible.length) {
    el.innerHTML = `<div class="empty-state"><div class="empty-icon">✅</div><h4>No cancellable bookings</h4><p>Only future confirmed bookings can be cancelled.</p></div>`;
    return;
  }
  el.innerHTML = eligible.map(b => `
    <div style="display:flex;align-items:center;justify-content:space-between;padding:16px;background:var(--white);border:1.5px solid var(--border);border-radius:var(--radius);margin-bottom:12px;gap:12px;flex-wrap:wrap">
      <div>
        <div style="font-weight:700">#${b.booking_id} — ${b.hotel_name}</div>
        <div style="font-size:.85rem;color:var(--text-light)">Room ${b.room_number} · ${b.check_in} → ${b.check_out} · ${rupees(b.total_amount)}</div>
      </div>
      <button class="btn btn-danger btn-sm" onclick="cancelBooking(${b.booking_id})">Cancel Booking</button>
    </div>`).join('');
}

async function cancelBooking(bookingId) {
  if (!confirm('Are you sure you want to cancel this booking?')) return;
  const { ok, data } = await api('PUT', `/api/bookings/cancel/${bookingId}`);
  if (ok) { showToast(data.message, 'success'); loadCancellable(); }
  else    { showToast(data.error,   'error'); }
}

/* =============================================  PROFILE  */
async function loadProfile() {
  const { ok, data } = await api('GET', '/api/profile');
  const el = document.getElementById('profile-info');
  if (!ok) { el.innerHTML = '<p>Failed to load profile.</p>'; return; }
  el.innerHTML = `
    <div style="display:flex;flex-direction:column;gap:4px">
      ${profileRow('User ID',      data.user_id)}
      ${profileRow('Full Name',    data.full_name)}
      ${profileRow('Email',        data.email)}
      ${profileRow('Phone',        data.phone || '—')}
      ${profileRow('Role',         `<span class="badge badge-customer">Customer</span>`)}
      ${profileRow('Member Since', data.created_at)}
    </div>`;
}

async function prefillProfile() {
  const { ok, data } = await api('GET', '/api/profile');
  if (!ok) return;
  document.getElementById('upd-name').value  = data.full_name || '';
  document.getElementById('upd-phone').value = data.phone     || '';
}

async function saveProfile(e) {
  e.preventDefault();
  const { ok, data } = await api('PUT', '/api/profile/update', {
    full_name: document.getElementById('upd-name').value.trim(),
    phone:     document.getElementById('upd-phone').value.trim(),
  });
  if (ok) { showToast(data.message, 'success'); }
  else    { showToast(data.error,   'error'); }
}

/* ---- Init ---- */
loadOverview();

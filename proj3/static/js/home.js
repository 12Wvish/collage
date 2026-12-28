/* =============================================
   home.js  — landing page logic
   ============================================= */

/* Navbar scroll */
window.addEventListener('scroll', () => {
  document.getElementById('navbar')?.classList.toggle('scrolled', window.scrollY > 50);
});

/* Pre-select role tab when clicking feature card buttons */
function openLoginModal(role) {
  openModal('login-modal');
  const tab = document.querySelector(`#login-modal .role-tab[data-role="${role}"]`);
  if (tab) { tab.click(); }
}

/* Load live stats from API */
async function loadStats() {
  try {
    const r = await api('GET', '/api/admin/stats');
    // These endpoints need admin session — use public hotel count instead
  } catch (_) {}

  // Public counts
  try {
    const hotels = await api('GET', '/api/hotels');
    if (hotels.ok) {
      document.getElementById('stat-hotels').textContent   = hotels.data.length + '+';
    }
  } catch (_) {}
}
loadStats();

/* Login handler */
async function handleLogin(e) {
  e.preventDefault();
  const btn  = document.getElementById('login-btn');
  const email = document.getElementById('login-email').value.trim();
  const pwd   = document.getElementById('login-password').value;
  const role  = document.getElementById('login-role').value;

  btn.disabled = true; btn.textContent = 'Logging in…';
  const { ok, data } = await api('POST', '/api/login', { email, password: pwd, role });
  btn.disabled = false; btn.textContent = 'Login';

  if (ok) {
    showToast(data.message, 'success');
    setTimeout(() => {
      if (data.role === 'admin')    window.location.href = '/admin';
      else if (data.role === 'owner') window.location.href = '/owner';
      else                           window.location.href = '/customer';
    }, 700);
  } else {
    showToast(data.error || 'Login failed.', 'error');
  }
}

/* Register handler */
async function handleRegister(e) {
  e.preventDefault();
  const btn     = document.getElementById('reg-btn');
  const name    = document.getElementById('reg-name').value.trim();
  const email   = document.getElementById('reg-email').value.trim();
  const phone   = document.getElementById('reg-phone').value.trim();
  const pwd     = document.getElementById('reg-password').value;
  const confirm = document.getElementById('reg-confirm').value;
  const role    = document.getElementById('reg-role').value;

  if (!email.toLowerCase().endsWith('@gmail.com')) { showToast('Only @gmail.com addresses are allowed.', 'error'); return; }
  if (pwd !== confirm) { showToast('Passwords do not match.', 'error'); return; }

  btn.disabled = true; btn.textContent = 'Creating account…';
  const { ok, data } = await api('POST', '/api/register', { full_name: name, email, phone, password: pwd, role });
  btn.disabled = false; btn.textContent = 'Create Account';

  if (ok) {
    showToast(data.message, 'success');
    setTimeout(() => {
      window.location.href = data.role === 'owner' ? '/owner' : '/customer';
    }, 700);
  } else {
    showToast(data.error || 'Registration failed.', 'error');
  }
}

/* Intersection observer for scroll animations */
const observer = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.style.opacity    = '1';
      entry.target.style.transform  = 'translateY(0)';
    }
  });
}, { threshold: 0.1 });

document.querySelectorAll('.feature-card, .step, .about-card-front, .contact-form').forEach(el => {
  el.style.opacity    = '0';
  el.style.transform  = 'translateY(24px)';
  el.style.transition = 'opacity .6s ease, transform .6s ease';
  observer.observe(el);
});

/* =============================================
   FITPRO AUTH MANAGEMENT
   auth.js — Session helpers & route guards
   ============================================= */

const AUTH_KEYS = {
  TOKEN:     'token',
  ROLE:      'role',
  USER_ID:   'userId',
  FULL_NAME: 'fullName',
};

const ROLE_DASHBOARDS = {
  client: '/frontend/dashboard-client.html',
  coach:  '/frontend/dashboard-coach.html',
  admin:  '/frontend/dashboard-admin.html',
};

// ─── Save session after login/register ──────────────────
function saveSession(token, role, userId, fullName) {
  localStorage.setItem(AUTH_KEYS.TOKEN,     token);
  localStorage.setItem(AUTH_KEYS.ROLE,      role);
  localStorage.setItem(AUTH_KEYS.USER_ID,   String(userId));
  localStorage.setItem(AUTH_KEYS.FULL_NAME, fullName || '');
}

// ─── Get session object ─────────────────────────────────
function getSession() {
  return {
    token:    localStorage.getItem(AUTH_KEYS.TOKEN),
    role:     localStorage.getItem(AUTH_KEYS.ROLE),
    userId:   localStorage.getItem(AUTH_KEYS.USER_ID),
    fullName: localStorage.getItem(AUTH_KEYS.FULL_NAME) || 'Usuario',
    isLoggedIn: !!localStorage.getItem(AUTH_KEYS.TOKEN),
  };
}

// ─── Clear session and redirect to login ────────────────
function clearSession() {
  localStorage.removeItem(AUTH_KEYS.TOKEN);
  localStorage.removeItem(AUTH_KEYS.ROLE);
  localStorage.removeItem(AUTH_KEYS.USER_ID);
  localStorage.removeItem(AUTH_KEYS.FULL_NAME);
  window.location.href = '/frontend/index.html';
}

// ─── Require auth — redirect to login if no token ───────
function requireAuth() {
  const { token } = getSession();
  if (!token) {
    window.location.href = '/frontend/index.html';
    return false;
  }
  return true;
}

// ─── Require specific role ───────────────────────────────
function requireRole(requiredRole) {
  if (!requireAuth()) return false;
  const { role } = getSession();
  if (role !== requiredRole) {
    redirectToDashboard(role);
    return false;
  }
  return true;
}

// ─── Redirect to role-based dashboard ───────────────────
function redirectToDashboard(role) {
  const path = ROLE_DASHBOARDS[role] || '/frontend/index.html';
  window.location.href = path;
}

// ─── Get user initials for avatar placeholder ────────────
function getUserInitials(fullName) {
  if (!fullName) return '?';
  return fullName
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map(w => w[0].toUpperCase())
    .join('');
}

// ─── Format date to Spanish ─────────────────────────────
function formatDateES(dateStr) {
  if (!dateStr) return '—';
  const months = [
    'enero','febrero','marzo','abril','mayo','junio',
    'julio','agosto','septiembre','octubre','noviembre','diciembre'
  ];
  const d = new Date(dateStr);
  if (isNaN(d.getTime())) return dateStr;
  return `${d.getDate()} de ${months[d.getMonth()]} de ${d.getFullYear()}`;
}

// ─── Format time (HH:MM) ─────────────────────────────────
function formatTime(timeStr) {
  if (!timeStr) return '—';
  return timeStr.substring(0, 5);
}

// ─── Auto-redirect if already logged in (for index.html) ─
function autoRedirectIfLoggedIn() {
  const { token, role } = getSession();
  if (token && role) redirectToDashboard(role);
}

// ─── Show global toast notification ─────────────────────
function showToast(message, type = 'success', duration = 3500) {
  const existing = document.getElementById('fitpro-toast');
  if (existing) existing.remove();

  const toast = document.createElement('div');
  toast.id = 'fitpro-toast';
  toast.style.cssText = `
    position: fixed;
    bottom: 24px;
    right: 24px;
    padding: 1rem 1.5rem;
    border-radius: 12px;
    font-size: 0.9rem;
    font-weight: 600;
    max-width: 360px;
    z-index: 9999;
    display: flex;
    align-items: center;
    gap: 0.75rem;
    animation: slideLeft 0.3s ease;
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
    border: 1px solid transparent;
  `;

  const styles = {
    success: { bg: 'rgba(68,255,136,0.12)', border: 'rgba(68,255,136,0.3)', color: '#44ff88', icon: '✓' },
    error:   { bg: 'rgba(255,68,68,0.12)',  border: 'rgba(255,68,68,0.3)',  color: '#ff4444', icon: '✕' },
    warning: { bg: 'rgba(255,170,0,0.12)',  border: 'rgba(255,170,0,0.3)',  color: '#ffaa00', icon: '⚠' },
    info:    { bg: 'rgba(68,136,255,0.12)', border: 'rgba(68,136,255,0.3)', color: '#4488ff', icon: 'ℹ' },
  };

  const s = styles[type] || styles.info;
  toast.style.background = s.bg;
  toast.style.borderColor = s.border;
  toast.style.color = s.color;
  toast.innerHTML = `<span style="font-size:1.1rem">${s.icon}</span><span style="color:#e0e0e0">${message}</span>`;

  document.body.appendChild(toast);

  setTimeout(() => {
    toast.style.animation = 'fadeOut 0.3s ease forwards';
    setTimeout(() => toast.remove(), 300);
  }, duration);
}

// ─── Set button loading state ────────────────────────────
function setButtonLoading(btn, isLoading, originalText = '') {
  if (!btn) return;
  if (isLoading) {
    btn._originalText = btn.innerHTML;
    btn.innerHTML = '<span class="loader loader-sm" style="border-top-color:#000"></span>';
    btn.disabled = true;
    btn.style.opacity = '0.8';
  } else {
    btn.innerHTML = originalText || btn._originalText || btn.innerHTML;
    btn.disabled = false;
    btn.style.opacity = '';
  }
}

// ─── Create skeleton placeholders ───────────────────────
function createSkeletons(container, count = 4, height = '80px') {
  container.innerHTML = Array(count)
    .fill(null)
    .map(() => `<div class="skeleton" style="height:${height};margin-bottom:0.75rem;border-radius:12px"></div>`)
    .join('');
}

// ─── Status badge HTML ───────────────────────────────────
function statusBadge(status) {
  const map = {
    pending:   ['pendiente',  'badge-pending'],
    confirmed: ['confirmada', 'badge-confirmed'],
    done:      ['realizada',  'badge-done'],
    cancelled: ['cancelada',  'badge-cancelled'],
  };
  const [label, cls] = map[status] || [status, 'badge-gold'];
  return `<span class="badge ${cls}">${label}</span>`;
}

// ─── Safe set text content ───────────────────────────────
function setText(selector, text) {
  const el = typeof selector === 'string'
    ? document.querySelector(selector)
    : selector;
  if (el) el.textContent = text ?? '—';
}

// ─── Export globally ─────────────────────────────────────
window.auth = {
  saveSession,
  getSession,
  clearSession,
  requireAuth,
  requireRole,
  redirectToDashboard,
  autoRedirectIfLoggedIn,
  getUserInitials,
  formatDateES,
  formatTime,
  showToast,
  setButtonLoading,
  createSkeletons,
  statusBadge,
  setText,
};

// Convenience globals
window.saveSession        = saveSession;
window.getSession         = getSession;
window.clearSession       = clearSession;
window.requireAuth        = requireAuth;
window.requireRole        = requireRole;
window.redirectToDashboard = redirectToDashboard;
window.showToast          = showToast;
window.setButtonLoading   = setButtonLoading;
window.statusBadge        = statusBadge;
window.getUserInitials    = getUserInitials;
window.formatDateES       = formatDateES;
window.formatTime         = formatTime;

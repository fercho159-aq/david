/* =============================================
   FITPRO - COACH DASHBOARD JS
   dashboard-coach.js
   ============================================= */

let coachData    = { clients: [], appointments: [], profile: null };
let allAppointments = [];
let allClients      = [];
let currentApptId   = null;
let apptFilter      = 'all';

// ─── Init ────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', async () => {
  requireAuth();
  requireRole('coach');

  const session = getSession();
  const name = session.fullName;
  const initials = getUserInitials(name);

  setText('#coach-sidebar-name', name);
  setText('#coach-welcome-name', name.split(' ')[0]);
  document.querySelectorAll('#coach-sidebar-avatar, #coach-topbar-avatar').forEach(el => { el.textContent = initials; });
  setText('#coach-profile-avatar', initials);
  setText('#coach-profile-name', name);

  await loadCoachData();
});

// ─── SPA Navigation ──────────────────────────────────────
function showSection(name, clickedItem) {
  document.querySelectorAll('.section-panel').forEach(el => el.classList.remove('active'));
  document.getElementById(`section-${name}`)?.classList.add('active');
  document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
  if (clickedItem) clickedItem.classList.add('active');

  const titles = { inicio:'Inicio', clientes:'Mis Clientes', citas:'Citas', rutinas:'Gestionar Rutinas' };
  setText('#coach-top-title', titles[name] || name);
  closeSidebar();

  if (name === 'clientes' && allClients.length > 0) renderClientsTable(allClients);
  if (name === 'citas')    renderCoachAppts(allAppointments, apptFilter);
}

// ─── Load data ───────────────────────────────────────────
async function loadCoachData() {
  try {
    [coachData.clients, coachData.appointments] = await Promise.allSettled([
      api.getMyClients(),
      api.getCoachAppointments(),
    ]).then(r => r.map(res => res.status === 'fulfilled' ? res.value || [] : []));

    allClients      = coachData.clients;
    allAppointments = coachData.appointments;

    // Stats
    setText('#stat-clients', allClients.length);
    const thisMonth = new Date().getMonth();
    const thisMonthAppts = allAppointments.filter(a => new Date(a.date).getMonth() === thisMonth);
    setText('#stat-appts', thisMonthAppts.length);
    setText('#stat-evals', allClients.filter(c => c.last_evaluation).length);

    // Coach profile specialties (use session or default)
    const specs = ['Hipertrofia', 'Pérdida de grasa', 'Nutrición'];
    document.getElementById('coach-profile-specs').innerHTML =
      specs.map(s => `<span class="specialty-chip">${s}</span>`).join('');

    renderTodayAppts();
    renderClientsTable(allClients);
    renderCoachAppts(allAppointments, 'all');
    populateClientSelect();
    updateBadge();

  } catch (err) {
    console.error('Error loading coach data:', err);
    showToast('Error al cargar datos del panel.', 'error');
  }
}

// ─── Today's appointments ────────────────────────────────
function renderTodayAppts() {
  const today = new Date().toDateString();
  const todayAppts = allAppointments.filter(a => new Date(a.date).toDateString() === today);
  const container = document.getElementById('today-appts-list');

  if (todayAppts.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <div class="empty-state-icon">🎉</div>
        <div class="empty-state-title">Sin citas hoy</div>
        <div class="empty-state-desc">No tienes citas programadas para hoy.</div>
      </div>`;
    return;
  }

  container.innerHTML = todayAppts.map(a => `
    <div class="appointment-card mb-2">
      <div class="appt-date-box">
        <span class="appt-date-day" style="font-size:.9rem">${formatTime(a.time)}</span>
      </div>
      <div class="appt-info">
        <div class="appt-coach">${a.client_name || 'Cliente'}</div>
        <div class="appt-time">${statusBadge(a.status)}</div>
      </div>
      <button class="btn btn-secondary btn-sm" onclick="openApptModal('${a.id}')">Actualizar</button>
    </div>`).join('');
}

// ─── Clients table ────────────────────────────────────────
function renderClientsTable(clients) {
  const tbody = document.getElementById('clients-tbody');
  if (!clients.length) {
    tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;padding:2rem;color:var(--color-text-muted)">No tienes clientes asignados aún.</td></tr>`;
    return;
  }

  tbody.innerHTML = clients.map(c => `
    <tr>
      <td>
        <div class="client-row-avatar">
          <div class="avatar-placeholder avatar-sm">${getUserInitials(c.full_name || 'U')}</div>
          <div>
            <div class="client-row-name">${c.full_name || '—'}</div>
            <div class="client-row-email">${c.email || '—'}</div>
          </div>
        </div>
      </td>
      <td>${c.primary_objective ? `<span class="specialty-chip">${formatObjective(c.primary_objective)}</span>` : '—'}</td>
      <td>${c.last_evaluation ? formatDateES(c.last_evaluation) : '<span class="text-muted">Sin evaluación</span>'}</td>
      <td>${c.current_weight ? `<strong>${c.current_weight} kg</strong>` : '—'}</td>
      <td>${c.is_active ? '<span class="badge badge-done">Activo</span>' : '<span class="badge badge-cancelled">Inactivo</span>'}</td>
      <td><button class="btn btn-secondary btn-sm" onclick="openClientDetail(${JSON.stringify(c).replace(/"/g,"'")})">Ver detalle</button></td>
    </tr>`).join('');
}

function formatObjective(obj) {
  const map = {
    muscle_gain:'Ganar músculo', fat_loss:'Perder grasa', visceral_reduction:'Grasa visceral',
    definition:'Definición', fitness:'Condición física', health:'Salud general'
  };
  return map[obj] || obj;
}

function filterClients() {
  const q = document.getElementById('client-search').value.toLowerCase();
  const filtered = allClients.filter(c =>
    (c.full_name || '').toLowerCase().includes(q) ||
    (c.email     || '').toLowerCase().includes(q)
  );
  renderClientsTable(filtered);
}

// ─── Client detail panel ─────────────────────────────────
function openClientDetail(client) {
  if (typeof client === 'string') client = JSON.parse(client.replace(/'/g,'"'));
  const panel = document.getElementById('client-detail-panel');
  panel.style.display = 'block';
  panel.scrollIntoView({ behavior: 'smooth' });

  setText('#client-detail-name', `Detalle — ${client.full_name}`);

  document.getElementById('client-detail-metrics').innerHTML = `
    <h4 style="margin-bottom:1rem;font-size:.95rem">Métricas principales</h4>
    <div class="metric-row"><span class="metric-label">Email</span><span class="metric-value" style="font-size:.82rem">${client.email || '—'}</span></div>
    <div class="metric-row"><span class="metric-label">Peso actual</span><span class="metric-value">${client.current_weight ? client.current_weight + ' kg' : '—'}</span></div>
    <div class="metric-row"><span class="metric-label">% Grasa</span><span class="metric-value">${client.body_fat ? client.body_fat + '%' : '—'}</span></div>
    <div class="metric-row"><span class="metric-label">Masa muscular</span><span class="metric-value">${client.muscle_mass ? client.muscle_mass + ' kg' : '—'}</span></div>
    <div class="metric-row"><span class="metric-label">Objetivo</span><span class="metric-value">${formatObjective(client.primary_objective || '—')}</span></div>
    <div class="metric-row"><span class="metric-label">Última evaluación</span><span class="metric-value">${client.last_evaluation ? formatDateES(client.last_evaluation) : '—'}</span></div>
  `;

  // Simple placeholder chart
  if (client.progress_history && client.progress_history.length > 1) {
    const labels  = client.progress_history.map(p => formatDateES(p.date).slice(0, 6));
    const weights = client.progress_history.map(p => p.weight);
    createLineChart('clientProgressChart', labels, [{ label: 'Peso (kg)', data: weights }]);
  } else {
    document.getElementById('client-detail-chart').innerHTML =
      `<div class="empty-state"><div class="empty-state-icon">📈</div><div class="empty-state-desc">Sin historial de progreso</div></div>`;
  }
}

function closeClientDetail() {
  document.getElementById('client-detail-panel').style.display = 'none';
}

// ─── Coach appointments ───────────────────────────────────
function renderCoachAppts(appts, filter) {
  apptFilter = filter;
  const filtered = filter === 'all' ? appts : appts.filter(a => a.status === filter);
  const container = document.getElementById('coach-appts-list');

  if (!filtered.length) {
    container.innerHTML = `<div class="empty-state"><div class="empty-state-icon">📅</div><div class="empty-state-title">Sin citas ${filter !== 'all' ? 'en este estado' : ''}</div></div>`;
    return;
  }

  container.innerHTML = filtered.map(a => {
    const d = new Date(a.date);
    return `
      <div class="appointment-card mb-2 animate-slideUp">
        <div class="appt-date-box">
          <span class="appt-date-day">${d.getDate()}</span>
          <span class="appt-date-mon">${['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic'][d.getMonth()]}</span>
        </div>
        <div class="appt-info">
          <div class="appt-coach">${a.client_name || 'Cliente'}</div>
          <div class="appt-time">${formatTime(a.time)} · ${statusBadge(a.status)}</div>
          ${a.notes ? `<div style="font-size:.78rem;color:var(--color-text-faint);margin-top:.2rem">${a.notes}</div>` : ''}
        </div>
        <div style="display:flex;gap:.5rem;flex-shrink:0;flex-wrap:wrap">
          ${a.status === 'pending' ? `<button class="btn btn-secondary btn-sm" onclick="quickStatus('${a.id}','confirmed')">Confirmar</button>` : ''}
          ${(a.status === 'pending'||a.status==='confirmed') ? `<button class="btn btn-primary btn-sm" onclick="openApptModal('${a.id}')">Gestionar</button>` : ''}
        </div>
      </div>`;
  }).join('');
}

function filterAppts(filter, btn) {
  document.querySelectorAll('#section-citas .btn').forEach(b => b.classList.remove('btn-primary'));
  document.querySelectorAll('#section-citas .btn').forEach(b => b.classList.add('btn-ghost'));
  if (btn) { btn.classList.remove('btn-ghost'); btn.classList.add('btn-primary'); }
  renderCoachAppts(allAppointments, filter);
}

async function quickStatus(id, status) {
  try {
    await api.updateAppointmentStatus(id, status);
    const appt = allAppointments.find(a => a.id == id);
    if (appt) appt.status = status;
    renderCoachAppts(allAppointments, apptFilter);
    renderTodayAppts();
    updateBadge();
    showToast(`Cita ${status === 'confirmed' ? 'confirmada' : 'actualizada'} ✓`, 'success');
  } catch (err) {
    showToast(err.message || 'Error al actualizar.', 'error');
  }
}

// ─── Appointment modal ────────────────────────────────────
function openApptModal(id) {
  currentApptId = id;
  const appt = allAppointments.find(a => a.id == id);
  if (appt) {
    const radio = document.querySelector(`input[name="appt-status"][value="${appt.status}"]`);
    if (radio) radio.checked = true;
    document.getElementById('appt-modal-notes').value = appt.notes || '';
  }
  document.getElementById('appt-modal').classList.remove('hidden');
}

function closeApptModal() {
  document.getElementById('appt-modal').classList.add('hidden');
  currentApptId = null;
}

async function saveApptStatus() {
  const status = document.querySelector('input[name="appt-status"]:checked')?.value;
  const notes  = document.getElementById('appt-modal-notes').value.trim();

  if (!status) { showToast('Selecciona un estado.', 'warning'); return; }

  const btn = document.getElementById('appt-modal-save');
  setButtonLoading(btn, true);

  try {
    await api.updateAppointmentStatus(currentApptId, status, notes);
    const appt = allAppointments.find(a => a.id == currentApptId);
    if (appt) { appt.status = status; appt.notes = notes; }
    closeApptModal();
    renderCoachAppts(allAppointments, apptFilter);
    renderTodayAppts();
    updateBadge();
    showToast('Estado de cita actualizado ✓', 'success');
  } catch (err) {
    showToast(err.message || 'Error al guardar.', 'error');
  } finally {
    setButtonLoading(btn, false, 'Guardar');
  }
}

// ─── Routine notes ────────────────────────────────────────
function populateClientSelect() {
  const select = document.getElementById('routine-client-select');
  allClients.forEach(c => {
    const opt = document.createElement('option');
    opt.value = c.id;
    opt.textContent = c.full_name;
    select.appendChild(opt);
  });
}

async function saveRoutineNotes() {
  const clientId = document.getElementById('routine-client-select').value;
  const notes    = document.getElementById('routine-notes').value.trim();
  const alertEl  = document.getElementById('routine-alert');
  const btn      = document.getElementById('save-notes-btn');

  alertEl.style.display = 'none';
  if (!clientId) { alertEl.textContent = 'Selecciona un cliente.'; alertEl.className = 'alert alert-error'; alertEl.style.display = 'flex'; return; }

  setButtonLoading(btn, true);
  try {
    await api.updateRoutineNotes(clientId, notes);
    showToast('Notas guardadas correctamente ✓', 'success');
  } catch (err) {
    alertEl.textContent = err.message || 'Error al guardar notas.';
    alertEl.className = 'alert alert-error';
    alertEl.style.display = 'flex';
  } finally {
    setButtonLoading(btn, false, '💾 Guardar notas');
  }
}

function updateBadge() {
  const count = allAppointments.filter(a => a.status === 'pending').length;
  const badge = document.getElementById('coach-appt-badge');
  if (!badge) return;
  badge.textContent = count;
  badge.style.display = count > 0 ? 'inline-flex' : 'none';
}

// ─── Sidebar ─────────────────────────────────────────────
function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
  document.getElementById('sidebar-overlay').classList.toggle('active');
}
function closeSidebar() {
  document.getElementById('sidebar').classList.remove('open');
  document.getElementById('sidebar-overlay').classList.remove('active');
}

// Expose globals
window.showSection      = showSection;
window.filterClients    = filterClients;
window.openClientDetail = openClientDetail;
window.closeClientDetail = closeClientDetail;
window.filterAppts      = filterAppts;
window.quickStatus      = quickStatus;
window.openApptModal    = openApptModal;
window.closeApptModal   = closeApptModal;
window.saveApptStatus   = saveApptStatus;
window.saveRoutineNotes = saveRoutineNotes;
window.toggleSidebar    = toggleSidebar;
window.closeSidebar     = closeSidebar;

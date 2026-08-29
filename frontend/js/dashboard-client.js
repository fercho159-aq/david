/* =============================================
   FITPRO - CLIENT DASHBOARD JS
   dashboard-client.js
   ============================================= */

let clientData   = { eval: null, routine: null, meal: null, progress: [], appointments: [], coach: null };
let activeSection = 'inicio';

// ─── Init ────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', async () => {
  requireAuth();
  requireRole('client');

  const session = getSession();
  setText('#sidebar-name', session.fullName);
  setText('#welcome-name', session.fullName.split(' ')[0]);

  const initials = getUserInitials(session.fullName);
  document.querySelectorAll('#sidebar-avatar, #topbar-avatar').forEach(el => { el.textContent = initials; });

  // Check for direct section param
  const params = new URLSearchParams(window.location.search);
  const sec = params.get('section');
  if (sec) showSection(sec, null);

  await loadAllData();
});

// ─── SPA Navigation ─────────────────────────────────────
function showSection(name, clickedItem) {
  activeSection = name;

  // Hide all sections
  document.querySelectorAll('.section-panel').forEach(el => el.classList.remove('active'));
  // Show target
  const target = document.getElementById(`section-${name}`);
  if (target) target.classList.add('active');

  // Update nav items
  document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
  if (clickedItem) clickedItem.classList.add('active');
  else {
    const navEl = document.getElementById(`nav-${name}`);
    if (navEl) navEl.classList.add('active');
  }

  // Update top bar title
  const titles = {
    inicio:      'Inicio',
    evaluacion:  'Mi Evaluación',
    rutina:      'Mi Rutina',
    alimentacion:'Mi Alimentación',
    progreso:    'Mi Progreso',
    coach:       'Mi Coach',
    citas:       'Mis Citas',
  };
  setText('#top-bar-title', titles[name] || name);

  closeSidebar();

  // Lazy-initialize charts when section becomes visible
  if (name === 'progreso' && clientData.progress.length > 0) renderProgressChart();
  if (name === 'alimentacion' && clientData.meal) renderDashMeals();
  if (name === 'rutina' && clientData.routine) renderDashRoutine();
}

// ─── Load all data in parallel ────────────────────────────
async function loadAllData() {
  try {
    [clientData.eval, clientData.routine, clientData.meal, clientData.progress, clientData.appointments, clientData.coach] =
      await Promise.allSettled([
        api.getMyEvaluation(),
        api.getMyRoutine(),
        api.getMyMealPlan(),
        api.getMyProgress(),
        api.getMyAppointments(),
        api.getMyCoach(),
      ]).then(r => r.map(res => res.status === 'fulfilled' ? res.value : null));

    clientData.progress     = clientData.progress     || [];
    clientData.appointments = clientData.appointments || [];

    renderHomeStats();
    renderHomeChart();
    renderNextAppt();
    renderEvalSection();
    renderDashRoutine();
    renderDashMeals();
    renderProgressSection();
    renderCoachSection();
    renderAppointmentsSection();
    updateApptBadge();

  } catch (err) {
    console.error('Error loading dashboard data:', err);
    showToast('Error al cargar algunos datos del dashboard.', 'warning');
  }
}

// ─── HOME STATS ───────────────────────────────────────────
function renderHomeStats() {
  const ev = clientData.eval || {};
  const prog = clientData.progress || [];
  const latest = prog[prog.length - 1];
  const first  = prog[0];

  const weightVal    = latest?.weight     ?? ev.weight     ?? '—';
  const fatVal       = latest?.body_fat   ?? ev.body_fat   ?? '—';
  const muscleVal    = latest?.muscle_mass ?? ev.muscle_mass ?? '—';
  const daysVal      = prog.length;

  const weightChange = (latest && first && latest !== first)
    ? ((latest.weight - first.weight) > 0 ? `+${(latest.weight - first.weight).toFixed(1)} kg` : `${(latest.weight - first.weight).toFixed(1)} kg`)
    : null;

  const stats = [
    { icon: '⚖️', value: weightVal !== '—' ? `${weightVal} kg` : '—', label: 'Peso Actual',     change: weightChange },
    { icon: '🔥', value: fatVal    !== '—' ? `${fatVal}%`      : '—', label: '% Grasa Corporal', change: null },
    { icon: '💪', value: muscleVal !== '—' ? `${muscleVal} kg` : '—', label: 'Masa Muscular',    change: null },
    { icon: '📅', value: `${daysVal}`,                                  label: 'Registros totales', change: null },
  ];

  document.getElementById('home-stats').innerHTML = stats.map(s => `
    <div class="stat-card animate-slideUp">
      <div class="stat-icon">${s.icon}</div>
      <div class="stat-content">
        <div class="stat-number">${s.value}</div>
        <div class="stat-label">${s.label}</div>
        ${s.change ? `<div class="stat-change ${s.change.startsWith('+') ? 'positive' : 'negative'}">${s.change} total</div>` : ''}
      </div>
    </div>
  `).join('');
}

// ─── HOME WEIGHT CHART ───────────────────────────────────
function renderHomeChart() {
  const prog = clientData.progress || [];
  if (prog.length < 2) {
    document.getElementById('homeWeightChart').parentElement.innerHTML +=
      '<p class="text-muted text-center" style="font-size:.82rem;margin-top:.5rem">Registra tu peso para ver la gráfica</p>';
    return;
  }
  const labels   = prog.map(p => formatDateES(p.date).slice(0, 6));
  const weights  = prog.map(p => p.weight);
  createLineChart('homeWeightChart', labels, [{ label: 'Peso (kg)', data: weights }]);
}

// ─── NEXT APPOINTMENT ────────────────────────────────────
function renderNextAppt() {
  const upcoming = (clientData.appointments || [])
    .filter(a => a.status === 'pending' || a.status === 'confirmed')
    .sort((a, b) => new Date(a.date) - new Date(b.date));

  const next = upcoming[0];
  const container = document.getElementById('next-appt-card');
  if (!next) return; // keep empty state

  const d = new Date(next.date);
  container.innerHTML = `
    <div class="appointment-card">
      <div class="appt-date-box">
        <span class="appt-date-day">${d.getDate()}</span>
        <span class="appt-date-mon">${['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic'][d.getMonth()]}</span>
      </div>
      <div class="appt-info">
        <div class="appt-coach">${next.coach_name || 'Coach asignado'}</div>
        <div class="appt-time">${formatTime(next.time)} · ${statusBadge(next.status)}</div>
      </div>
    </div>
    <div class="text-center mt-3">
      <a href="appointments.html" class="btn btn-ghost btn-sm w-full">Ver todas mis citas</a>
    </div>`;
}

// ─── EVAL SECTION ────────────────────────────────────────
function renderEvalSection() {
  const ev = clientData.eval || {};

  const metrics = [
    { icon: '⚖️', value: ev.bmi?.toFixed(1) || '—', label: 'IMC' },
    { icon: '🔥', value: ev.body_fat ? `${ev.body_fat}%` : '—', label: '% Grasa' },
    { icon: '💪', value: ev.muscle_mass ? `${ev.muscle_mass} kg` : '—', label: 'Masa Muscular' },
    { icon: '🔥', value: ev.daily_calories ? `${ev.daily_calories} kcal` : '—', label: 'Calorías' },
  ];

  document.getElementById('eval-metrics-grid').innerHTML = metrics.map(m => `
    <div class="stat-card">
      <div class="stat-icon">${m.icon}</div>
      <div class="stat-content">
        <div class="stat-number">${m.value}</div>
        <div class="stat-label">${m.label}</div>
      </div>
    </div>
  `).join('');

  document.getElementById('eval-diag-body').innerHTML = `
    <p style="color:var(--color-text-secondary);line-height:1.7;font-size:.9rem">
      ${ev.diagnosis || 'Completa tu registro para obtener tu diagnóstico personalizado con IA. Ve a la página de evaluación completa para más detalles.'}
    </p>`;
}

// ─── ROUTINE SECTION ─────────────────────────────────────
function renderDashRoutine() {
  const weeks = clientData.routine?.weeks || getDashMockWeeks();
  const container = document.getElementById('dash-routine-weeks');

  container.innerHTML = weeks.map((week, wi) => `
    <div class="tab-content ${wi === 0 ? 'active' : ''}" id="dash-week-${wi + 1}">
      ${week.days.map(day => renderDashDayCard(day)).join('')}
    </div>
  `).join('');
}

function renderDashDayCard(day) {
  const exercises = day.exercises || [];
  return `
    <div class="card mb-3">
      <div class="card-header">
        <h4 style="font-size:.95rem">${day.day_name || day.name}</h4>
        <span class="specialty-chip">${day.muscle_group || 'Descanso'}</span>
      </div>
      ${exercises.length > 0 ? `
      <div style="overflow-x:auto">
        <table class="table-dark">
          <thead><tr><th>Ejercicio</th><th>Series</th><th>Reps</th><th>Descanso</th></tr></thead>
          <tbody>
            ${exercises.map(ex => `<tr><td class="td-highlight">${ex.name}</td><td>${ex.sets}</td><td>${ex.reps}</td><td>${ex.rest || '60s'}</td></tr>`).join('')}
          </tbody>
        </table>
      </div>` : `<div class="card-body text-muted" style="font-size:.85rem">Día de descanso activo — hidratación y movilidad.</div>`}
    </div>`;
}

function getDashMockWeeks() {
  return [{ week: 1, days: [
    { day_name: 'Lunes',    muscle_group: 'Pecho + Tríceps',    exercises: [{ name:'Press plano', sets:4, reps:'8-10', rest:'90s' },{ name:'Press inclinado', sets:3, reps:'10-12', rest:'75s' }] },
    { day_name: 'Martes',   muscle_group: 'Espalda + Bíceps',   exercises: [{ name:'Jalón al pecho', sets:4, reps:'8-10', rest:'90s' },{ name:'Remo con barra', sets:3, reps:'8-10', rest:'90s' }] },
    { day_name: 'Miércoles',muscle_group: 'Descanso',            exercises: [] },
    { day_name: 'Jueves',   muscle_group: 'Hombros',            exercises: [{ name:'Press militar', sets:4, reps:'8-10', rest:'90s' },{ name:'Elevaciones laterales', sets:4, reps:'12-15', rest:'60s' }] },
    { day_name: 'Viernes',  muscle_group: 'Pierna completa',    exercises: [{ name:'Sentadilla', sets:4, reps:'6-8', rest:'120s' },{ name:'Peso muerto rumano', sets:3, reps:'10-12', rest:'90s' }] },
    { day_name: 'Sábado',   muscle_group: 'Cardio + Core',      exercises: [{ name:'HIIT caminadora', sets:1, reps:'20 min', rest:'—' },{ name:'Plancha', sets:4, reps:'45 seg', rest:'30s' }] },
    { day_name: 'Domingo',  muscle_group: 'Descanso',            exercises: [] },
  ]}];
}

function showRoutineWeek(n, btn) {
  document.querySelectorAll('#dash-routine-weeks .tab-content').forEach(el => el.classList.remove('active'));
  const target = document.getElementById(`dash-week-${n}`);
  if (target) target.classList.add('active');
  document.querySelectorAll('#routine-dash-tabs .tab-btn').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');
}

// ─── MEAL PLAN SECTION ───────────────────────────────────
function renderDashMeals() {
  const plan = clientData.meal || { protein_g: 190, carbs_g: 230, fats_g: 65 };
  const protein = plan.protein_g || 190;
  const carbs   = plan.carbs_g   || 230;
  const fats    = plan.fats_g    || 65;
  const kcal    = (protein * 4) + (carbs * 4) + (fats * 9);

  setTimeout(() => {
    createMacrosChart('dashMacrosChart', protein, carbs, fats);
  }, 100);

  document.getElementById('dash-macro-summary').innerHTML = `
    <div class="metric-row"><span class="metric-label">Proteínas</span><span class="metric-value text-success">${protein}g</span></div>
    <div class="metric-row"><span class="metric-label">Carbohidratos</span><span class="metric-value text-gold">${carbs}g</span></div>
    <div class="metric-row"><span class="metric-label">Grasas</span><span class="metric-value text-error">${fats}g</span></div>
    <div class="metric-row"><span class="metric-label">Total kcal</span><span class="metric-value">${kcal} kcal</span></div>
    <div class="metric-row"><span class="metric-label">Agua</span><span class="metric-value">2.5 - 3 L</span></div>`;

  const meals = plan.meals || getDashMockMeals();
  document.getElementById('dash-meals-grid').innerHTML = meals.map(m => `
    <div class="meal-card">
      <div class="meal-type">${m.type}</div>
      <div class="meal-name">${m.name}</div>
      ${(m.items || []).map(i => `<div class="meal-item"><span class="meal-food">${i.food}</span><span class="meal-amount">${i.amount}</span></div>`).join('')}
      <div class="meal-cals">🔥 ${m.calories || '—'} kcal</div>
    </div>`).join('');
}

function getDashMockMeals() {
  return [
    { type:'🌅 Desayuno',     name:'Desayuno energizante',  calories:520, items:[{food:'Avena',amount:'80g'},{food:'Claras de huevo',amount:'6 piezas'},{food:'Plátano',amount:'1 mediano'}] },
    { type:'🍎 Colación',     name:'Snack proteico',         calories:280, items:[{food:'Yogur griego',amount:'200g'},{food:'Arándanos',amount:'100g'}] },
    { type:'🥩 Comida',       name:'Comida balanceada',      calories:650, items:[{food:'Pechuga de pollo',amount:'200g'},{food:'Arroz integral',amount:'150g'},{food:'Brócoli',amount:'200g'}] },
    { type:'🌙 Cena',         name:'Cena proteica',          calories:480, items:[{food:'Salmón',amount:'180g'},{food:'Espárragos',amount:'200g'},{food:'Camote',amount:'120g'}] },
  ];
}

// ─── PROGRESS SECTION ────────────────────────────────────
function renderProgressSection() {
  // Table
  const rows = clientData.progress || [];
  const tbody = document.getElementById('progress-tbody');

  if (rows.length === 0) {
    tbody.innerHTML = `<tr><td colspan="7" style="text-align:center;padding:2rem;color:var(--color-text-muted)">Sin registros aún. Añade tu primer medición arriba.</td></tr>`;
    return;
  }

  tbody.innerHTML = [...rows].reverse().map(r => `
    <tr>
      <td>${formatDateES(r.date || r.created_at)}</td>
      <td class="td-highlight">${r.weight ? r.weight + ' kg' : '—'}</td>
      <td>${r.body_fat ? r.body_fat + '%' : '—'}</td>
      <td>${r.muscle_mass ? r.muscle_mass + ' kg' : '—'}</td>
      <td>${r.waist ? r.waist + ' cm' : '—'}</td>
      <td>${r.hip ? r.hip + ' cm' : '—'}</td>
      <td>${r.notes || '—'}</td>
    </tr>`).join('');

  renderProgressChart();
}

function renderProgressChart() {
  const rows = clientData.progress || [];
  if (rows.length < 2) return;
  const labels  = rows.map(r => formatDateES(r.date || r.created_at).slice(0, 6));
  const weights = rows.map(r => r.weight);
  createLineChart('progressWeightChart', labels, [{ label: 'Peso (kg)', data: weights }]);
}

// Add progress form
document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('progress-form');
  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = document.getElementById('prog-submit-btn');
    const alertEl = document.getElementById('prog-alert');
    alertEl.style.display = 'none';

    const weight = parseFloat(document.getElementById('prog-weight').value);
    if (!weight) { alertEl.textContent = 'El peso es requerido.'; alertEl.className = 'alert alert-error'; alertEl.style.display = 'flex'; return; }

    setButtonLoading(btn, true);
    try {
      const payload = {
        weight,
        body_fat:    parseFloat(document.getElementById('prog-fat').value)    || null,
        muscle_mass: parseFloat(document.getElementById('prog-muscle').value)  || null,
        waist:       parseFloat(document.getElementById('prog-waist').value)   || null,
        hip:         parseFloat(document.getElementById('prog-hip').value)     || null,
        notes:       document.getElementById('prog-notes').value.trim() || null,
      };
      const result = await api.addProgress(payload);
      clientData.progress.push(result);
      form.reset();
      renderProgressSection();
      renderHomeStats();
      showToast('Registro guardado exitosamente ✓', 'success');
    } catch (err) {
      alertEl.textContent = err.message || 'Error al guardar el registro.';
      alertEl.className = 'alert alert-error';
      alertEl.style.display = 'flex';
    } finally {
      setButtonLoading(btn, false, 'Guardar registro');
    }
  });
});

// ─── COACH SECTION ────────────────────────────────────────
function renderCoachSection() {
  const coach = clientData.coach;
  const container = document.getElementById('coach-card-container');

  if (!coach) {
    container.innerHTML = `
      <div class="card">
        <div class="card-body">
          <div class="empty-state">
            <div class="empty-state-icon">👨‍🏫</div>
            <div class="empty-state-title">Coach no asignado aún</div>
            <div class="empty-state-desc">Un administrador te asignará un coach pronto. Mientras tanto, puedes agendar una cita.</div>
            <a href="appointments.html" class="btn btn-primary mt-3">Agendar cita</a>
          </div>
        </div>
      </div>`;
    return;
  }

  container.innerHTML = `
    <div class="coach-card">
      <div class="coach-avatar-placeholder">${getUserInitials(coach.full_name || 'Coach')}</div>
      <div class="coach-name">${coach.full_name || 'Coach'}</div>
      <div class="coach-title">Entrenador Certificado</div>
      <div class="coach-specialties">
        ${(coach.specialties || ['Fuerza','Nutrición']).map(s => `<span class="specialty-chip">${s}</span>`).join('')}
      </div>
      <div class="rating-stars mb-2">${'★'.repeat(5)}</div>
      <div class="metric-row"><span class="metric-label">📧 Email</span><span class="metric-value" style="font-size:.82rem">${coach.email || '—'}</span></div>
      <div class="metric-row"><span class="metric-label">📱 Teléfono</span><span class="metric-value" style="font-size:.82rem">${coach.phone || '—'}</span></div>
      <a href="appointments.html" class="btn btn-primary btn-full mt-3">📅 Agendar evaluación</a>
    </div>`;
}

// ─── APPOINTMENTS SECTION ────────────────────────────────
function renderAppointmentsSection() {
  const appts = clientData.appointments || [];
  const container = document.getElementById('appointments-list');

  if (appts.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <div class="empty-state-icon">📅</div>
        <div class="empty-state-title">Sin citas programadas</div>
        <div class="empty-state-desc">Agenda tu primera visita con tu coach para seguimiento personalizado.</div>
        <a href="appointments.html" class="btn btn-primary mt-3">Agendar primera cita</a>
      </div>`;
    return;
  }

  container.innerHTML = appts.map(a => {
    const d = new Date(a.date);
    return `
      <div class="appointment-card mb-2">
        <div class="appt-date-box">
          <span class="appt-date-day">${d.getDate()}</span>
          <span class="appt-date-mon">${['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic'][d.getMonth()]}</span>
        </div>
        <div class="appt-info">
          <div class="appt-coach">Coach: ${a.coach_name || '—'}</div>
          <div class="appt-time">${formatTime(a.time)} · ${statusBadge(a.status)}</div>
          ${a.notes ? `<div style="font-size:.78rem;color:var(--color-text-faint);margin-top:.2rem">${a.notes}</div>` : ''}
        </div>
        ${(a.status === 'pending' || a.status === 'confirmed') ? `
          <button class="btn btn-danger btn-sm" onclick="cancelAppt('${a.id}',this)">Cancelar</button>` : ''}
      </div>`;
  }).join('');
}

async function cancelAppt(id, btn) {
  if (!confirm('¿Cancelar esta cita?')) return;
  setButtonLoading(btn, true);
  try {
    await api.cancelAppointment(id);
    const appt = clientData.appointments.find(a => a.id == id);
    if (appt) appt.status = 'cancelled';
    renderAppointmentsSection();
    renderNextAppt();
    updateApptBadge();
    showToast('Cita cancelada.', 'warning');
  } catch (err) {
    showToast(err.message || 'Error al cancelar la cita.', 'error');
    setButtonLoading(btn, false, 'Cancelar');
  }
}

function updateApptBadge() {
  const count = (clientData.appointments || [])
    .filter(a => a.status === 'pending' || a.status === 'confirmed').length;
  const badge = document.getElementById('appt-badge');
  if (!badge) return;
  badge.textContent = count;
  badge.style.display = count > 0 ? 'inline-flex' : 'none';
}

// ─── Sidebar toggle ───────────────────────────────────────
function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
  document.getElementById('sidebar-overlay').classList.toggle('active');
}

function closeSidebar() {
  document.getElementById('sidebar').classList.remove('open');
  document.getElementById('sidebar-overlay').classList.remove('active');
}

// Expose globals
window.showSection       = showSection;
window.showRoutineWeek   = showRoutineWeek;
window.cancelAppt        = cancelAppt;
window.toggleSidebar     = toggleSidebar;
window.closeSidebar      = closeSidebar;

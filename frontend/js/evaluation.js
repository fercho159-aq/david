/* =============================================
   FITPRO - EVALUATION JS
   evaluation.js — Load & render evaluation
   ============================================= */

let evalData = null;
let routineData = null;
let mealData = null;
let currentWeek = 1;

// ─── Init ────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', async () => {
  requireAuth();
  await loadEvaluation();
});

// ─── Load data ───────────────────────────────────────────
async function loadEvaluation() {
  const session = getSession();

  try {
    // Load all in parallel
    [evalData, routineData, mealData] = await Promise.all([
      api.getMyEvaluation().catch(() => null),
      api.getMyRoutine().catch(() => null),
      api.getMyMealPlan().catch(() => null),
    ]);

    // Hero
    document.getElementById('eval-hero-title').textContent =
      `Evaluación de ${session.fullName}`;
    document.getElementById('eval-hero-sub').textContent =
      evalData?.diagnosis?.slice(0, 90) + '...' || 'Análisis personalizado con IA';
    document.getElementById('eval-hero-date').textContent =
      evalData?.created_at
        ? `Generada el ${formatDateES(evalData.created_at)}`
        : `Generada el ${formatDateES(new Date().toISOString())}`;

    // Hide loader, show content
    document.getElementById('page-loader').style.display = 'none';
    document.getElementById('eval-sections').style.display = 'block';

    renderMainMetrics();
    renderDiagnosis();
    renderBodyComp();
    renderStrategy();
    renderRoutine();
    renderMealPlan();
    renderSupplements();

  } catch (err) {
    document.getElementById('page-loader').innerHTML = `
      <div class="empty-state">
        <div class="empty-state-icon">⚠️</div>
        <div class="empty-state-title">No se pudo cargar tu evaluación</div>
        <div class="empty-state-desc">${err.message}</div>
        <button class="btn btn-primary mt-3" onclick="loadEvaluation()">Reintentar</button>
      </div>`;
  }
}

// ─── Main Metrics ────────────────────────────────────────
function renderMainMetrics() {
  const d = evalData || {};
  const metrics = [
    { icon: '⚖️', value: d.bmi?.toFixed(1) || '—', label: 'IMC',              sub: bmiLabel(d.bmi) },
    { icon: '🎯', value: d.recommended_weight ? `${d.recommended_weight} kg` : '—', label: 'Peso Recomendado', sub: 'rango saludable' },
    { icon: '🔥', value: d.daily_calories ? `${d.daily_calories} kcal` : '—', label: 'Calorías Diarias',   sub: 'estimado TDEE' },
    { icon: '💪', value: d.muscle_level || '—', label: 'Nivel Muscular', sub: 'clasificación actual' },
  ];

  const grid = document.getElementById('main-metrics-grid');
  grid.innerHTML = metrics.map(m => `
    <div class="stat-card">
      <div class="stat-icon">${m.icon}</div>
      <div class="stat-content">
        <div class="stat-number">${m.value}</div>
        <div class="stat-label">${m.label}</div>
        <div style="font-size:.75rem;color:var(--color-text-faint);margin-top:.2rem">${m.sub}</div>
      </div>
    </div>
  `).join('');
}

function bmiLabel(bmi) {
  if (!bmi) return '—';
  if (bmi < 18.5) return 'Bajo peso';
  if (bmi < 25)   return 'Peso normal';
  if (bmi < 30)   return 'Sobrepeso';
  return 'Obesidad';
}

// ─── Diagnosis ────────────────────────────────────────────
function renderDiagnosis() {
  const text = evalData?.diagnosis ||
    'Tu evaluación corporal está siendo procesada por nuestro sistema de IA. Los datos recopilados indican un perfil saludable con áreas de mejora identificadas. Se recomienda seguir el plan de entrenamiento y alimentación personalizado para alcanzar tus objetivos en el tiempo estimado.';
  document.getElementById('diagnosis-text').textContent = text;
}

// ─── Body Composition ─────────────────────────────────────
function renderBodyComp() {
  const d = evalData || {};

  // Radar chart — normalize values to 0-100 scale
  const radarLabels = ['% Grasa', 'Músculo', 'Visceral', 'IMC', 'Hidratación'];
  const radarData = [
    normalizePercent(d.body_fat, 0, 40),
    normalizePercent(d.muscle_mass, 20, 80),
    normalizePercent(12 - (d.visceral_fat || 5), 0, 12),  // inverted (lower is better)
    normalizePercent(25 - Math.abs((d.bmi || 22) - 22), 0, 10),
    65, // placeholder hydration
  ];

  setTimeout(() => {
    createRadarChart('radarChart', radarLabels, radarData, 'Tu composición');
  }, 100);

  // Metrics table
  const rows = [
    ['Peso actual',          d.weight ? `${d.weight} kg`        : '—'],
    ['Estatura',             d.height ? `${d.height} cm`        : '—'],
    ['% Grasa corporal',     d.body_fat ? `${d.body_fat}%`      : '—'],
    ['Grasa visceral',       d.visceral_fat ? `${d.visceral_fat}/12` : '—'],
    ['Masa muscular',        d.muscle_mass ? `${d.muscle_mass} kg` : '—'],
    ['Cintura',              d.waist ? `${d.waist} cm`          : '—'],
    ['Cadera',               d.hip ? `${d.hip} cm`              : '—'],
    ['IMC',                  d.bmi ? d.bmi.toFixed(1)           : '—'],
  ];

  document.getElementById('metrics-table').innerHTML = rows.map(([label, value]) => `
    <div class="metric-row">
      <span class="metric-label">${label}</span>
      <span class="metric-value">${value}</span>
    </div>
  `).join('');
}

function normalizePercent(val, min, max) {
  if (val === undefined || val === null) return 50;
  return Math.min(100, Math.max(0, ((val - min) / (max - min)) * 100));
}

// ─── Strategy ────────────────────────────────────────────
function renderStrategy() {
  const d = evalData || {};
  const cards = [
    {
      icon: '📍',
      title: 'Situación Actual',
      value: d.current_situation || `IMC ${d.bmi?.toFixed(1) || 'N/A'}`,
      desc: `Grasa: ${d.body_fat || '—'}% | Músculo: ${d.muscle_mass || '—'} kg`,
    },
    {
      icon: '🏆',
      title: 'Objetivo Recomendado',
      value: d.recommended_goal || 'Reducción grasa + Ganancia muscular',
      desc: 'Según tu perfil y objetivos declarados',
    },
    {
      icon: '⏱️',
      title: 'Tiempo Estimado',
      value: d.estimated_time || '3-4 meses',
      desc: 'Con constancia y seguimiento del plan',
    },
  ];

  document.getElementById('strategy-grid').innerHTML = cards.map(c => `
    <div class="strategy-card">
      <div class="strategy-icon">${c.icon}</div>
      <div class="strategy-title">${c.title}</div>
      <div class="strategy-value">${c.value}</div>
      <div class="strategy-desc">${c.desc}</div>
    </div>
  `).join('');
}

// ─── Routine ──────────────────────────────────────────────
function renderRoutine() {
  const weeks = routineData?.weeks || getMockWeeks();
  const container = document.getElementById('routine-weeks');

  container.innerHTML = weeks.map((week, wi) => `
    <div class="tab-content ${wi === 0 ? 'active' : ''}" id="week-${wi + 1}">
      ${week.days.map(day => renderDayCard(day)).join('')}
      ${week.days.length === 0 ? '<div class="empty-state"><div class="empty-state-icon">📅</div><div class="empty-state-title">No hay días programados esta semana</div></div>' : ''}
    </div>
  `).join('');
}

function renderDayCard(day) {
  const exercises = day.exercises || [];
  if (exercises.length === 0) {
    return `<div class="day-card">
      <div class="day-card-header"><span class="day-card-name">${day.day_name || day.name || 'Descanso'}</span><span class="day-card-muscle">Recuperación activa</span></div>
      <div style="padding:1rem 1.25rem;font-size:.85rem;color:var(--color-text-muted)">Día de descanso — hidratación y movilidad suave.</div>
    </div>`;
  }
  return `
    <div class="day-card">
      <div class="day-card-header">
        <span class="day-card-name">${day.day_name || day.name}</span>
        <span class="day-card-muscle">${day.muscle_group || ''}</span>
      </div>
      <div style="overflow-x:auto">
        <table class="table-dark">
          <thead>
            <tr>
              <th>Ejercicio</th>
              <th>Series</th>
              <th>Reps</th>
              <th>Descanso</th>
              <th>Músculo</th>
            </tr>
          </thead>
          <tbody>
            ${exercises.map(ex => `
              <tr>
                <td class="td-highlight">${ex.name}</td>
                <td>${ex.sets}</td>
                <td>${ex.reps}</td>
                <td>${ex.rest || '60s'}</td>
                <td><span class="specialty-chip">${ex.muscle || '—'}</span></td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    </div>`;
}

function showWeek(weekNum, btn) {
  currentWeek = weekNum;
  document.querySelectorAll('#routine-weeks .tab-content').forEach(el => el.classList.remove('active'));
  const target = document.getElementById(`week-${weekNum}`);
  if (target) target.classList.add('active');

  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');
}

// ─── Meal Plan ────────────────────────────────────────────
function renderMealPlan() {
  const plan = mealData || getMockMealPlan();

  // Macros chart
  const protein = plan.protein_g || 180;
  const carbs   = plan.carbs_g   || 250;
  const fats    = plan.fats_g    || 70;
  setTimeout(() => {
    createMacrosChart('macrosChart', protein, carbs, fats);
  }, 150);

  // Macro summary
  const totalCal = (protein * 4) + (carbs * 4) + (fats * 9);
  document.getElementById('macro-summary').innerHTML = `
    <div class="macro-chips">
      <div class="macro-chip protein">
        <div class="macro-chip-val">${protein}g</div>
        <div class="macro-chip-label">Proteínas</div>
      </div>
      <div class="macro-chip carbs">
        <div class="macro-chip-val">${carbs}g</div>
        <div class="macro-chip-label">Carbohidratos</div>
      </div>
      <div class="macro-chip fats">
        <div class="macro-chip-val">${fats}g</div>
        <div class="macro-chip-label">Grasas</div>
      </div>
    </div>
    <div class="metric-row"><span class="metric-label">Calorías totales</span><span class="metric-value">${totalCal} kcal</span></div>
    <div class="metric-row"><span class="metric-label">Comidas al día</span><span class="metric-value">4 tiempos</span></div>
    <div class="metric-row"><span class="metric-label">Hidratación</span><span class="metric-value">2.5 - 3 L agua</span></div>
    <div class="metric-row"><span class="metric-label">Estrategia</span><span class="metric-value">${plan.strategy || 'Déficit calórico moderado'}</span></div>
  `;

  // Meals
  const meals = plan.meals || getMockMeals();
  document.getElementById('meals-grid').innerHTML = meals.map(m => `
    <div class="meal-card">
      <div class="meal-type">${m.type}</div>
      <div class="meal-name">${m.name}</div>
      ${(m.items || []).map(item => `
        <div class="meal-item">
          <span class="meal-food">${item.food}</span>
          <span class="meal-amount">${item.amount}</span>
        </div>
      `).join('')}
      <div class="meal-cals">🔥 ${m.calories || '—'} kcal</div>
    </div>
  `).join('');
}

// ─── Supplements ─────────────────────────────────────────
function renderSupplements() {
  const supps = evalData?.supplements || getMockSupplements();
  document.getElementById('supplements-grid').innerHTML = supps.map(s => `
    <div class="supp-card">
      <div class="supp-icon">${s.icon || '💊'}</div>
      <div>
        <div class="supp-name">${s.name}</div>
        <div class="supp-dose">${s.dose}</div>
        <div class="supp-desc">${s.description}</div>
      </div>
    </div>
  `).join('');
}

// ─── Mock data fallbacks ──────────────────────────────────
function getMockWeeks() {
  const days = [
    { day_name: 'Lunes',     muscle_group: 'Pecho + Tríceps', exercises: [
      { name: 'Press plano con barra', sets: 4, reps: '8-10', rest: '90s', muscle: 'Pecho' },
      { name: 'Press inclinado mancuernas', sets: 3, reps: '10-12', rest: '75s', muscle: 'Pecho sup.' },
      { name: 'Aperturas polea alta', sets: 3, reps: '12-15', rest: '60s', muscle: 'Pecho' },
      { name: 'Fondos paralelas', sets: 3, reps: '10-12', rest: '75s', muscle: 'Tríceps' },
      { name: 'Jalón tríceps cuerda', sets: 3, reps: '12-15', rest: '60s', muscle: 'Tríceps' },
    ]},
    { day_name: 'Martes',    muscle_group: 'Espalda + Bíceps', exercises: [
      { name: 'Jalón al pecho', sets: 4, reps: '8-10', rest: '90s', muscle: 'Dorsal' },
      { name: 'Remo con barra', sets: 3, reps: '8-10', rest: '90s', muscle: 'Espalda media' },
      { name: 'Remo con mancuerna', sets: 3, reps: '10-12', rest: '75s', muscle: 'Dorsal' },
      { name: 'Curl bíceps barra', sets: 3, reps: '10-12', rest: '60s', muscle: 'Bíceps' },
      { name: 'Curl martillo', sets: 3, reps: '12-15', rest: '60s', muscle: 'Braquial' },
    ]},
    { day_name: 'Miércoles', muscle_group: 'Descanso activo', exercises: [] },
    { day_name: 'Jueves',    muscle_group: 'Hombros + Trapecio', exercises: [
      { name: 'Press militar', sets: 4, reps: '8-10', rest: '90s', muscle: 'Deltoides' },
      { name: 'Elevaciones laterales', sets: 4, reps: '12-15', rest: '60s', muscle: 'Deltoides lat.' },
      { name: 'Elevaciones frontales', sets: 3, reps: '12-15', rest: '60s', muscle: 'Deltoides ant.' },
      { name: 'Face pulls', sets: 3, reps: '15-20', rest: '60s', muscle: 'Deltoides post.' },
      { name: 'Encogimientos', sets: 3, reps: '15-20', rest: '60s', muscle: 'Trapecio' },
    ]},
    { day_name: 'Viernes',   muscle_group: 'Pierna completa', exercises: [
      { name: 'Sentadilla libre', sets: 4, reps: '6-8',  rest: '120s', muscle: 'Cuádriceps' },
      { name: 'Prensa de pierna', sets: 3, reps: '10-12', rest: '90s', muscle: 'Pierna general' },
      { name: 'Peso muerto rumano', sets: 3, reps: '10-12', rest: '90s', muscle: 'Isquiotibiales' },
      { name: 'Extensión cuádriceps', sets: 3, reps: '12-15', rest: '60s', muscle: 'Cuádriceps' },
      { name: 'Curl femoral', sets: 3, reps: '12-15', rest: '60s', muscle: 'Isquiotibiales' },
      { name: 'Elevación talones', sets: 4, reps: '15-20', rest: '45s', muscle: 'Gemelos' },
    ]},
    { day_name: 'Sábado',    muscle_group: 'Cardio + Core', exercises: [
      { name: 'HIIT en caminadora', sets: 1, reps: '20 min', rest: '—', muscle: 'Cardio' },
      { name: 'Plancha', sets: 4, reps: '45 seg', rest: '30s', muscle: 'Core' },
      { name: 'Crunch abdominal', sets: 3, reps: '20', rest: '45s', muscle: 'Abdomen' },
      { name: 'Elevación de piernas', sets: 3, reps: '15', rest: '45s', muscle: 'Abdomen bajo' },
    ]},
    { day_name: 'Domingo',   muscle_group: 'Descanso', exercises: [] },
  ];
  return [1,2,3,4].map(w => ({
    week: w,
    days: days.map(d => ({
      ...d,
      exercises: d.exercises.map(ex => ({
        ...ex,
        sets: ex.sets + (w > 2 ? 1 : 0),
      })),
    })),
  }));
}

function getMockMealPlan() {
  return {
    protein_g: 190, carbs_g: 230, fats_g: 65,
    strategy: 'Déficit calórico moderado',
    meals: getMockMeals(),
  };
}

function getMockMeals() {
  return [
    {
      type: '🌅 Desayuno',
      name: 'Desayuno energizante',
      calories: 520,
      items: [
        { food: 'Avena integral',            amount: '80g' },
        { food: 'Claras de huevo',           amount: '6 piezas' },
        { food: 'Huevo entero',              amount: '1 pieza' },
        { food: 'Plátano',                   amount: '1 mediano' },
        { food: 'Mantequilla de maní (sin sal)', amount: '1 cdta' },
      ],
    },
    {
      type: '🍎 Colación mañana',
      name: 'Snack proteico',
      calories: 280,
      items: [
        { food: 'Yogur griego natural',      amount: '200g' },
        { food: 'Arándanos',                 amount: '100g' },
        { food: 'Nueces mixtas',             amount: '30g' },
      ],
    },
    {
      type: '🥩 Comida principal',
      name: 'Comida balanceada',
      calories: 650,
      items: [
        { food: 'Pechuga de pollo',          amount: '200g' },
        { food: 'Arroz integral cocido',     amount: '150g' },
        { food: 'Brócoli al vapor',          amount: '200g' },
        { food: 'Aceite de oliva extra virgen', amount: '1 cdta' },
      ],
    },
    {
      type: '🌙 Cena',
      name: 'Cena ligera y proteica',
      calories: 480,
      items: [
        { food: 'Salmón al horno',           amount: '180g' },
        { food: 'Espárragos',                amount: '200g' },
        { food: 'Camote cocido',             amount: '120g' },
        { food: 'Ensalada mixta',            amount: '150g' },
      ],
    },
  ];
}

function getMockSupplements() {
  return [
    { icon: '🥛', name: 'Proteína Whey',    dose: '30g post-entrenamiento', description: 'Para maximizar la síntesis proteica muscular y mejorar la recuperación.' },
    { icon: '⚡', name: 'Creatina monohidrato', dose: '5g diarios',        description: 'Mejora la fuerza, potencia y rendimiento en ejercicio de alta intensidad.' },
    { icon: '💊', name: 'Omega-3',           dose: '2g con comidas',        description: 'Antiinflamatorio, mejora la salud cardiovascular y la recuperación muscular.' },
    { icon: '🌟', name: 'Vitamina D3 + K2',  dose: '2000 UI/día',          description: 'Crucial para la salud ósea, función hormonal y sistema inmune.' },
    { icon: '🧂', name: 'Magnesio glicinato', dose: '300mg antes de dormir', description: 'Mejora la calidad del sueño, la recuperación y reduce calambres musculares.' },
    { icon: '🔋', name: 'Pre-entreno (cafeína)', dose: '200mg 30 min antes', description: 'Aumenta enfoque, energía y rendimiento durante el entrenamiento.' },
  ];
}

// Expose globally
window.showWeek = showWeek;

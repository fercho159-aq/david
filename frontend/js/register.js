/* =============================================
   FITPRO - REGISTER JS
   register.js — Multi-step form logic
   ============================================= */

let currentStep = 1;
const TOTAL_STEPS = 4;
const selectedObjectives = new Set();

// ─── Step navigation ────────────────────────────────────
function goToStep(step) {
  // Hide all panels
  document.querySelectorAll('.step-panel').forEach(p => p.classList.remove('active'));
  // Show target
  const target = document.getElementById(`step-${step}`);
  if (target) target.classList.add('active');

  // Update indicator
  document.querySelectorAll('.step-item').forEach(item => {
    const s = parseInt(item.dataset.step);
    item.classList.remove('active', 'completed');
    if (s === step)  item.classList.add('active');
    if (s < step)    item.classList.add('completed');
  });

  // Update connectors
  for (let i = 1; i <= TOTAL_STEPS - 1; i++) {
    const conn = document.getElementById(`conn-${i}`);
    if (conn) conn.classList.toggle('completed', i < step);
  }

  // Scroll to top of box
  const box = document.querySelector('.register-box');
  if (box) box.scrollIntoView({ behavior: 'smooth', block: 'start' });

  currentStep = step;
  hideAlert();
}

function nextStep(from) {
  if (!validateStep(from)) return;
  goToStep(from + 1);
}

function prevStep(from) {
  goToStep(from - 1);
}

// ─── Validation per step ─────────────────────────────────
function validateStep(step) {
  hideAlert();

  switch (step) {
    case 1: return validateStep1();
    case 2: return validateStep2();
    case 3: return validateStep3();
    case 4: return validateStep4();
    default: return true;
  }
}

function validateStep1() {
  const fullName = val('fullName');
  const age      = parseFloat(val('age'));
  const email    = val('email1');
  const gender   = document.querySelector('input[name="gender"]:checked');
  const pass1    = val('pass1');
  const pass2    = val('pass2');

  if (!fullName) return showAlert('El nombre completo es requerido.');
  if (!age || age < 14 || age > 80) return showAlert('Ingresa una edad válida (14-80 años).');
  if (!gender) return showAlert('Selecciona tu sexo.');
  if (!email || !/\S+@\S+\.\S+/.test(email)) return showAlert('Ingresa un correo electrónico válido.');
  if (!pass1 || pass1.length < 8) return showAlert('La contraseña debe tener al menos 8 caracteres.');
  if (pass1 !== pass2) return showAlert('Las contraseñas no coinciden.');
  return true;
}

function validateStep2() {
  const weight   = parseFloat(val('weight'));
  const height   = parseFloat(val('height'));
  const activity = val('activityLevel');

  if (!weight || weight < 30) return showAlert('Ingresa un peso válido (mayor a 30 kg).');
  if (!height || height < 100) return showAlert('Ingresa una estatura válida (mayor a 100 cm).');
  if (!activity) return showAlert('Selecciona tu nivel de actividad.');
  return true;
}

function validateStep3() {
  const exp  = document.querySelector('input[name="experience"]:checked');
  const days = document.querySelector('input[name="days"]:checked');
  const equip = document.querySelector('input[name="equipment"]:checked');

  if (!exp)   return showAlert('Selecciona tu nivel de experiencia.');
  if (!days)  return showAlert('Selecciona cuántos días entrenas por semana.');
  if (!equip) return showAlert('Selecciona el equipo disponible.');
  return true;
}

function validateStep4() {
  if (selectedObjectives.size === 0) return showAlert('Selecciona al menos un objetivo.');
  return true;
}

// ─── Objective card toggle ───────────────────────────────
function initObjectiveCards() {
  document.querySelectorAll('.objective-card').forEach(card => {
    card.addEventListener('click', () => {
      const value = card.dataset.value;
      if (selectedObjectives.has(value)) {
        selectedObjectives.delete(value);
        card.classList.remove('selected');
      } else {
        selectedObjectives.add(value);
        card.classList.add('selected');
      }
    });
  });
}

// ─── Collect all form data ───────────────────────────────
function collectFormData() {
  return {
    full_name:     val('fullName'),
    age:           parseInt(val('age')),
    gender:        document.querySelector('input[name="gender"]:checked')?.value,
    email:         val('email1'),
    phone:         val('phone') || null,
    city:          val('city') || null,
    password:      val('pass1'),
    weight:        parseFloat(val('weight')),
    height:        parseFloat(val('height')),
    body_fat:      parseFloat(val('bodyFat')) || null,
    visceral_fat:  parseInt(val('visceralFat')) || null,
    muscle_mass:   parseFloat(val('muscleMass')) || null,
    waist:         parseFloat(val('waist')) || null,
    hip:           parseFloat(val('hip')) || null,
    activity_level: val('activityLevel'),
    experience:    document.querySelector('input[name="experience"]:checked')?.value,
    training_days: parseInt(document.querySelector('input[name="days"]:checked')?.value),
    equipment:     document.querySelector('input[name="equipment"]:checked')?.value,
    objectives:    Array.from(selectedObjectives),
  };
}

// ─── Submit registration ─────────────────────────────────
async function submitRegistration() {
  if (!validateStep4()) return;

  const btn = document.getElementById('submit-btn');
  setButtonLoading(btn, true);
  hideAlert();

  const data = collectFormData();

  try {
    const result = await api.post('/auth/register', data);
    saveSession(result.access_token, result.role, result.user_id, result.full_name);
    showToast('¡Perfil creado! Generando tu evaluación...', 'success', 2000);
    setTimeout(() => {
      window.location.href = 'evaluation.html';
    }, 1200);
  } catch (err) {
    setButtonLoading(btn, false, '🚀 Crear mi perfil y obtener evaluación');
    showAlert(err.message || 'Ocurrió un error al crear tu perfil. Intenta de nuevo.');
    goToStep(currentStep); // stay on step 4
  }
}

// ─── Helpers ─────────────────────────────────────────────
function val(id) {
  const el = document.getElementById(id);
  return el ? el.value.trim() : '';
}

function showAlert(msg) {
  const al = document.getElementById('reg-alert');
  if (al) {
    al.textContent = msg;
    al.style.display = 'flex';
    al.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }
  return false;
}

function hideAlert() {
  const al = document.getElementById('reg-alert');
  if (al) al.style.display = 'none';
}

// ─── Init ────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  initObjectiveCards();
  goToStep(1);
});

// Expose for inline onclick
window.nextStep  = nextStep;
window.prevStep  = prevStep;
window.submitRegistration = submitRegistration;

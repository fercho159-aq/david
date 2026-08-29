document.addEventListener('DOMContentLoaded', () => {
  const session = getSession();
  if (!session || session.role !== 'admin') {
    window.location.href = 'index.html';
    return;
  }
  
  loadDashboardData();
});

// Sidebar & Sections Logic
function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('active');
  document.getElementById('sidebar-overlay').classList.toggle('active');
}

function closeSidebar() {
  document.getElementById('sidebar').classList.remove('active');
  document.getElementById('sidebar-overlay').classList.remove('active');
}

function showSection(id, element) {
  document.querySelectorAll('.section-panel').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(i => i.classList.remove('active'));
  
  document.getElementById('section-' + id).classList.add('active');
  if (element) {
    element.classList.add('active');
  } else {
    const nav = document.getElementById('nav-' + id);
    if(nav) nav.classList.add('active');
  }
  closeSidebar();
  
  const titleMap = {
    'inicio': 'Panel General',
    'usuarios': 'Gestión de Usuarios',
    'coaches': 'Coaches Registrados',
    'citas': 'Historial de Citas'
  };
  document.getElementById('top-bar-title').textContent = titleMap[id] || 'Admin';
}

// Data loading
let coachesList = [];

async function loadDashboardData() {
  try {
    const statsRes = await apiCall('/admin/stats');
    if (statsRes) {
      document.getElementById('stat-users').textContent = statsRes.users.total;
      document.getElementById('stat-active-users').textContent = statsRes.users.active;
      document.getElementById('stat-coaches').textContent = statsRes.coaches.total;
      document.getElementById('stat-appointments').textContent = statsRes.appointments.total;
    }

    const coachesRes = await apiCall('/admin/coaches');
    if (coachesRes) {
      coachesList = coachesRes;
      renderCoaches(coachesRes);
      populateCoachSelect(coachesRes);
    }

    const usersRes = await apiCall('/admin/users');
    if (usersRes) {
      renderUsers(usersRes);
    }

    const apptsRes = await apiCall('/admin/appointments');
    if (apptsRes) {
      renderAppointments(apptsRes);
    }
  } catch (error) {
    console.error('Error loading dashboard data:', error);
  }
}

function renderUsers(users) {
  const tbody = document.getElementById('users-tbody');
  tbody.innerHTML = '';
  
  users.filter(u => u.role === 'client').forEach(u => {
    const tr = document.createElement('tr');
    
    const statusLabel = u.is_active 
      ? `<span class="specialty-chip" style="color:var(--color-success); border-color:var(--color-success)">Activo</span>`
      : `<span class="specialty-chip" style="color:var(--color-error); border-color:var(--color-error)">Inactivo</span>`;
      
    const coachLabel = u.coach_name ? u.coach_name : `<span style="color:var(--color-text-muted)">Sin asignar</span>`;
    
    tr.innerHTML = `
      <td>${u.full_name}</td>
      <td>${u.email}</td>
      <td>${statusLabel}</td>
      <td>${coachLabel}</td>
      <td>
        <div style="display:flex; gap:0.5rem">
          <button class="btn btn-outline" style="padding:0.25rem 0.5rem; font-size:0.75rem" onclick="openAssignModal(${u.id})">Asignar Coach</button>
          <button class="btn btn-outline" style="padding:0.25rem 0.5rem; font-size:0.75rem" onclick="toggleUserStatus(${u.id})">${u.is_active ? 'Desactivar' : 'Activar'}</button>
        </div>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

function renderCoaches(coaches) {
  const tbody = document.getElementById('coaches-tbody');
  tbody.innerHTML = '';
  
  coaches.forEach(c => {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td>${c.full_name || 'Coach'}</td>
      <td>${c.email || '—'}</td>
      <td>${c.specialties ? c.specialties.substring(0, 30) + '...' : '—'}</td>
      <td>${c.client_count} clientes</td>
    `;
    tbody.appendChild(tr);
  });
}

function renderAppointments(appointments) {
  const tbody = document.getElementById('admin-appointments-tbody');
  tbody.innerHTML = '';
  
  appointments.forEach(a => {
    const tr = document.createElement('tr');
    
    let statusClass = 'pending';
    let statusText = 'Pendiente';
    if(a.status === 'confirmed') { statusClass = 'confirmed'; statusText = 'Confirmada'; }
    if(a.status === 'done') { statusClass = 'done'; statusText = 'Realizada'; }
    if(a.status === 'cancelled') { statusClass = 'cancelled'; statusText = 'Cancelada'; }
    
    tr.innerHTML = `
      <td>${new Date(a.appointment_date).toLocaleDateString()}</td>
      <td>${a.time_slot}</td>
      <td>${a.client_name || '—'}</td>
      <td>${a.coach_name || '—'}</td>
      <td><span class="status-badge status-${statusClass}">${statusText}</span></td>
    `;
    tbody.appendChild(tr);
  });
}

// Assignment Modal
function openAssignModal(userId) {
  document.getElementById('assign-user-id').value = userId;
  document.getElementById('assign-modal').classList.add('active');
}

function closeAssignModal() {
  document.getElementById('assign-modal').classList.remove('active');
}

function populateCoachSelect(coaches) {
  const select = document.getElementById('coach-select');
  select.innerHTML = '<option value="">Selecciona un coach...</option>';
  coaches.forEach(c => {
    const opt = document.createElement('option');
    opt.value = c.id;
    opt.textContent = c.full_name;
    select.appendChild(opt);
  });
}

async function assignCoach() {
  const userId = document.getElementById('assign-user-id').value;
  const coachId = document.getElementById('coach-select').value;
  
  if (!coachId) {
    alert('Por favor selecciona un coach');
    return;
  }
  
  try {
    await apiCall('/admin/assign-coach', {
      method: 'PUT',
      body: JSON.stringify({ user_id: parseInt(userId), coach_id: parseInt(coachId) })
    });
    closeAssignModal();
    loadDashboardData();
  } catch (error) {
    console.error('Error assigning coach:', error);
    alert('Error al asignar el coach.');
  }
}

async function toggleUserStatus(userId) {
  if (confirm('¿Estás seguro de cambiar el estado de este usuario?')) {
    try {
      await apiCall(`/admin/users/${userId}/toggle-active`, {
        method: 'PUT'
      });
      loadDashboardData();
    } catch (error) {
      console.error('Error toggling status:', error);
    }
  }
}

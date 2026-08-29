auth.requireAuth();

document.addEventListener('DOMContentLoaded', () => {
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('appointmentDate').min = today;
    
    loadCoaches();
    loadMyAppointments();
});

let selectedCoachId = null;

async function loadCoaches() {
    try {
        const response = await api.get('/coaches/');
        const container = document.getElementById('coachesList');
        
        if (!response.ok) throw new Error('Error al cargar coaches');
        const coaches = await response.json();
        
        container.innerHTML = '';
        coaches.forEach(coach => {
            const card = document.createElement('div');
            card.className = 'coach-card card';
            card.innerHTML = `
                <div class="card-body text-center">
                    <div class="avatar mx-auto mb-1" style="width: 80px; height: 80px;">
                        <img src="https://ui-avatars.com/api/?name=${encodeURIComponent(coach.user.full_name)}&background=c9a84c&color=fff" alt="${coach.user.full_name}" style="width: 100%; border-radius: 50%;">
                    </div>
                    <h3 class="mb-05">${coach.user.full_name}</h3>
                    <p class="text-muted text-sm mb-1">${coach.specialties}</p>
                    <button class="btn-primary btn-sm btn-full mt-1" onclick="selectCoach(${coach.id}, '${coach.user.full_name}')">Seleccionar</button>
                </div>
            `;
            container.appendChild(card);
        });
    } catch (error) {
        document.getElementById('coachesList').innerHTML = `<p class="text-error">Error: ${error.message}</p>`;
    }
}

function selectCoach(coachId, coachName) {
    selectedCoachId = coachId;
    document.getElementById('selectedCoachName').textContent = coachName;
    document.getElementById('step2').style.display = 'block';
    
    const cards = document.querySelectorAll('.coach-card');
    cards.forEach(c => c.style.border = '1px solid rgba(255,255,255,0.05)');
    event.currentTarget.parentElement.parentElement.style.border = '1px solid var(--color-gold)';
}

document.querySelectorAll('.time-slot').forEach(btn => {
    btn.addEventListener('click', (e) => {
        document.querySelectorAll('.time-slot').forEach(b => {
            b.classList.remove('btn-primary');
            b.classList.add('btn-secondary');
        });
        e.target.classList.remove('btn-secondary');
        e.target.classList.add('btn-primary');
        document.getElementById('selectedTime').value = e.target.textContent;
        checkFormValidity();
    });
});

document.getElementById('appointmentDate').addEventListener('change', checkFormValidity);

function checkFormValidity() {
    const date = document.getElementById('appointmentDate').value;
    const time = document.getElementById('selectedTime').value;
    document.getElementById('confirmBtn').disabled = !(date && time);
}

function resetBooking() {
    selectedCoachId = null;
    document.getElementById('step2').style.display = 'none';
    document.getElementById('appointmentDate').value = '';
    document.getElementById('selectedTime').value = '';
    document.querySelectorAll('.time-slot').forEach(b => {
        b.classList.remove('btn-primary');
        b.classList.add('btn-secondary');
    });
    document.getElementById('confirmBtn').disabled = true;
    document.getElementById('bookingError').style.display = 'none';
}

async function submitAppointment() {
    const date = document.getElementById('appointmentDate').value;
    const time = document.getElementById('selectedTime').value;
    const btn = document.getElementById('confirmBtn');
    const errDiv = document.getElementById('bookingError');
    
    btn.textContent = 'Guardando...';
    btn.disabled = true;
    errDiv.style.display = 'none';

    try {
        const response = await api.post('/appointments/', {
            coach_id: selectedCoachId,
            appointment_date: date,
            time_slot: time
        });

        if (response.ok) {
            alert('Cita agendada correctamente');
            resetBooking();
            loadMyAppointments();
        } else {
            const error = await response.json();
            throw new Error(error.detail || 'Error al agendar cita');
        }
    } catch (error) {
        errDiv.textContent = error.message;
        errDiv.style.display = 'block';
    } finally {
        btn.textContent = 'Confirmar Cita';
        checkFormValidity();
    }
}

async function loadMyAppointments() {
    try {
        const response = await api.get('/appointments/me');
        const container = document.getElementById('myAppointmentsList');
        
        if (!response.ok) throw new Error('Error al cargar citas');
        const appointments = await response.json();
        
        if (appointments.length === 0) {
            container.innerHTML = `
                <div class="empty-state text-center p-2">
                    <p class="text-muted">No tienes citas programadas.</p>
                </div>
            `;
            return;
        }

        container.innerHTML = \`
            <table class="table-dark w-full text-left" style="width: 100%; border-collapse: collapse;">
                <thead>
                    <tr style="border-bottom: 1px solid rgba(255,255,255,0.1);">
                        <th class="p-1">Fecha</th>
                        <th class="p-1">Hora</th>
                        <th class="p-1">Estado</th>
                        <th class="p-1">Acción</th>
                    </tr>
                </thead>
                <tbody>
                    \${appointments.map(app => \`
                        <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                            <td class="p-1">\${app.appointment_date}</td>
                            <td class="p-1">\${app.time_slot}</td>
                            <td class="p-1">
                                <span class="badge badge-\${app.status}">\${app.status.toUpperCase()}</span>
                            </td>
                            <td class="p-1">
                                \${app.status === 'pending' || app.status === 'confirmed' ? 
                                \`<button class="btn-danger btn-sm" onclick="cancelAppointment(\${app.id})">Cancelar</button>\` : 
                                '-'}
                            </td>
                        </tr>
                    \`).join('')}
                </tbody>
            </table>
        \`;
    } catch (error) {
        document.getElementById('myAppointmentsList').innerHTML = \`<p class="text-error">Error: \${error.message}</p>\`;
    }
}

async function cancelAppointment(id) {
    if (!confirm('¿Seguro que deseas cancelar esta cita?')) return;
    
    try {
        const response = await api.delete(\`/appointments/\${id}\`);
        if (response.ok) {
            loadMyAppointments();
        } else {
            const error = await response.json();
            alert(\`Error: \${error.detail}\`);
        }
    } catch (error) {
        alert(\`Error: \${error.message}\`);
    }
}

document.getElementById('sidebarToggle')?.addEventListener('click', () => {
    document.getElementById('sidebar').classList.toggle('active');
});

auth.requireAuth();

document.addEventListener('DOMContentLoaded', () => {
    loadProgressData();
    setupForm();
});

async function loadProgressData() {
    try {
        const response = await api.get('/progress/me');
        if (!response.ok) throw new Error('Error al cargar historial de progreso');
        
        const data = await response.json();
        renderTable(data);
        renderChart(data);
    } catch (error) {
        console.error(error);
        document.getElementById('progressTableBody').innerHTML = \`<tr><td colspan="5" class="text-center p-2 text-error">\${error.message}</td></tr>\`;
    }
}

function renderTable(data) {
    const tbody = document.getElementById('progressTableBody');
    if (data.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="text-center p-2 text-muted">No hay registros aún. Agrega tu primera medición.</td></tr>';
        return;
    }

    // Sort descending by date
    const sorted = [...data].sort((a, b) => new Date(b.recorded_at) - new Date(a.recorded_at));

    tbody.innerHTML = sorted.map(row => {
        const date = new Date(row.recorded_at).toLocaleDateString('es-ES');
        return \`
            <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                <td class="p-1">\${date}</td>
                <td class="p-1 font-semibold text-gold">\${row.weight_kg} kg</td>
                <td class="p-1">\${row.body_fat_pct ? row.body_fat_pct + '%' : '-'}</td>
                <td class="p-1">\${row.muscle_mass ? row.muscle_mass + ' kg' : '-'}</td>
                <td class="p-1">\${row.waist_cm ? row.waist_cm + ' cm' : '-'}</td>
            </tr>
        \`;
    }).join('');
}

let progressChartInstance = null;

function renderChart(data) {
    if (data.length === 0) return;
    
    // Sort ascending by date for chart
    const sorted = [...data].sort((a, b) => new Date(a.recorded_at) - new Date(b.recorded_at));
    
    const labels = sorted.map(d => new Date(d.recorded_at).toLocaleDateString('es-ES', {month:'short', day:'numeric'}));
    const weightData = sorted.map(d => d.weight_kg);

    if (progressChartInstance) {
        progressChartInstance.destroy();
    }

    const ctx = document.getElementById('weightProgressChart').getContext('2d');
    
    // Default config assuming charts.js global defaults exist, but we do it manually to be safe
    Chart.defaults.color = '#e0e0e0';
    Chart.defaults.font.family = "'Inter', sans-serif";

    progressChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Peso (kg)',
                data: weightData,
                borderColor: '#c9a84c',
                backgroundColor: 'rgba(201, 168, 76, 0.1)',
                borderWidth: 3,
                tension: 0.4,
                fill: true,
                pointBackgroundColor: '#fff',
                pointBorderColor: '#c9a84c',
                pointBorderWidth: 2,
                pointRadius: 4,
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgba(0,0,0,0.8)',
                    titleColor: '#c9a84c',
                    padding: 12,
                    cornerRadius: 8
                }
            },
            scales: {
                y: {
                    grid: { color: 'rgba(255,255,255,0.05)' },
                    beginAtZero: false
                },
                x: {
                    grid: { display: false }
                }
            }
        }
    });
}

function setupForm() {
    const form = document.getElementById('progressForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const btn = document.getElementById('submitProgressBtn');
        const errDiv = document.getElementById('progressError');
        const succDiv = document.getElementById('progressSuccess');
        
        btn.textContent = 'Guardando...';
        btn.disabled = true;
        errDiv.style.display = 'none';
        succDiv.style.display = 'none';

        const payload = {
            weight_kg: parseFloat(document.getElementById('weight_kg').value),
            body_fat_pct: parseFloat(document.getElementById('body_fat_pct').value) || null,
            muscle_mass: parseFloat(document.getElementById('muscle_mass').value) || null,
            waist_cm: parseFloat(document.getElementById('waist_cm').value),
            hip_cm: null,
            notes: document.getElementById('notes').value
        };

        try {
            const response = await api.post('/progress/', payload);
            if (response.ok) {
                succDiv.textContent = 'Medición guardada correctamente.';
                succDiv.style.display = 'block';
                form.reset();
                loadProgressData();
                setTimeout(() => succDiv.style.display = 'none', 3000);
            } else {
                const error = await response.json();
                throw new Error(error.detail || 'Error al guardar medición');
            }
        } catch (error) {
            errDiv.textContent = error.message;
            errDiv.style.display = 'block';
        } finally {
            btn.textContent = 'Guardar Medición';
            btn.disabled = false;
        }
    });
}

document.getElementById('sidebarToggle')?.addEventListener('click', () => {
    document.getElementById('sidebar').classList.toggle('active');
});

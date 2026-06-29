const API_BASE = "http://127.0.0.1:8000";
document.addEventListener('DOMContentLoaded', async () => {
    await loadSummary();
    await loadCharts();
    await loadOverdueUsers();
});

async function loadSummary() {
    try {
        const res = await fetch(`${API_BASE}/dashboard/summary`);
        if (!res.ok) throw new Error('Error al cargar resumen');
        const data = await res.json();
        const cards = [
            { title: 'Total Equipos', value: data.total_equipment },
            { title: 'Equipos Disponibles', value: data.available_equipment },
            { title: 'Equipos Prestados', value: data.loaned_equipment },
            { title: 'Préstamos Vencidos', value: data.overdue_loans }
        ];
        const container = document.getElementById('summary-cards');
        container.innerHTML = cards.map(c => `
            <div class="card">
                <div class="card-title">${c.title}</div>
                <div class="card-value">${c.value}</div>
            </div>
        `).join('');
    } catch (e) {
        console.error(e);
    }
}

async function loadCharts() {
    try {
        const res = await fetch(`${API_BASE}/dashboard/charts`);
        if (!res.ok) throw new Error('Error al cargar gráficos');
        const data = await res.json();
        drawEquipmentChart(data.equipment_by_status);
        drawLoanStatusChart(data.loans_by_status);
    } catch (e) {
        console.error(e);
    }
}

function drawEquipmentChart(statusData) {
    const canvas = document.getElementById('equipmentChart');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const available = statusData.DISPONIBLE || 0;
    const loaned = statusData.PRESTADO || 0;
    const total = available + loaned;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    if (total === 0) {
        ctx.font = '14px sans-serif';
        ctx.fillStyle = '#6B7280';
        ctx.textAlign = 'center';
        ctx.fillText('Sin datos', canvas.width/2, canvas.height/2);
        return;
    }
    // Simple pie chart
    const centerX = canvas.width/2;
    const centerY = canvas.height/2;
    const radius = Math.min(centerX, centerY) - 10;
    const slice1 = (available / total) * 2 * Math.PI;
    const slice2 = (loaned / total) * 2 * Math.PI;
    let startAngle = -Math.PI/2;
    // Available slice (blue)
    ctx.beginPath();
    ctx.moveTo(centerX, centerY);
    ctx.arc(centerX, centerY, radius, startAngle, startAngle + slice1);
    ctx.closePath();
    ctx.fillStyle = '#1E3A8A';
    ctx.fill();
    // Loan slice (red/orange)
    ctx.beginPath();
    ctx.moveTo(centerX, centerY);
    ctx.arc(centerX, centerY, radius, startAngle + slice1, startAngle + slice1 + slice2);
    ctx.closePath();
    ctx.fillStyle = '#DC2626';
    ctx.fill();
    // Legend
    ctx.font = '11px sans-serif';
    ctx.fillStyle = '#1E3A8A';
    ctx.fillText('DISPONIBLE', 10, 15);
    ctx.fillStyle = '#DC2626';
    ctx.fillText('PRESTADO', 10, 30);
}

function drawLoanStatusChart(statusData) {
    const canvas = document.getElementById('loanStatusChart');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const activo = statusData.ACTIVO || 0;
    const devuelto = statusData.DEVUELTO || 0;
    const vencido = statusData.VENCIDO || 0;
    const total = activo + devuelto + vencido;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    if (total === 0) {
        ctx.font = '14px sans-serif';
        ctx.fillStyle = '#6B7280';
        ctx.textAlign = 'center';
        ctx.fillText('Sin datos', canvas.width/2, canvas.height/2);
        return;
    }
    const centerX = canvas.width/2;
    const centerY = canvas.height/2;
    const radius = Math.min(centerX, centerY) - 10;
    const slices = [activo, devuelto, vencido];
    const colors = ['#1E3A8A', '#16A34A', '#DC2626'];
    let start = -Math.PI/2;
    slices.forEach((val, i) => {
        const sliceAngle = (val / total) * 2 * Math.PI;
        ctx.beginPath();
        ctx.moveTo(centerX, centerY);
        ctx.arc(centerX, centerY, radius, start, start + sliceAngle);
        ctx.closePath();
        ctx.fillStyle = colors[i];
        ctx.fill();
        start += sliceAngle;
    });
    // Legend
    ctx.font = '11px sans-serif';
    ctx.fillStyle = '#1E3A8A';
    ctx.fillText('ACTIVO', 10, 15);
    ctx.fillStyle = '#16A34A';
    ctx.fillText('DEVUELTO', 10, 30);
    ctx.fillStyle = '#DC2626';
    ctx.fillText('VENCIDO', 10, 45);
}

async function loadOverdueUsers() {
    try {
        const res = await fetch(`${API_BASE}/dashboard/overdue-users`);
        if (!res.ok) throw new Error('Error al cargar usuarios vencidos');
        const users = await res.json();
        const tbody = document.getElementById('overdue-tbody');
        const noData = document.getElementById('no-overdue');
        tbody.innerHTML = '';
        if (users.length === 0) {
            noData.classList.remove('hidden');
        } else {
            noData.classList.add('hidden');
            users.forEach(u => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${escapeHtml(u.full_name)}</td>
                    <td>${escapeHtml(u.dni)}</td>
                    <td>${escapeHtml(u.equipment_name)}</td>
                    <td>${u.due_date}</td>
                    <td class="overdue-tag">${u.days_overdue}</td>
                    <td class="overdue-tag">${u.loan_status}</td>
                `;
                tbody.appendChild(tr);
            });
        }
    } catch (e) {
        console.error(e);
    }
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
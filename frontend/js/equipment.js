const API_BASE = "http://127.0.0.1:8000";
let editingId = null;

document.addEventListener('DOMContentLoaded', () => {
    loadEquipment();
    document.getElementById('equipment-form').addEventListener('submit', handleCreate);
    document.getElementById('btn-update').addEventListener('click', handleUpdate);
    document.getElementById('btn-cancel').addEventListener('click', resetForm);
});

async function loadEquipment() {
    try {
        const res = await fetch(`${API_BASE}/equipment`);
        if (!res.ok) throw new Error('Error al cargar equipos');
        const data = await res.json();
        renderTable(data);
    } catch (err) {
        showMessage('Error al conectar con el servidor', 'error');
    }
}

function renderTable(equipmentList) {
    const tbody = document.getElementById('equipment-tbody');
    tbody.innerHTML = '';
    const noDataDiv = document.getElementById('no-equipment');
    if (equipmentList.length === 0) {
        noDataDiv.classList.remove('hidden');
    } else {
        noDataDiv.classList.add('hidden');
        equipmentList.forEach(eq => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${escapeHtml(eq.code)}</td>
                <td>${escapeHtml(eq.name)}</td>
                <td>${escapeHtml(eq.category)}</td>
                <td class="status-badge ${eq.status === 'DISPONIBLE' ? 'status-disponible' : 'status-prestado'}">${eq.status}</td>
                <td class="action-links">
                    <button onclick="editEquipment(${eq.id})">Editar</button>
                    <button onclick="deleteEquipment(${eq.id})">Eliminar</button>
                </td>
            `;
            tbody.appendChild(tr);
        });
    }
}

function editEquipment(id) {
    fetch(`${API_BASE}/equipment/${id}`)
    .then(res => res.json())
    .then(eq => {
        document.getElementById('code').value = eq.code || '';
        document.getElementById('name').value = eq.name || '';
        document.getElementById('category').value = eq.category || '';
        document.getElementById('description').value = eq.description || '';
        document.getElementById('status').value = eq.status || 'DISPONIBLE';
        editingId = id;
        document.getElementById('form-title').textContent = 'Editar Equipo';
        document.getElementById('btn-submit').classList.add('hidden');
        document.getElementById('btn-update').classList.remove('hidden');
        document.getElementById('btn-cancel').classList.remove('hidden');
    }).catch(err => showMessage('Error al cargar equipo', 'error'));
}

async function handleCreate(e) {
    e.preventDefault();
    const payload = getFormPayload();
    try {
        const res = await fetch(`${API_BASE}/equipment`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        if (!res.ok) {
            const errData = await res.json();
            throw new Error(errData.detail || 'Error al registrar equipo');
        }
        resetForm();
        loadEquipment();
        showMessage('Equipo registrado exitosamente', 'success');
    } catch (err) {
        showMessage(err.message, 'error');
    }
}

async function handleUpdate() {
    if (!editingId) return;
    const payload = getFormPayload();
    try {
        const res = await fetch(`/equipment/${editingId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        if (!res.ok) {
            const errData = await res.json();
            throw new Error(errData.detail || 'Error al actualizar equipo');
        }
        resetForm();
        loadEquipment();
        showMessage('Equipo actualizado exitosamente', 'success');
    } catch (err) {
        showMessage(err.message, 'error');
    }
}

async function deleteEquipment(id) {
    if (!confirm('¿Está seguro de eliminar este equipo?')) return;
    try {
        const res = await fetch(`/equipment/${id}`, { method: 'DELETE' });
        if (!res.ok) {
            const errData = await res.json();
            throw new Error(errData.detail || 'No se pudo eliminar el equipo');
        }
        loadEquipment();
        showMessage('Equipo eliminado exitosamente', 'success');
    } catch (err) {
        showMessage(err.message, 'error');
    }
}

function resetForm() {
    document.getElementById('equipment-form').reset();
    editingId = null;
    document.getElementById('form-title').textContent = 'Registrar Equipo';
    document.getElementById('btn-submit').classList.remove('hidden');
    document.getElementById('btn-update').classList.add('hidden');
    document.getElementById('btn-cancel').classList.add('hidden');
    clearMessage();
}

function getFormPayload() {
    return {
        code: document.getElementById('code').value.trim(),
        name: document.getElementById('name').value.trim(),
        category: document.getElementById('category').value,
        description: document.getElementById('description').value.trim() || null,
        status: document.getElementById('status').value
    };
}

function showMessage(msg, type) {
    const div = document.getElementById('form-message');
    div.textContent = msg;
    div.className = `message ${type}`;
    div.style.display = 'block';
    setTimeout(() => { div.style.display = 'none'; }, 4000);
}

function clearMessage() {
    const div = document.getElementById('form-message');
    div.style.display = 'none';
    div.textContent = '';
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
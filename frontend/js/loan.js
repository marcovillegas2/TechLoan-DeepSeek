const API_BASE = "http://127.0.0.1:8000";
let borrowersCache = [];
let availableEquipment = [];
let loansCache = [];

document.addEventListener('DOMContentLoaded', async () => {
    await Promise.all([loadBorrowers(), loadAvailableEquipment(), loadLoans()]);
    document.getElementById('loan-form').addEventListener('submit', handleLoanSubmit);
    document.getElementById('btn-clear').addEventListener('click', clearForm);
    document.getElementById('btn-cancel').addEventListener('click', clearForm);
    document.getElementById('loan-date').value = new Date().toISOString().split('T')[0];
});

async function loadBorrowers() {
    try {
        const res = await fetch(`${API_BASE}/borrowers`);
        if (res.ok) borrowersCache = await res.json();
    } catch (e) { console.warn('Error loading borrowers', e); }
}

async function loadAvailableEquipment() {
    try {
        const res = await fetch(`${API_BASE}/loans/available-equipment`);
        if (res.ok) {
            availableEquipment = await res.json();
            const select = document.getElementById('equipment-select');
            select.innerHTML = '<option value="">Seleccione un equipo disponible</option>';
            availableEquipment.forEach(eq => {
                const opt = document.createElement('option');
                opt.value = eq.id;
                opt.textContent = `${eq.code} - ${eq.name}`;
                select.appendChild(opt);
            });
        }
    } catch (e) { console.warn('Error loading available equipment', e); }
}

async function loadLoans() {
    try {
        const res = await fetch(`${API_BASE}/loans`);
        if (res.ok) {
            loansCache = await res.json();
            renderLoanTable(loansCache);
        }
    } catch (e) { showMessage('Error al cargar préstamos', 'error'); }
}

function renderLoanTable(loans) {
    const tbody = document.getElementById('loan-tbody');
    tbody.innerHTML = '';
    const noData = document.getElementById('no-loans');
    if (loans.length === 0) {
        noData.classList.remove('hidden');
    } else {
        noData.classList.add('hidden');
        loans.forEach(loan => {
            const tr = document.createElement('tr');
            const equipmentName = loan.equipment ? `${loan.equipment.code || ''} - ${loan.equipment.name || ''}` : `ID ${loan.equipment_id}`;
            const borrowerName = loan.borrower ? loan.borrower.full_name : `ID ${loan.borrower_id}`;
            const borrowerDni = loan.borrower ? loan.borrower.dni : 'N/A';
            const loanDate = loan.loan_date;
            const dueDate = loan.due_date;
            const status = loan.status;
            const statusClass = status === 'ACTIVO' ? 'status-activo' : (status === 'DEVUELTO' ? 'status-devuelto' : 'status-vencido');
            tr.innerHTML = `
                <td>${escapeHtml(equipmentName)}</td>
                <td>${escapeHtml(borrowerName)}</td>
                <td>${escapeHtml(borrowerDni)}</td>
                <td>${loanDate}</td>
                <td>${dueDate}</td>
                <td class="${statusClass}">${status}</td>
                <td class="action-links">
                    ${status === 'ACTIVO' ? `<button onclick="returnLoan(${loan.id})">Registrar devolución</button>` : ''}
                </td>
            `;
            tbody.appendChild(tr);
        });
    }
}

async function handleLoanSubmit(e) {
    e.preventDefault();
    const dni = document.getElementById('borrower-dni').value.trim();
    const fullname = document.getElementById('borrower-fullname').value.trim();
    const email = document.getElementById('borrower-email').value.trim();
    const phone = document.getElementById('borrower-phone').value.trim();
    const department = document.getElementById('borrower-department').value.trim();
    const equipmentId = parseInt(document.getElementById('equipment-select').value);
    const loanDate = document.getElementById('loan-date').value;
    const dueDate = document.getElementById('due-date').value;

    if (!dni || !fullname || !email || !phone || !department || !equipmentId || !loanDate || !dueDate) {
        showMessage('Complete todos los campos', 'error');
        return;
    }
    if (dueDate <= loanDate) {
        showMessage('La fecha límite debe ser posterior a la fecha de préstamo', 'error');
        return;
    }

    try {
        // Get or create borrower
        let borrower = borrowersCache.find(b => b.dni === dni);
        let borrowerId;
        if (borrower) {
            borrowerId = borrower.id;
            // Optionally update borrower info? The spec says reuse, but we'll just use ID.
        } else {
            // Create new borrower
            const borrowerRes = await fetch(`${API_BASE}/borrowers`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ dni, full_name: fullname, email, phone, department })
            });
            if (!borrowerRes.ok) {
                const err = await borrowerRes.json();
                throw new Error(err.detail || 'Error al registrar solicitante');
            }
            const newBorrower = await borrowerRes.json();
            borrowerId = newBorrower.id;
            borrowersCache.push(newBorrower); // update cache
        }

        // Create loan
        const loanPayload = {
            equipment_id: equipmentId,
            borrower_id: borrowerId,
            loan_date: loanDate,
            due_date: dueDate,
            status: 'ACTIVO' // required by schema
        };
        const loanRes = await fetch(`${API_BASE}/loans`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(loanPayload)
        });
        if (!loanRes.ok) {
            const err = await loanRes.json();
            throw new Error(err.detail || 'Error al registrar préstamo');
        }
        await Promise.all([loadLoans(), loadAvailableEquipment()]); // refresh
        clearForm();
        showMessage('Préstamo registrado exitosamente', 'success');
    } catch (err) {
        showMessage(err.message, 'error');
    }
}

async function returnLoan(loanId) {
    try {
        const res = await fetch(`/loans/${loanId}/return`, { method: 'POST' });
        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || 'Error al registrar devolución');
        }
        await Promise.all([loadLoans(), loadAvailableEquipment()]);
        showMessage('Devolución registrada', 'success');
    } catch (err) {
        showMessage(err.message, 'error');
    }
}

function clearForm() {
    document.getElementById('loan-form').reset();
    document.getElementById('loan-date').value = new Date().toISOString().split('T')[0];
    document.getElementById('due-date').value = '';
    const msg = document.getElementById('form-message');
    msg.style.display = 'none';
}

function showMessage(msg, type) {
    const div = document.getElementById('form-message');
    div.textContent = msg;
    div.className = `message ${type}`;
    div.style.display = 'block';
    setTimeout(() => { div.style.display = 'none'; }, 4000);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
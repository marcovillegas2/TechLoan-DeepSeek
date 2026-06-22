document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('equipoForm');
    const mensaje = document.getElementById('mensaje');

    form.addEventListener('submit', async function(event) {
        event.preventDefault();

        const name = document.getElementById('name').value.trim();
        const description = document.getElementById('description').value.trim();

        if (!name) {
            mensaje.textContent = 'El nombre es obligatorio.';
            mensaje.style.color = 'red';
            return;
        }

        const data = { name, description: description || undefined };

        try {
            const response = await fetch('/equipos/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (response.ok) {
                mensaje.textContent = `Equipo "${result.name}" registrado con éxito (ID: ${result.id})`;
                mensaje.style.color = 'green';
                form.reset();
            } else {
                mensaje.textContent = `Error: ${result.detail || 'No se pudo registrar el equipo.'}`;
                mensaje.style.color = 'red';
            }
        } catch (error) {
            mensaje.textContent = 'Error de red o servidor.';
            mensaje.style.color = 'red';
            console.error(error);
        }
    });
});
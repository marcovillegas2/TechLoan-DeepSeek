from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.database.database import engine, Base
from app.controllers.equipment_controller import router as equipment_router

# Crear tablas en la base de datos (si no existen)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="TechLoan API", version="1.0.0")

# Configurar CORS (útil para desarrollo con frontend separado)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción restringir a orígenes específicos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir router de equipos (endpoint POST /equipos/)
app.include_router(equipment_router)

# Montar la carpeta 'frontend' para servir archivos estáticos en /static
# El formulario estará disponible en: http://localhost:8000/static/html/registro_equipo.html
app.mount("/static", StaticFiles(directory="frontend", html=True), name="static")

# Ruta raíz opcional: redirige al formulario
@app.get("/")
async def root():
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/static/html/registro_equipo.html")
from fastapi import FastAPI

app = FastAPI(
    title="TechLoan",
    description="Sistema Administrativo de Control de Préstamos de Equipos Tecnológicos",
    version="0.1.0",
)

# Agregar al inicio, después de crear la instancia app

from app.controllers import equipment_controller, borrower_controller, loan_controller, dashboard_controller
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:63342"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(equipment_controller.router)
app.include_router(borrower_controller.router)
app.include_router(loan_controller.router)
app.include_router(dashboard_controller.router)

@app.get("/")
def root():
    return {"message": "TechLoan API running"}
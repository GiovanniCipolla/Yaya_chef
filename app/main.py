"""
Entry point dell'applicazione Yayà Chef API.

Questo file crea l'app FastAPI, registra gli eventi di avvio
e collega tutti i router.
"""

from fastapi import FastAPI

from app.database import create_db_and_tables
from app.models import User, Recipe  # Importa i modelli così SQLModel li "vede"


app = FastAPI(
    title="Yayà Chef API",
    description="API per generazione ricette con AI",
    version="0.1.0",
)


@app.on_event("startup")
def on_startup():
    """
    Viene eseguito UNA SOLA VOLTA quando il server parte.
    Crea le tabelle nel database se non esistono già.

    """
    create_db_and_tables()


@app.get("/")
async def root():
    return {"message": "Benvenuto su Yayà Chef API!"}


@app.get("/health")
async def health_check():
    return {"status": "ok"}
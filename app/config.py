"""
Configurazione dell'applicazione.

Questo modulo legge le variabili d'ambiente dal file .env
e le rende disponibili in tutto il progetto come oggetto Python.
È il primo file che viene caricato all'avvio dell'app.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Classe che mappa le variabili d'ambiente sui campi Python.

    Pydantic si occupa automaticamente di:
    - Leggere il file .env
    - Convertire i tipi (es: "1440" stringa → 1440 intero)
    - Validare che i campi obbligatori siano presenti
    - Lanciare un errore chiaro se manca qualcosa

    I nomi dei campi corrispondono alle variabili nel .env
    (case insensitive: database_url legge DATABASE_URL)
    """

    # --- Impostazioni App ---
    app_name: str = "Yayà Chef API"  # Nome dell'applicazione
    debug: bool = True  # True = mostra query SQL e errori dettagliati

    # --- Database ---
    # Obbligatorio: senza questo l'app non parte
    # Formato: postgresql://utente:password@host:porta/nome_db
    database_url: str

    # --- JWT (JSON Web Token) ---
    # Chiave segreta per firmare i token. Se qualcuno la scopre,
    # può creare token falsi e fingersi qualsiasi utente
    jwt_secret_key: str

    # Algoritmo di firma: HS256 è lo standard, sicuro e veloce
    jwt_algorithm: str = "HS256"

    # Durata del token in minuti. 1440 = 24 ore
    # Dopo questo tempo l'utente deve rifare il login
    jwt_expiration_minutes: int = 1440

    # --- Claude API ---
    # La API key di Anthropic per generare ricette
    anthropic_api_key: str = ""

    # Configurazione Pydantic v2 (sintassi moderna)
    # Dice a Pydantic: "cerca le variabili nel file .env"
    model_config = {"env_file": ".env"}


# Creiamo un'istanza unica (singleton) delle impostazioni.
# Importando 'settings' da qualsiasi file del progetto,
# avrai accesso a tutte le variabili d'ambiente.
#
# Esempio d'uso in altri file:
#   from app.config import settings
#   print(settings.database_url)
settings = Settings()
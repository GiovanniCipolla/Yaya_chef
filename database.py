"""
Configurazione e gestione del database.

Questo modulo si occupa di:
1. Creare la connessione (engine) verso PostgreSQL
2. Creare le tabelle nel database a partire dai modelli
3. Fornire sessioni di database agli endpoint (dependency injection)
"""

from sqlmodel import SQLModel, Session, create_engine

from app.config import settings

# --- ENGINE: la connessione al database ---
#
# L'engine è il "ponte" tra Python e PostgreSQL.
# Non è una singola connessione, ma un pool (gruppo) di connessioni
# che vengono riutilizzate. Questo è efficiente perché aprire
# una connessione al DB è un'operazione costosa.
#
# Parametri:
# - settings.database_url: l'URL di connessione dal file .env
# - echo: se True, stampa nel terminale ogni query SQL eseguita
#         Utile in sviluppo per capire cosa fa l'ORM,
#         da disattivare in produzione (troppo verboso)
engine = create_engine(
    settings.database_url,
    echo=settings.debug,
)


def create_db_and_tables() -> None:
    """
    Crea tutte le tabelle nel database.

    Legge tutti i modelli SQLModel (quelli con table=True)
    e crea le tabelle corrispondenti nel DB se non esistono già.

    - Se la tabella esiste già → non fa nulla (non sovrascrive)
    - Se la tabella non esiste → la crea

    Più avanti useremo Alembic per migrazioni più controllate.

    Viene chiamata una sola volta all'avvio dell'app in main.py
    """
    SQLModel.metadata.create_all(engine)


def get_session():
    """
    Fornisce una sessione di database agli endpoint.

    Questa funzione è una "dependency" di FastAPI.
    Ogni endpoint che ha bisogno del database la dichiara
    come parametro e FastAPI la inietta automaticamente.

    Come funziona:
    1. Crea una nuova sessione (connessione al DB)
    2. La "presta" all'endpoint tramite yield
    3. L'endpoint la usa per leggere/scrivere dati
    4. Quando l'endpoint finisce, la sessione si chiude automaticamente
    5. Se c'è un errore, la sessione fa rollback e si chiude

    Il "with" è un context manager: garantisce che la sessione
    venga SEMPRE chiusa, anche in caso di errore.
    Senza "with" rischi connessioni aperte che saturano il pool.

    Esempio d'uso in un endpoint:
        @router.get("/users")
        def get_users(session: Session = Depends(get_session)):
            users = session.exec(select(User)).all()
            return users
    """
    with Session(engine) as session:
        yield session
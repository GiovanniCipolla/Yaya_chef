"""
Modello User - Tabella 'users' nel database.

Definisce la struttura della tabella utenti con tutti i campi,
i vincoli e i valori di default.
"""

from datetime import datetime, date
from typing import TYPE_CHECKING

from sqlmodel import SQLModel, Field, Column, Relationship
from sqlalchemy import JSON

# TYPE_CHECKING è un trick per evitare import circolari.
# User importa Recipe e Recipe importa User → loop infinito.
# Con TYPE_CHECKING, l'import avviene SOLO quando il type checker
# (come mypy) analizza il codice, NON a runtime.
if TYPE_CHECKING:
    from app.models.recipe import Recipe


class User(SQLModel, table=True):
    """
    Modello utente.

    table=True dice a SQLModel: "questa classe corrisponde
    a una tabella reale nel database, non è solo uno schema dati."
    Senza table=True sarebbe solo un DTO/schema Pydantic.

    __tablename__ definisce il nome della tabella nel DB.
    Senza di esso, SQLModel userebbe "user" (nome classe in minuscolo),
    ma "user" è una parola riservata in PostgreSQL → errore!
    """

    __tablename__ = "users"

    # --- Chiave Primaria ---
    # default=None perché il valore lo genera il DB automaticamente
    id: int | None = Field(default=None, primary_key=True)

    # --- Dati Account ---
    # index=True → crea un indice nel DB per ricerche veloci
    # unique=True → non possono esistere due utenti con la stessa email
    # max_length → lunghezza massima della stringa nel DB
    email: str = Field(
        max_length=255,
        unique=True,
        index=True,
        nullable=False,
    )

    # La password NON viene mai salvata in chiaro.
    # Salviamo solo l'hash generato con bcrypt.
    # 255 caratteri bastano per qualsiasi algoritmo di hashing.
    password_hash: str = Field(
        max_length=255,
        nullable=False,
    )

    # Nome visualizzato nell'app
    name: str = Field(
        max_length=100,
        nullable=False,
    )

    # --- Preferenze Alimentari ---
    # Campo JSON: può contenere strutture complesse (dict, liste).
    # sa_column sovrascrive la definizione SQLModel con una
    # definizione SQLAlchemy diretta. Necessario per il tipo JSON
    # perché SQLModel non ha un tipo JSON nativo.
    #
    # Esempio contenuto:
    # {
    #     "diet": "vegetariano",
    #     "allergies": ["arachidi", "lattosio"],
    #     "intolerances": ["glutine"],
    #     "dislikes": ["funghi"]
    # }
    dietary_preferences: dict | None = Field(
        default=None,
        sa_column=Column(JSON, nullable=True),
    )

    # --- Rate Limiting ---
    # Contatore richieste AI giornaliere (max 10 per piano free)
    # Si resetta ogni giorno controllando last_request_date
    daily_request_count: int = Field(default=0)

    # Data dell'ultima richiesta AI. Se è diversa da oggi,
    # resettiamo il contatore a 0
    last_request_date: date | None = Field(default=None)

    # --- Timestamp ---
    # default_factory chiama datetime.utcnow al momento della creazione.
    # Non scriviamo default=datetime.utcnow() perché verrebbe
    # valutato UNA SOLA VOLTA all'import del modulo, e tutti gli
    # utenti avrebbero la stessa data! Con default_factory viene
    # chiamato ogni volta che si crea un nuovo utente.
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
    )

    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
    )

    # --- Relazione con Recipe ---
    # Equivalente Java: @OneToMany(mappedBy = "user", cascade = CascadeType.ALL)
    #
    # Questo campo NON crea una colonna nel DB.
    # È un campo "virtuale" che permette di accedere alle ricette
    # dell'utente direttamente: user.recipes → [Recipe, Recipe, ...]
    #
    # back_populates="user" collega questa relazione al campo
    # "user" nel modello Recipe (relazione bidirezionale)
    recipes: list["Recipe"] = Relationship(back_populates="user")
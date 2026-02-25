"""
Modello Recipe - Tabella 'recipes' nel database.

Definisce la struttura della tabella ricette con tutti i campi,
la foreign key verso User, e i vincoli.

"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlmodel import SQLModel, Field, Column, Relationship
from sqlalchemy import JSON, Text

# Stesso trick di User per evitare import circolari
if TYPE_CHECKING:
    from app.models.user import User


class Recipe(SQLModel, table=True):
    """
    Modello ricetta.

    Ogni ricetta appartiene a un utente (relazione Many-to-One).
    La foreign key user_id collega la ricetta al suo proprietario.
    """

    __tablename__ = "recipes"

    # --- Chiave Primaria ---
    id: int | None = Field(default=None, primary_key=True)

    # --- Foreign Key ---
    # Collega questa ricetta a un utente.
    # foreign_key="users.id" dice al DB: "questo campo
    # fa riferimento alla colonna id della tabella users"
    #
    # Equivalente Java: @ManyToOne @JoinColumn(name = "user_id")
    #
    # index=True → velocizza le query "dammi tutte le ricette dell'utente X"
    user_id: int = Field(
        foreign_key="users.id",
        nullable=False,
        index=True,
    )

    # --- Dati Ricetta ---
    title: str = Field(
        max_length=255,
        nullable=False,
    )

    # Text è per stringhe lunghe senza limite di lunghezza.
    # String(255) ha un limite, Text no.
    description: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    servings: int = Field(default=4)

    prep_time_minutes: int | None = Field(default=None)

    cook_time_minutes: int | None = Field(default=None)

    # La difficoltà è una stringa semplice: "facile", "media", "difficile"
    # Potremmo usare un Enum, ma per una beta una stringa è più flessibile
    difficulty: str = Field(
        max_length=20,
        nullable=False,
    )

    # --- Campi JSON ---
    # Strutture complesse salvate come JSON nel DB.
    # PostgreSQL ha supporto nativo eccellente per JSON
    # con query e indici dedicati.

    # Lista ingredienti
    # Esempio: [{"name": "Pasta", "quantity": "320", "unit": "g"}, ...]
    ingredients: list = Field(
        sa_column=Column(JSON, nullable=False),
    )

    # Passaggi della ricetta
    # Esempio: [{"order": 1, "instruction": "Taglia...", "duration_minutes": 5}, ...]
    steps: list = Field(
        sa_column=Column(JSON, nullable=False),
    )

    # Valori nutrizionali stimati dall'AI
    # Esempio: {"calories_per_serving": 350, "protein_g": 12, ...}
    nutritional_info: dict | None = Field(
        default=None,
        sa_column=Column(JSON, nullable=True),
    )

    # Tag per categorizzazione e ricerca
    # Esempio: ["italiano", "veloce", "vegetariano"]
    tags: list | None = Field(
        default=None,
        sa_column=Column(JSON, nullable=True),
    )

    # Consigli dello chef (testo libero dall'AI)
    tips: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    # --- Preferiti ---
    is_favorite: bool = Field(default=False)

    # --- Tracking AI ---
    # Salviamo il prompt usato per generare la ricetta.
    # Utile per debug: se una ricetta esce male,
    # puoi vedere cosa è stato chiesto a Claude
    ai_prompt_used: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    # --- Timestamp ---
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
    )

    # --- Relazione con User ---
    # Equivalente Java: @ManyToOne @JoinColumn(name = "user_id")
    #
    # Questo campo NON crea una colonna nel DB (la FK è user_id sopra).
    # È un campo "virtuale" che permette di accedere all'utente
    # proprietario: recipe.user → User
    #
    # back_populates="recipes" collega al campo "recipes" in User
    user: "User" = Relationship(back_populates="recipes")
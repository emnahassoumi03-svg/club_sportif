import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash

DB_PATH = Path(__file__).resolve().parent / "sportclub.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS membres (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('membre', 'admin')),
                statut TEXT NOT NULL DEFAULT 'Actif',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS seances (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                jour TEXT NOT NULL,
                heure TEXT NOT NULL,
                duree TEXT NOT NULL,
                titre TEXT NOT NULL,
                discipline TEXT NOT NULL,
                coach TEXT NOT NULL,
                places_restantes INTEGER NOT NULL DEFAULT 15,
                places_totales INTEGER NOT NULL DEFAULT 15
            );

            CREATE TABLE IF NOT EXISTS reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                seance TEXT NOT NULL,
                creneau TEXT NOT NULL,
                membre_nom TEXT NOT NULL,
                telephone TEXT DEFAULT '',
                statut TEXT NOT NULL DEFAULT 'Confirmée',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        # Seed initial users if empty
        count_membres = conn.execute("SELECT COUNT(*) FROM membres").fetchone()[0]
        if count_membres == 0:
            seed_users = [
                (
                    "Inès Mansouri",
                    "membre@sportclubpro.tn",
                    generate_password_hash("123456"),
                    "membre",
                    "Actif",
                ),
                (
                    "Youssef Trabelsi",
                    "admin@sportclubpro.tn",
                    generate_password_hash("admin123"),
                    "admin",
                    "Actif",
                ),
            ]
            conn.executemany(
                "INSERT INTO membres (nom, email, password_hash, role, statut) VALUES (?, ?, ?, ?, ?)",
                seed_users,
            )

        # Seed initial schedule if empty
        count_seances = conn.execute("SELECT COUNT(*) FROM seances").fetchone()[0]
        if count_seances == 0:
            seed_seances = [
                ("lundi", "09:00", "60 min", "Fitness & HIIT", "fitness", "Amira Ben Ali", 5, 15),
                ("lundi", "18:00", "60 min", "Yoga Flow", "wellness", "Salma Gharbi", 3, 12),
                ("mardi", "10:30", "60 min", "Musculation Guidée", "strength", "Youssef Trabelsi", 6, 12),
                ("mardi", "18:30", "50 min", "Zumba Cardio", "team", "Amira Ben Ali", 2, 18),
                ("mercredi", "09:00", "60 min", "Pilates Core", "wellness", "Salma Gharbi", 4, 14),
                ("mercredi", "17:30", "60 min", "Circuit Force", "strength", "Youssef Trabelsi", 7, 15),
                ("jeudi", "11:00", "50 min", "Stretching & Mobilité", "wellness", "Salma Gharbi", 8, 15),
                ("jeudi", "18:00", "60 min", "HIIT Express", "fitness", "Amira Ben Ali", 0, 15),
                ("vendredi", "09:30", "60 min", "Musculation Haut du corps", "strength", "Youssef Trabelsi", 5, 12),
                ("vendredi", "18:30", "60 min", "Zumba & Ambiance", "team", "Amira Ben Ali", 4, 20),
                ("samedi", "10:00", "90 min", "Bootcamp Week-end", "fitness", "Équipe Coachs", 6, 20),
                ("samedi", "14:00", "60 min", "Yoga Détente", "wellness", "Salma Gharbi", 9, 15),
            ]
            conn.executemany(
                """
                INSERT INTO seances (jour, heure, duree, titre, discipline, coach, places_restantes, places_totales)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                seed_seances,
            )
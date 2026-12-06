import sqlite3

def connecter():
    fichier = "cedrick.db"
    try:
        from flask import has_request_context
        if has_request_context():
            from boutiques import active
            fichier = active()["fichier"]
    except Exception:
        pass
    connexion = sqlite3.connect(fichier)
    connexion.execute("PRAGMA foreign_keys = ON")
    return connexion


def initialiser():
    connexion = connecter()
    curseur = connexion.cursor()

    # TABLE DES PRODUITS
    curseur.execute("""
        CREATE TABLE IF NOT EXISTS produits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            prix_achat REAL NOT NULL,
            prix_vente REAL NOT NULL,
            quantite INTEGER NOT NULL DEFAULT 0,
            date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # TABLE DES VENTES
    curseur.execute("""
        CREATE TABLE IF NOT EXISTS ventes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            produit_id INTEGER NOT NULL,
            quantite INTEGER NOT NULL,
            prix_unitaire REAL NOT NULL,
            date_vente TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (produit_id) REFERENCES produits(id)
        )
    """)

    # TABLE DES DEPENSES
    curseur.execute("""
        CREATE TABLE IF NOT EXISTS depenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            montant REAL NOT NULL,
            date_depense TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # TABLE DES CLIENTS
    curseur.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            telephone TEXT,
            adresse TEXT,
            date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connexion.commit()
    connexion.close()


if __name__ == "__main__":
    initialiser()
    print("Base de données créée avec succès !")

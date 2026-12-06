
from flask import Blueprint, render_template_string, request, redirect, url_for
from database import connecter

contacts_bp = Blueprint("contacts", __name__)

STYLE = """
<style>
body {
    font-family: Arial;
    background: #f1f5f9;
    color: #172554;
    margin: 0;
}
header {
    background: #102a56;
    color: white;
    padding: 22px;
    text-align: center;
}
main {
    max-width: 850px;
    margin: auto;
    padding: 20px;
}
.card {
    background: white;
    padding: 20px;
    margin: 15px 0;
    border-radius: 12px;
    box-shadow: 0 2px 8px #0001;
}
input, button {
    width: 100%;
    box-sizing: border-box;
    padding: 12px;
    margin: 7px 0;
    border-radius: 7px;
}
button {
    background: #1d4ed8;
    color: white;
    border: 0;
    font-weight: bold;
}
table {
    width: 100%;
    border-collapse: collapse;
}
td, th {
    padding: 9px;
    border-bottom: 1px solid #ddd;
    text-align: left;
}
a { color: #1d4ed8; }
.action { margin-right: 8px; }
</style>
"""

def afficher(table, titre, endpoint):
    connexion = connecter()
    liste = connexion.execute(
        f"SELECT id, nom, telephone, adresse, email "
        f"FROM {table} ORDER BY id DESC"
    ).fetchall()
    connexion.close()

    return render_template_string("""
    """ + STYLE + """
    <header>
        <h1>CEDRICK BUSINESS</h1>
        <p>{{ titre }}</p>
    </header>
    <main>
        <a href="/">← Tableau de bord</a>

        <div class="card">
            <h2>Ajouter {{ article }}</h2>
            <form method="POST">
                <label>Nom complet / Entreprise</label>
                <input name="nom" required>

                <label>Téléphone</label>
                <input name="telephone">

                <label>Adresse</label>
                <input name="adresse">

                <label>Email</label>
                <input name="email" type="email">

                <button>Enregistrer</button>
            </form>
        </div>

        <div class="card">
            <h2>Liste des {{ titre_liste }}</h2>
            <table>
                <tr>
                    <th>Nom</th>
                    <th>Téléphone</th>
                    <th>Actions</th>
                </tr>
                {% for p in liste %}
                <tr>
                    <td>{{ p[1] }}</td>
                    <td>{{ p[2] or '-' }}</td>
                    <td>
                        <a href="{{ url_for(endpoint + '_modifier', id=p[0]) }}">Modifier</a>
                        <a href="{{ url_for(endpoint + '_supprimer', id=p[0]) }}"
                           onclick="return confirm('Supprimer cette fiche ?')">
                           Supprimer
                        </a>
                    </td>
                </tr>
                {% endfor %}
            </table>
            <p>Nombre total : {{ liste|length }}</p>
        </div>
    </main>
    """, titre=titre, article=article_singulier(table),
       titre_liste=titre.lower(), liste=liste, endpoint=endpoint)


def article_singulier(table):
    return "un client" if table == "clients" else "un fournisseur"


def ajouter(table, endpoint):
    nom = request.form.get("nom", "").strip()
    telephone = request.form.get("telephone", "").strip()
    adresse = request.form.get("adresse", "").strip()
    email = request.form.get("email", "").strip()

    if not nom:
        return redirect(url_for(endpoint))

    connexion = connecter()
    connexion.execute(
        f"""INSERT INTO {table}
        (nom, telephone, adresse, email)
        VALUES (?, ?, ?, ?)""",
        (nom, telephone, adresse, email)
    )
    connexion.commit()
    connexion.close()

    return redirect(url_for(endpoint))


def modifier_contact(table, endpoint, id):
    connexion = connecter()

    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        telephone = request.form.get("telephone", "").strip()
        adresse = request.form.get("adresse", "").strip()
        email = request.form.get("email", "").strip()

        if nom:
            connexion.execute(
                f"""UPDATE {table}
                SET nom=?, telephone=?, adresse=?, email=?
                WHERE id=?""",
                (nom, telephone, adresse, email, id)
            )
            connexion.commit()

        connexion.close()
        return redirect(url_for(endpoint))

    contact = connexion.execute(
        f"SELECT * FROM {table} WHERE id=?", (id,)
    ).fetchone()

    connexion.close()

    if contact is None:
        return "Fiche introuvable", 404

    return render_template_string("""
    """ + STYLE + """
    <header>
        <h1>CEDRICK BUSINESS</h1>
        <p>Modifier une fiche</p>
    </header>
    <main>
        <div class="card">
            <h2>Modifier les informations</h2>
            <form method="POST">
                <label>Nom</label>
                <input name="nom" value="{{ p[1] }}" required>

                <label>Téléphone</label>
                <input name="telephone" value="{{ p[2] or '' }}">

                <label>Adresse</label>
                <input name="adresse" value="{{ p[3] or '' }}">

                <label>Email</label>
                <input name="email" type="email"
                       value="{{ p[4] or '' }}">

                <button>Enregistrer les modifications</button>
            </form>
            <a href="{{ url_for(endpoint) }}">Annuler</a>
        </div>
    </main>
    """, p=contact, endpoint=endpoint)


def supprimer_contact(table, endpoint, id):
    connexion = connecter()
    connexion.execute(
        f"DELETE FROM {table} WHERE id=?", (id,)
    )
    connexion.commit()
    connexion.close()
    return redirect(url_for(endpoint))


## CLIENTS
@contacts_bp.route("/clients", methods=["GET", "POST"])
def clients():
    if request.method == "POST":
        return ajouter("clients", "contacts.clients")

    return afficher(
        "clients",
        "Gestion des clients",
        "contacts.clients"
    )


@contacts_bp.route(
    "/clients/modifier/<int:id>",
    methods=["GET", "POST"]
)
def clients_modifier(id):
    return modifier_contact(
        "clients",
        "contacts.clients",
        id
    )


@contacts_bp.route("/clients/supprimer/<int:id>")
def clients_supprimer(id):
    return supprimer_contact(
        "clients",
        "contacts.clients",
        id
    )


# # FOURNISSEURS
@contacts_bp.route(
    "/fournisseurs",
    methods=["GET", "POST"]
)
def fournisseurs():
    if request.method == "POST":
        return ajouter(
            "fournisseurs",
            "contacts.fournisseurs"
        )

    return afficher(
        "fournisseurs",
        "Gestion des fournisseurs",
        "contacts.fournisseurs"
    )


@contacts_bp.route(
    "/fournisseurs/modifier/<int:id>",
    methods=["GET", "POST"]
)
def fournisseurs_modifier(id):
    return modifier_contact(
        "fournisseurs",
        "contacts.fournisseurs",
        id
    )


@contacts_bp.route("/fournisseurs/supprimer/<int:id>")
def fournisseurs_supprimer(id):
    return supprimer_contact(
        "fournisseurs",
        "contacts.fournisseurs",
        id
    )

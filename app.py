from flask import Flask, render_template, render_template_string, request, redirect, url_for
from database import connecter, initialiser

app = Flask(__name__)

import os, secrets, time
from datetime import timedelta
from flask import session
from werkzeug.security import check_password_hash

def _cle():
    if not os.path.exists("cle.txt"):
        open("cle.txt", "w").write(secrets.token_hex(32))
    return open("cle.txt").read().strip()

app.secret_key = _cle()
from boutiques import bp as bp_boutiques
app.register_blueprint(bp_boutiques)
from design import bp as bp_design
app.register_blueprint(bp_design)
from confidentialite import bp as bp_confidentialite
app.register_blueprint(bp_confidentialite)
from theme import bp as bp_theme
app.register_blueprint(bp_theme)
from theme2 import bp as bp_theme2
app.register_blueprint(bp_theme2)
from connexion import bp as bp_connexion
app.register_blueprint(bp_connexion)
from parametres import bp as bp_parametres
app.register_blueprint(bp_parametres)
from legal import bp as bp_legal
app.register_blueprint(bp_legal)
from securite import bp as bp_securite
app.register_blueprint(bp_securite)
from vitrine import bp as bp_vitrine
app.register_blueprint(bp_vitrine)
from apparence import bp as bp_apparence
app.register_blueprint(bp_apparence)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.permanent_session_lifetime = timedelta(hours=12)

import glob, shutil, sqlite3
from datetime import date

DOSSIER_SAUV = "sauvegardes"


def sauvegarder_auto():
    try:
        os.makedirs(DOSSIER_SAUV, exist_ok=True)
        jour = date.today().strftime("%Y%m%d")
        cree = False
        for f in glob.glob("*.db"):
            dest = os.path.join(DOSSIER_SAUV, jour + "_" + f)
            if not os.path.exists(dest):
                src = sqlite3.connect(f)
                dst = sqlite3.connect(dest)
                src.backup(dst)
                dst.close()
                src.close()
                cree = True
        for f in ("app.py", "database.py"):
            dest = os.path.join(DOSSIER_SAUV, jour + "_" + f)
            if os.path.exists(f) and not os.path.exists(dest):
                shutil.copy2(f, dest)
                cree = True
        if cree:
            fichiers = os.listdir(DOSSIER_SAUV)
            jours = sorted({x[:8] for x in fichiers})
            for ancien in jours[:-14]:
                for x in fichiers:
                    if x.startswith(ancien):
                        os.remove(os.path.join(DOSSIER_SAUV, x))
    except Exception as e:
        print("Sauvegarde auto impossible :", e)


sauvegarder_auto()


@app.before_request
def sauvegarde_quotidienne():
    sauvegarder_auto()


@app.before_request
def exiger_connexion():
    if request.endpoint in ("page_connexion", "static"):
        return
    if not session.get("ok"):
        return redirect(url_for("page_connexion"))

initialiser()

def migrer():
    c = connecter()
    cols = [r[1] for r in c.execute("PRAGMA table_info(ventes)")]
    if "client_id" not in cols:
        c.execute("ALTER TABLE ventes ADD COLUMN client_id INTEGER")
    if "montant_paye" not in cols:
        c.execute("ALTER TABLE ventes ADD COLUMN montant_paye REAL")
    c.commit()
    c.close()

migrer()

STYLE = """
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#1e3a8a">
<title>CEDRICK BUSINESS</title>
<style>
:root { --bleu: #1e3a8a; --bleu2: #2563eb; --fond: #f1f5f9; --texte: #0f172a;
        --gris: #64748b; --ligne: #e2e8f0; --vert: #16a34a; --rouge: #dc2626; --orange: #f59e0b; }
* { box-sizing: border-box; }
body { font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
       background: var(--fond); margin: 0; color: var(--texte); line-height: 1.5; }
nav.menu { position: sticky; top: 0; z-index: 20; background: white; display: flex; gap: 8px;
           overflow-x: auto; padding: 10px 12px; box-shadow: 0 2px 10px #0f172a18;
           scrollbar-width: none; }
nav.menu::-webkit-scrollbar { display: none; }
nav.menu a { flex: 0 0 auto; color: #334155; text-decoration: none; padding: 9px 14px;
             border-radius: 999px; background: var(--fond); font-size: 14px; font-weight: 600; white-space: nowrap; }
nav.menu a.actif { background: var(--bleu2); color: white; }
nav.menu a.sortie { background: #fee2e2; color: var(--rouge); }
header { background: linear-gradient(135deg, #0b1f4d, var(--bleu) 55%, var(--bleu2)); color: white;
         padding: 26px 18px 34px; text-align: center; border-radius: 0 0 26px 26px; }
header h1 { margin: 0; font-size: 1.55em; letter-spacing: 2px; }
header p { margin: 6px 0 0; opacity: .85; font-size: 15px; }
main { padding: 16px; max-width: 880px; margin: auto; }
main > h2 { color: var(--bleu); margin: 18px 0 6px; }
.card { background: white; padding: 18px; margin: 14px 0; border-radius: 18px;
        border: 1px solid var(--ligne); box-shadow: 0 6px 18px #0f172a0d; overflow-x: auto; }
.card h2 { margin: 0 0 12px; font-size: 1.12em; color: var(--bleu); }
.card h3 { margin: 0 0 8px; }
label { font-weight: 600; font-size: 14px; color: #334155; display: block; margin-top: 6px; }
input, select, button { padding: 13px 14px; margin: 6px 0; width: 100%; border-radius: 12px; font-size: 16px; font-family: inherit; }
input, select { border: 1px solid #cbd5e1; background: #f8fafc; }
input:focus, select:focus { outline: 3px solid #bfdbfe; border-color: var(--bleu2); background: white; }
button { background: linear-gradient(135deg, var(--bleu), var(--bleu2)); color: white; border: 0;
         font-weight: 700; cursor: pointer; box-shadow: 0 4px 12px #2563eb40; }
button:active { transform: scale(.98); }
a { color: var(--bleu2); }
table { width: 100%; border-collapse: collapse; background: white; }
th { font-size: 12px; text-transform: uppercase; letter-spacing: .6px; color: var(--gris); }
td, th { padding: 9px 8px; border-bottom: 1px solid var(--ligne); text-align: left; }
tr:nth-child(even) td { background: #f8fafc; }
main > a:first-child { display: inline-block; padding: 8px 14px; background: #dbeafe; border-radius: 999px;
                       text-decoration: none; font-weight: 600; font-size: 14px; margin-top: 6px; }
.stats { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin: 14px 0; }
.stat { background: white; border-radius: 16px; padding: 14px 16px; border: 1px solid var(--ligne);
        border-left: 6px solid var(--bleu2); box-shadow: 0 6px 18px #0f172a0d; }
.stat small { display: block; color: var(--gris); font-size: 12px; text-transform: uppercase; letter-spacing: .5px; }
.stat b { font-size: 1.35em; color: var(--texte); word-break: break-word; }
.stat.vert { border-left-color: var(--vert); }
.stat.rouge { border-left-color: var(--rouge); }
.stat.orange { border-left-color: var(--orange); }
.alerte { background: #fef2f2; border: 1px solid #fecaca; border-radius: 16px; padding: 14px 16px; margin: 14px 0; color: #991b1b; }
.alerte h3 { margin: 0 0 6px; color: #b91c1c; }
.actions { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin: 14px 0; }
.actions a { display: block; text-align: center; text-decoration: none; font-weight: 700; color: var(--bleu);
             background: white; border: 1px solid var(--ligne); border-radius: 16px; padding: 18px 8px;
             box-shadow: 0 6px 18px #0f172a0d; }
.actions a span { display: block; font-size: 1.8em; margin-bottom: 4px; }
.actions a:active { transform: scale(.97); }
/* CORRECTION AFFICHAGE MOBILE */

html, body {
    width: 100%;
    max-width: 100%;
    overflow-x: hidden;
}

nav {
    display: flex;
    flex-wrap: nowrap;
    overflow-x: auto;
    white-space: nowrap;
    gap: 10px;
    padding: 10px;
    -webkit-overflow-scrolling: touch;
}

nav a, nav button {
    flex-shrink: 0;
}

main {
    width: 100%;
    max-width: 1200px;
    margin: auto;
    box-sizing: border-box;
}

.stats {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
}

.stat {
    min-width: 0;
    box-sizing: border-box;
}

@media (max-width: 400px) {
    .stats {
        grid-template-columns: 1fr;
    }
}
</style>
{% if session.get('ok') %}
<nav class="menu">
  <a href="/" class="{% if request.path == '/' %}actif{% endif %}">&#127968; Accueil</a>
  <a href="/produits" class="{% if request.path.startswith('/produits') %}actif{% endif %}">&#128230; Produits</a>
  <a href="/ventes" class="{% if request.path.startswith('/ventes') %}actif{% endif %}">&#128722; Ventes</a>
  <a href="/clients" class="{% if request.path.startswith('/clients') %}actif{% endif %}">&#128101; Clients</a>
  <a href="/dettes" class="{% if request.path.startswith('/dettes') %}actif{% endif %}">&#128179; Dettes</a>
  <a href="/finances" class="{% if request.path.startswith('/finances') %}actif{% endif %}">&#128176; Finances</a>
  <a href="/boutiques" class="{% if request.path.startswith('/boutiques') %}actif{% endif %}">&#127978; Boutiques</a>
  <a href="/deconnexion" class="sortie">&#128682; Quitter</a>
</nav>
{% endif %}
"""


# TABLEAU DE BORD
@app.route("/ancien")
def accueil():
    return render_template_string(STYLE + """
    <header>
        <h1>CEDRICK BUSINESS</h1>
        <p>Votre gestion commerciale simplifiée</p>
    </header>
    <main>
        <h2>Tableau de bord</h2>

        <div class="card">
            <h3>Bienvenue !</h3>
            <p>Votre application est opérationnelle.</p>
        </div>

        <div class="card">
            <h3>Produits et stocks</h3>
            <a href="/produits">Gérer mes produits</a>
        </div>

        <div class="card">
            <h3>Gestion des clients</h3>
            <a href="/clients">Gérer mes clients</a>
        </div>

        <div class="card">
            <h3>Ventes</h3>
            <a href="/ventes">Enregistrer une vente</a>
        </div>

        <div class="card">
            <h3>Finances</h3>
            <a href="/finances">Bénéfices et dépenses</a>
        </div>
    </main>
    """)


@app.route("/")
def accueil_complet():
    c = connecter()
    cur = c.cursor()
    cur.execute("SELECT COUNT(*) FROM produits")
    nb_produits = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM clients")
    nb_clients = cur.fetchone()[0]
    cur.execute("""SELECT COALESCE(SUM(quantite*prix_unitaire),0)
        FROM ventes WHERE date(date_vente)=date('now')""")
    ventes_jour = cur.fetchone()[0]
    cur.execute("""SELECT COALESCE(SUM(COALESCE(montant_paye, quantite*prix_unitaire)),0)
        FROM ventes WHERE date(date_vente)=date('now')""")
    encaisse_jour = cur.fetchone()[0]
    cur.execute("""SELECT COALESCE(SUM(quantite*prix_unitaire
        - COALESCE(montant_paye, quantite*prix_unitaire)),0) FROM ventes""")
    a_recevoir = cur.fetchone()[0]
    cur.execute("""SELECT COALESCE(SUM(quantite*prix_unitaire),0) FROM ventes
        WHERE strftime('%Y-%m', date_vente)=strftime('%Y-%m','now')""")
    ventes_mois = cur.fetchone()[0]
    cur.execute("""SELECT nom, quantite FROM produits
        WHERE quantite <= 5 ORDER BY quantite""")
    alertes = cur.fetchall()
    cur.execute("""SELECT p.nom, v.quantite, v.quantite*v.prix_unitaire,
        COALESCE(cl.nom,'-'), v.date_vente
        FROM ventes v JOIN produits p ON p.id = v.produit_id
        LEFT JOIN clients cl ON cl.id = v.client_id
        ORDER BY v.id DESC LIMIT 5""")
    recentes = cur.fetchall()
    c.close()
    return render_template_string(STYLE + """
    <header><h1>CEDRICK BUSINESS</h1>
    <p>Votre gestion commerciale simplifiée</p></header>
    <main>
        <h2>Tableau de bord</h2>

        <div class="stats">
            <div class="stat"><small>Ventes du jour</small>
                <b>{{ '{:,.0f}'.format(vj).replace(',', ' ') }}</b></div>
            <div class="stat vert"><small>Encaissé aujourd'hui</small>
                <b>{{ '{:,.0f}'.format(ej).replace(',', ' ') }}</b></div>
            <div class="stat rouge"><small>Reste à recevoir</small>
                <b>{{ '{:,.0f}'.format(ar).replace(',', ' ') }}</b></div>
            <div class="stat orange"><small>Ventes du mois</small>
                <b>{{ '{:,.0f}'.format(vm).replace(',', ' ') }}</b></div>
            <div class="stat"><small>Produits</small><b>{{ np }}</b></div>
            <div class="stat"><small>Clients</small><b>{{ nc }}</b></div>
        </div>

        {% if alertes %}
        <div class="alerte">
            <h3>&#9888; Stock faible</h3>
            {% for a in alertes %}
            <div>{{ a[0] }} : <strong>{{ a[1] }}</strong> restant(s)</div>
            {% endfor %}
        </div>
        {% endif %}

        <div class="actions">
            <a href="/ventes"><span>&#128722;</span>Nouvelle vente</a>
            <a href="/produits"><span>&#128230;</span>Produits</a>
            <a href="/clients"><span>&#128101;</span>Clients</a>
            <a href="/dettes"><span>&#128179;</span>Dettes</a>
            <a href="/finances"><span>&#128176;</span>Finances</a>
            <a href="/deconnexion"><span>&#128682;</span>Quitter</a>
        </div>

        <div class="card">
            <h2>Dernières ventes</h2>
            <table>
                <tr><th>Produit</th><th>Qté</th><th>Total</th><th>Client</th></tr>
                {% for r in recentes %}
                <tr>
                    <td>{{ r[0] }}</td>
                    <td>{{ r[1] }}</td>
                    <td>{{ '{:,.0f}'.format(r[2]).replace(',', ' ') }}</td>
                    <td>{{ r[3] }}</td>
                </tr>
                {% endfor %}
            </table>
            {% if not recentes %}<p>Aucune vente pour le moment.</p>{% endif %}
        </div>
    </main>
    """, vj=ventes_jour, ej=encaisse_jour, ar=a_recevoir, vm=ventes_mois,
       np=nb_produits, nc=nb_clients, alertes=alertes, recentes=recentes)


# MODULE PRODUITS
@app.route("/produits", methods=["GET", "POST"])
def produits():
    message = ""

    if request.method == "POST":
        try:
            nom = request.form["nom"].strip()
            achat = float(request.form["achat"])
            vente = float(request.form["vente"])
            quantite = int(request.form["quantite"])

            if not nom or achat <= 0 or vente <= 0 or quantite < 0:
                raise ValueError

            connexion = connecter()
            curseur = connexion.cursor()
            curseur.execute("""
                INSERT INTO produits (nom, prix_achat, prix_vente, quantite)
                VALUES (?, ?, ?, ?)
            """, (nom, achat, vente, quantite))
            connexion.commit()
            connexion.close()

            return redirect(url_for("produits"))

        except (ValueError, KeyError):
            message = "Vérifiez les informations saisies."

    connexion = connecter()
    curseur = connexion.cursor()
    curseur.execute("""
        SELECT id, nom, prix_achat, prix_vente, quantite
        FROM produits ORDER BY id DESC
    """)
    liste = curseur.fetchall()
    connexion.close()

    return render_template_string(STYLE + """
    <header>
        <h1>CEDRICK BUSINESS</h1>
        <p>Gestion des produits et des stocks</p>
    </header>

    <main>
        <a href="/">&larr; Tableau de bord</a>

        <div class="card">
            <h2>Ajouter un produit</h2>
            <p style="color:red">{{ message }}</p>

            <form method="POST">
                <label>Nom du produit</label>
                <input name="nom" required>

                <label>Prix d'achat</label>
                <input name="achat" type="number" step="0.01" min="0.01" required>

                <label>Prix de vente</label>
                <input name="vente" type="number" step="0.01" min="0.01" required>

                <label>Quantité</label>
                <input name="quantite" type="number" min="0" required>

                <button>Enregistrer le produit</button>
            </form>
        </div>

        <div class="card">
            <h2>Mes produits</h2>
            <table>
                <tr>
                    <th>Produit</th>
                    <th>Prix vente</th>
                    <th>Stock</th>
                    <th>Actions</th>
                </tr>
                {% for p in liste %}
                <tr>
                    <td>{{ p[1] }}</td>
                    <td>{{ p[3] }}</td>
                    <td>{{ p[4] }}</td>
                    <td>
                        <a href="/produits/modifier/{{ p[0] }}">Modifier</a>
                        <form method="POST" action="/produits/supprimer/{{ p[0] }}" style="display:inline" onsubmit="return confirm('Supprimer ce produit ?')">
                            <button style="width:auto;padding:6px 10px;background:#dc2626">X</button>
                        </form>
                    </td>
                </tr>
                {% endfor %}
            </table>
            <p>Total produits : {{ liste|length }}</p>
        </div>
    </main>
    """, liste=liste, message=message)


# MODULE VENTES
@app.route("/ventes", methods=["GET", "POST"])
def ventes():
    message = ""
    if request.args.get("ok"):
        message = "Vente enregistrée avec succès !"

    connexion = connecter()
    curseur = connexion.cursor()

    if request.method == "POST":
        try:
            produit_id = int(request.form["produit_id"])
            quantite = int(request.form["quantite"])
            client_txt = request.form.get("client_id", "")
            client_id = int(client_txt) if client_txt else None
            if quantite <= 0:
                raise ValueError

            curseur.execute("""
                SELECT nom, prix_achat, prix_vente, quantite
                FROM produits WHERE id = ?
            """, (produit_id,))
            produit = curseur.fetchone()
            if produit is None:
                raise ValueError

            nom, achat, vente, stock = produit
            total = quantite * vente
            paye_txt = request.form.get("montant_paye", "").strip()
            paye = float(paye_txt) if paye_txt else total

            if paye < 0 or paye > total:
                message = "Le montant payé doit être entre 0 et le total."
            elif paye < total and client_id is None:
                message = "Choisissez un client pour une vente à crédit."
            elif quantite > stock:
                message = "Stock insuffisant !"
            else:
                curseur.execute("""
                    INSERT INTO ventes (produit_id, quantite, prix_unitaire, client_id, montant_paye)
                    VALUES (?, ?, ?, ?, ?)
                """, (produit_id, quantite, vente, client_id, paye))
                curseur.execute("""
                    UPDATE produits SET quantite = quantite - ?
                    WHERE id = ?
                """, (quantite, produit_id))
                connexion.commit()
                connexion.close()
                return redirect(url_for("ventes", ok=1))

        except (ValueError, KeyError):
            connexion.rollback()
            message = "Veuillez vérifier les informations."
        except Exception:
            connexion.rollback()
            message = "Erreur lors de l'enregistrement."

    curseur.execute("""
        SELECT id, nom, prix_vente, quantite
        FROM produits WHERE quantite > 0 ORDER BY nom
    """)
    liste = curseur.fetchall()

    curseur.execute("SELECT id, nom FROM clients ORDER BY nom")
    clients_liste = curseur.fetchall()

    curseur.execute("""
        SELECT p.nom, v.quantite, v.quantite * v.prix_unitaire,
               COALESCE(cl.nom, '-'),
               v.quantite * v.prix_unitaire - COALESCE(v.montant_paye, v.quantite * v.prix_unitaire),
               v.date_vente
        FROM ventes v
        JOIN produits p ON p.id = v.produit_id
        LEFT JOIN clients cl ON cl.id = v.client_id
        ORDER BY v.id DESC
        LIMIT 30
    """)
    historique = curseur.fetchall()
    connexion.close()

    return render_template_string(STYLE + """
    <header>
        <h1>CEDRICK BUSINESS</h1>
        <p>Enregistrement des ventes</p>
    </header>

    <main>
        <a href="/">&larr; Tableau de bord</a>

        <div class="card">
            <h2>Nouvelle vente</h2>
            <p style="color:red">{{ message }}</p>

            <form method="POST">
                <label>Produit</label>
                <select name="produit_id" required>
                    {% for p in liste %}
                    <option value="{{ p[0] }}">
                        {{ p[1] }} - {{ p[2] }} (stock : {{ p[3] }})
                    </option>
                    {% endfor %}
                </select>

                <label>Quantité</label>
                <input name="quantite" type="number" min="1" required>

                <label>Paiement</label>
            <div style="display:flex;gap:10px;margin:6px 0 12px">
                <label style="flex:1;border:2px solid #4a7c59;border-radius:14px;padding:12px;text-align:center;font-weight:700"><input type="radio" name="mode" value="paye" checked onchange="majPaiement()" style="width:auto"> Pay&eacute;</label>
                <label style="flex:1;border:2px solid #d97a3a;border-radius:14px;padding:12px;text-align:center;font-weight:700"><input type="radio" name="mode" value="credit" onchange="majPaiement()" style="width:auto"> &Agrave; cr&eacute;dit</label>
            </div>

            <label>Client (obligatoire pour un cr&eacute;dit)</label>
            <select name="client_id" id="client-sel" oninvalid="this.setCustomValidity('Choisissez le client qui doit cet argent')" onchange="this.setCustomValidity('')">
                <option value="" id="opt-vide">Vente comptoir (sans client)</option>
                {% for c in clients_liste %}
                <option value="{{ c[0] }}">{{ c[1] }}</option>
                {% endfor %}
            </select>

            <a href="/clients" style="display:inline-block;margin:8px 0 4px;font-weight:700;color:#4a7c59">+ Nouveau client</a>
            <div id="bloc-credit" style="display:none">
                <label>Avance vers&eacute;e (laisser vide si 0)</label>
                <input id="avance" type="number" step="0.01" min="0">
            </div>

            <input type="hidden" name="montant_paye" id="mp" value="">
            <script>
            function majPaiement() {
                var c = document.querySelector('input[name=mode]:checked').value === 'credit';
                document.getElementById('bloc-credit').style.display = c ? 'block' : 'none';
                document.getElementById('client-sel').required = c;
                document.getElementById('opt-vide').textContent = c ? '-- Choisir le client --' : 'Vente comptoir (sans client)';
                document.getElementById('client-sel').setCustomValidity('');
            }
            document.getElementById('client-sel').form.addEventListener('submit', function () {
                var c = document.querySelector('input[name=mode]:checked').value === 'credit';
                var a = document.getElementById('avance').value;
                document.getElementById('mp').value = c ? (a === '' ? '0' : a) : '';
            });
            </script>

                <button type="submit">Enregistrer la vente</button>
            </form>
        </div>

        <div class="card">
            <h2>Historique des ventes</h2>
            <table>
                <tr>
                    <th>Produit</th>
                    <th>Qté</th>
                    <th>Total</th>
                    <th>Client</th>
                    <th>Reste</th>
                    <th>Date</th>
                </tr>
                {% for h in historique %}
                <tr>
                    <td>{{ h[0] }}</td>
                    <td>{{ h[1] }}</td>
                    <td>{{ "%.2f"|format(h[2]) }}</td>
                    <td>{{ h[3] }}</td>
                    <td>{{ "%.2f"|format(h[4]) }}</td>
                    <td>{{ h[5] }}</td>
                </tr>
                {% endfor %}
            </table>
        </div>
    </main>
    """, liste=liste, clients_liste=clients_liste, historique=historique, message=message)


# MODULE DETTES
@app.route("/dettes", methods=["GET", "POST"])
def dettes():
    c = connecter()
    cur = c.cursor()

    if request.method == "POST":
        try:
            vente_id = int(request.form["vente_id"])
            montant = float(request.form["montant"])
            cur.execute("""
                SELECT quantite * prix_unitaire,
                       COALESCE(montant_paye, quantite * prix_unitaire)
                FROM ventes WHERE id = ?
            """, (vente_id,))
            r = cur.fetchone()
            if r and montant > 0 and montant <= (r[0] - r[1]) + 0.001:
                cur.execute("""
                    UPDATE ventes
                    SET montant_paye = COALESCE(montant_paye, quantite * prix_unitaire) + ?
                    WHERE id = ?
                """, (montant, vente_id))
                c.commit()
        except (ValueError, KeyError):
            pass
        c.close()
        return redirect(url_for("dettes"))

    cur.execute("""
        SELECT v.id, cl.nom, cl.telephone, p.nom,
               v.quantite * v.prix_unitaire,
               COALESCE(v.montant_paye, v.quantite * v.prix_unitaire),
               v.date_vente
        FROM ventes v
        JOIN clients cl ON cl.id = v.client_id
        JOIN produits p ON p.id = v.produit_id
        WHERE v.quantite * v.prix_unitaire
              - COALESCE(v.montant_paye, v.quantite * v.prix_unitaire) > 0.001
        ORDER BY v.id DESC
    """)
    liste = cur.fetchall()
    c.close()
    total_du = sum(r[4] - r[5] for r in liste)

    return render_template_string(STYLE + """
    <header>
        <h1>CEDRICK BUSINESS</h1>
        <p>Dettes des clients</p>
    </header>
    <main>
        <a href="/">&larr; Tableau de bord</a>

        <div class="card">
            <h2>Total dû : {{ "%.2f"|format(total_du) }}</h2>
        </div>

        <div class="card">
            <h2>Ventes à crédit</h2>
            <table>
                <tr>
                    <th>Client</th>
                    <th>Produit</th>
                    <th>Reste</th>
                    <th>Paiement</th>
                </tr>
                {% for d in liste %}
                <tr>
                    <td>{{ d[1] }}<br><small>{{ d[2] or '' }}</small></td>
                    <td>{{ d[3] }}</td>
                    <td>{{ "%.2f"|format(d[4] - d[5]) }}</td>
                    <td>
                        <form method="POST">
                            <input type="hidden" name="vente_id" value="{{ d[0] }}">
                            <input name="montant" type="number" step="0.01" min="0.01" placeholder="Montant" required style="width:110px">
                            <button style="width:auto;padding:8px 12px">Payer</button>
                        </form>
                    </td>
                </tr>
                {% endfor %}
            </table>
            {% if not liste %}<p>Aucune dette en cours.</p>{% endif %}
        </div>
    </main>
    """, liste=liste, total_du=total_du)


# MODULE FINANCES
@app.route("/finances", methods=["GET", "POST"])
def finances():
    message = ""

    connexion = connecter()
    curseur = connexion.cursor()

    curseur.execute("""
        CREATE TABLE IF NOT EXISTS depenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            montant REAL NOT NULL,
            date_depense TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    connexion.commit()

    if request.method == "POST":
        try:
            description = request.form["description"].strip()
            montant = float(request.form["montant"])
            if not description or montant <= 0:
                raise ValueError
            curseur.execute("""
                INSERT INTO depenses (description, montant)
                VALUES (?, ?)
            """, (description, montant))
            connexion.commit()
            connexion.close()
            return redirect(url_for("finances"))
        except (ValueError, KeyError):
            message = "Vérifiez les informations saisies."

    curseur.execute("SELECT COALESCE(SUM(quantite * prix_unitaire), 0) FROM ventes")
    vendu = curseur.fetchone()[0]

    curseur.execute("""
        SELECT COALESCE(SUM(COALESCE(montant_paye, quantite * prix_unitaire)), 0)
        FROM ventes
    """)
    encaisse = curseur.fetchone()[0]

    a_recevoir = vendu - encaisse

    curseur.execute("""
        SELECT COALESCE(SUM(v.quantite * p.prix_achat), 0)
        FROM ventes v JOIN produits p ON p.id = v.produit_id
    """)
    cout = curseur.fetchone()[0]

    curseur.execute("SELECT COALESCE(SUM(montant), 0) FROM depenses")
    total_depenses = curseur.fetchone()[0]

    curseur.execute("""
        SELECT COALESCE(SUM(quantite * prix_unitaire), 0) FROM ventes
        WHERE date(date_vente) = date('now')
    """)
    ca_jour = curseur.fetchone()[0]

    curseur.execute("""
        SELECT COALESCE(SUM(quantite * prix_unitaire), 0) FROM ventes
        WHERE strftime('%Y-%m', date_vente) = strftime('%Y-%m', 'now')
    """)
    ca_mois = curseur.fetchone()[0]

    net_theorique = vendu - cout - total_depenses
    net_reel = encaisse - cout - total_depenses

    curseur.execute("""
        SELECT description, montant, date_depense, id
        FROM depenses ORDER BY id DESC LIMIT 30
    """)
    historique = curseur.fetchall()
    connexion.close()

    return render_template_string(STYLE + """
    <header>
        <h1>CEDRICK BUSINESS</h1>
        <p>Gestion financière</p>
    </header>

    <main>
        <a href="/">&larr; Tableau de bord</a>

        <div class="card">
            <h2>Résumé financier</h2>

            <p>Total des ventes :
            <strong>{{ "%.2f"|format(vendu) }}</strong></p>

            <p>Argent encaissé :
            <strong>{{ "%.2f"|format(encaisse) }}</strong></p>

            <p>Reste à recevoir (dettes) :
            <strong style="color:#dc2626">{{ "%.2f"|format(arecevoir) }}</strong>
            &nbsp;<a href="/dettes">Voir</a></p>

            <hr>

            <p>Coût des marchandises vendues : {{ "%.2f"|format(cout) }}</p>
            <p>Total des dépenses : {{ "%.2f"|format(depenses) }}</p>
            <p>Bénéfice net sur les ventes : {{ "%.2f"|format(net_th) }}</p>

            <hr>

            <h2>Bénéfice net encaissé : {{ "%.2f"|format(net_re) }}</h2>
            <p><small>Calculé uniquement avec l'argent réellement reçu.</small></p>
        </div>

        <div class="card">
            <h2>Performance</h2>
            <p>Ventes du jour : {{ "%.2f"|format(jour) }}</p>
            <p>Ventes du mois : {{ "%.2f"|format(mois) }}</p>
        </div>

        <div class="card">
            <h2>Enregistrer une dépense</h2>
            <p style="color:red">{{ message }}</p>

            <form method="POST">
                <label>Description</label>
                <input name="description" placeholder="Exemple : Transport" required>

                <label>Montant</label>
                <input name="montant" type="number" step="0.01" min="0.01" required>

                <button type="submit">Enregistrer la dépense</button>
            </form>
        </div>

        <div class="card">
            <h2>Historique des dépenses</h2>

            <table>
                <tr>
                    <th>Description</th>
                    <th>Montant</th>
                    <th>Date</th>
                    <th>Actions</th>
                </tr>
                {% for d in historique %}
                <tr>
                    <td>{{ d[0] }}</td>
                    <td>{{ "%.2f"|format(d[1]) }}</td>
                    <td>{{ d[2] }}</td>
                    <td>
                        <a href="/depenses/modifier/{{ d[3] }}">Modifier</a>
                        <form method="POST" action="/depenses/supprimer/{{ d[3] }}" style="display:inline" onsubmit="return confirm('Supprimer cette dépense ?')">
                            <button style="width:auto;padding:6px 10px;background:#dc2626">X</button>
                        </form>
                    </td>
                </tr>
                {% endfor %}
            </table>

            <p>Nombre de dépenses : {{ historique|length }}</p>
        </div>
    </main>
    """,
    vendu=vendu,
    encaisse=encaisse,
    arecevoir=a_recevoir,
    cout=cout,
    depenses=total_depenses,
    net_th=net_theorique,
    net_re=net_reel,
    jour=ca_jour,
    mois=ca_mois,
    historique=historique,
    message=message)


# MODULE CLIENTS
@app.route("/clients", methods=["GET", "POST"])
def clients():
    message = ""

    connexion = connecter()
    curseur = connexion.cursor()

    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        telephone = request.form.get("telephone", "").strip()
        adresse = request.form.get("adresse", "").strip()

        if nom:
            curseur.execute("""
                INSERT INTO clients (nom, telephone, adresse)
                VALUES (?, ?, ?)
            """, (nom, telephone, adresse))
            connexion.commit()
            connexion.close()
            return redirect(url_for("clients"))

        message = "Le nom du client est obligatoire."

    curseur.execute("""
        SELECT id, nom, telephone, adresse
        FROM clients ORDER BY id DESC
    """)
    liste = curseur.fetchall()
    connexion.close()

    return render_template_string(STYLE + """
    <header>
        <h1>CEDRICK BUSINESS</h1>
        <p>Gestion des clients</p>
    </header>

    <main>
        <a href="/">&larr; Tableau de bord</a>

        <div class="card">
            <h2>Ajouter un client</h2>
            <p style="color:red">{{ message }}</p>

            <form method="POST">
                <label>Nom du client</label>
                <input name="nom" required>

                <label>Téléphone</label>
                <input name="telephone">

                <label>Adresse</label>
                <input name="adresse">

                <button type="submit">Enregistrer le client</button>
            </form>
        </div>

        <div class="card">
            <h2>Liste des clients</h2>

            <table>
                <tr>
                    <th>Nom</th>
                    <th>Téléphone</th>
                    <th>Adresse</th>
                    <th>Actions</th>
                </tr>
                {% for c in liste %}
                <tr>
                    <td>{{ c[1] }}</td>
                    <td>{{ c[2] }}</td>
                    <td>{{ c[3] }}</td>
                    <td>
                        <a href="/clients/modifier/{{ c[0] }}">Modifier</a>
                        <form method="POST" action="/clients/supprimer/{{ c[0] }}" style="display:inline" onsubmit="return confirm('Supprimer ce client ?')">
                            <button style="width:auto;padding:6px 10px;background:#dc2626">X</button>
                        </form>
                    </td>
                </tr>
                {% endfor %}
            </table>

            <p>Total clients : {{ liste|length }}</p>
        </div>
    </main>
    """, liste=liste, message=message)


# MODIFIER / SUPPRIMER UN PRODUIT
@app.route("/produits/supprimer/<int:id>", methods=["POST"])
def produit_supprimer(id):
    c = connecter()
    cur = c.cursor()
    cur.execute("SELECT COUNT(*) FROM ventes WHERE produit_id = ?", (id,))
    if cur.fetchone()[0] == 0:
        cur.execute("DELETE FROM produits WHERE id = ?", (id,))
        c.commit()
    c.close()
    return redirect(url_for("produits"))


@app.route("/produits/modifier/<int:id>", methods=["GET", "POST"])
def produit_modifier(id):
    message = ""
    c = connecter()
    cur = c.cursor()
    if request.method == "POST":
        try:
            nom = request.form["nom"].strip()
            achat = float(request.form["achat"])
            vente = float(request.form["vente"])
            qte = int(request.form["quantite"])
            if not nom or achat <= 0 or vente <= 0 or qte < 0:
                raise ValueError
            cur.execute("""UPDATE produits
                SET nom=?, prix_achat=?, prix_vente=?, quantite=?
                WHERE id=?""", (nom, achat, vente, qte, id))
            c.commit()
            c.close()
            return redirect(url_for("produits"))
        except (ValueError, KeyError):
            message = "Vérifiez les informations saisies."
    cur.execute("""SELECT nom, prix_achat, prix_vente, quantite
        FROM produits WHERE id = ?""", (id,))
    p = cur.fetchone()
    c.close()
    if p is None:
        return redirect(url_for("produits"))
    return render_template_string(STYLE + """
    <header><h1>CEDRICK BUSINESS</h1>
    <p>Modifier le produit</p></header>
    <main>
        <a href="/produits">&larr; Retour aux produits</a>
        <div class="card">
            <p style="color:red">{{ message }}</p>
            <form method="POST">
                <label>Nom du produit</label>
                <input name="nom" value="{{ p[0] }}" required>
                <label>Prix d'achat</label>
                <input name="achat" type="number" step="0.01" min="0.01" value="{{ p[1] }}" required>
                <label>Prix de vente</label>
                <input name="vente" type="number" step="0.01" min="0.01" value="{{ p[2] }}" required>
                <label>Quantité</label>
                <input name="quantite" type="number" min="0" value="{{ p[3] }}" required>
                <button type="submit">Enregistrer les modifications</button>
            </form>
        </div>
    </main>
    """, p=p, message=message)


# MODIFIER / SUPPRIMER UN CLIENT
@app.route("/clients/supprimer/<int:id>", methods=["POST"])
def client_supprimer(id):
    c = connecter()
    c.execute("DELETE FROM clients WHERE id = ?", (id,))
    c.commit()
    c.close()
    return redirect(url_for("clients"))


@app.route("/clients/modifier/<int:id>", methods=["GET", "POST"])
def client_modifier(id):
    message = ""
    c = connecter()
    cur = c.cursor()
    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        tel = request.form.get("telephone", "").strip()
        adr = request.form.get("adresse", "").strip()
        if nom:
            cur.execute("UPDATE clients SET nom=?, telephone=?, adresse=? WHERE id=?", (nom, tel, adr, id))
            c.commit()
            c.close()
            return redirect(url_for("clients"))
        message = "Le nom du client est obligatoire."
    cur.execute("SELECT nom, telephone, adresse FROM clients WHERE id = ?", (id,))
    p = cur.fetchone()
    c.close()
    if p is None:
        return redirect(url_for("clients"))
    return render_template_string(STYLE + """
    <header><h1>CEDRICK BUSINESS</h1>
    <p>Modifier le client</p></header>
    <main>
        <a href="/clients">&larr; Retour aux clients</a>
        <div class="card">
            <p style="color:red">{{ message }}</p>
            <form method="POST">
                <label>Nom du client</label>
                <input name="nom" value="{{ p[0] or '' }}" required>
                <label>Téléphone</label>
                <input name="telephone" value="{{ p[1] or '' }}">
                <label>Adresse</label>
                <input name="adresse" value="{{ p[2] or '' }}">
                <button type="submit">Enregistrer les modifications</button>
            </form>
        </div>
    </main>
    """, p=p, message=message)


# MODIFIER / SUPPRIMER UNE DEPENSE
@app.route("/depenses/supprimer/<int:id>", methods=["POST"])
def depense_supprimer(id):
    c = connecter()
    c.execute("DELETE FROM depenses WHERE id = ?", (id,))
    c.commit()
    c.close()
    return redirect(url_for("finances"))


@app.route("/depenses/modifier/<int:id>", methods=["GET", "POST"])
def depense_modifier(id):
    message = ""
    c = connecter()
    cur = c.cursor()
    if request.method == "POST":
        try:
            desc = request.form["description"].strip()
            montant = float(request.form["montant"])
            if not desc or montant <= 0:
                raise ValueError
            cur.execute("UPDATE depenses SET description=?, montant=? WHERE id=?", (desc, montant, id))
            c.commit()
            c.close()
            return redirect(url_for("finances"))
        except (ValueError, KeyError):
            message = "Vérifiez les informations saisies."
    cur.execute("SELECT description, montant FROM depenses WHERE id = ?", (id,))
    d = cur.fetchone()
    c.close()
    if d is None:
        return redirect(url_for("finances"))
    return render_template_string(STYLE + """
    <header><h1>CEDRICK BUSINESS</h1>
    <p>Modifier la dépense</p></header>
    <main>
        <a href="/finances">&larr; Retour aux finances</a>
        <div class="card">
            <p style="color:red">{{ message }}</p>
            <form method="POST">
                <label>Description</label>
                <input name="description" value="{{ d[0] }}" required>
                <label>Montant</label>
                <input name="montant" type="number" step="0.01" min="0.01" value="{{ d[1] }}" required>
                <button type="submit">Enregistrer les modifications</button>
            </form>
        </div>
    </main>
    """, d=d, message=message)


# CONNEXION
@app.route("/connexion", methods=["GET", "POST"])
def page_connexion():
    message = ""
    if not os.path.exists("motdepasse.txt"):
        message = "Mot de passe non défini. Lancez : python3 definir_mdp.py"
    elif request.method == "POST":
        h = open("motdepasse.txt").read().strip()
        if check_password_hash(h, request.form.get("mdp", "").strip()):
            session["ok"] = True
            session.permanent = True
            return redirect(url_for("accueil_complet"))
        time.sleep(1)
        message = "Mot de passe incorrect."
    return render_template_string(STYLE + """
    <header><h1>CEDRICK BUSINESS</h1>
    <p>Connexion</p></header>
    <main>
        <div class="card">
            <p style="color:red">{{ message }}</p>
            <form method="POST">
                <label>Mot de passe</label>
                <input name="mdp" type="password" required autofocus>
                <button type="submit">Se connecter</button>
            </form>
        </div>
    </main>
    """, message=message)


@app.route("/deconnexion")
def deconnexion_page():
    session.clear()
    return redirect(url_for("page_connexion"))
# PORTFOLIO COMMERCIAL
@app.route("/portfolio")
def portfolio():
    return render_template("portfolio.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

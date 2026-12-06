import json, os, sqlite3, sys
from flask import Blueprint, session, request, redirect, render_template_string

bp = Blueprint("boutiques", __name__)
DOSSIER = os.path.dirname(os.path.abspath(__file__))
FICHIER = os.path.join(DOSSIER, "boutiques.json")


def lire():
    try:
        with open(FICHIER, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return [{"id": 1, "nom": "Boutique principale", "fichier": "cedrick.db"}]


def ecrire(liste):
    with open(FICHIER, "w", encoding="utf-8") as f:
        json.dump(liste, f, ensure_ascii=False, indent=2)


def active():
    liste = lire()
    bid = session.get("boutique_id", 1)
    for b in liste:
        if b["id"] == bid:
            return b
    return liste[0]


def creer_base(nom_fichier):
    src = sqlite3.connect("cedrick.db")
    dst = sqlite3.connect(nom_fichier)
    req = "SELECT sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND sql IS NOT NULL"
    for (sql,) in src.execute(req):
        dst.execute(sql)
    dst.commit()
    src.close()
    dst.close()


def _style():
    for nom in ("__main__", "app"):
        m = sys.modules.get(nom)
        if m is not None and hasattr(m, "STYLE"):
            return m.STYLE
    return ""


@bp.route("/boutiques")
def liste_boutiques():
    if not session.get("ok"):
        return redirect("/connexion")
    return render_template_string(_style() + """
    <header><h1>Boutiques</h1></header>
    <main>
      {% for b in liste %}
      <div class="card">
        <h3>{{ b.nom }}{% if b.id == actif %} (active){% endif %}</h3>
        {% if b.id != actif %}
          <a href="/boutiques/choisir/{{ b.id }}">Ouvrir cette boutique</a>
        {% else %}
          <p>Boutique active</p>
        {% endif %}
      </div>
      {% endfor %}
      <div class="card">
        <h3>Ajouter une boutique</h3>
        <form method="post" action="/boutiques/ajouter">
          <input name="nom" placeholder="Nom de la boutique" required>
          <button type="submit">Cr&eacute;er</button>
        </form>
      </div>
    </main>
    """, liste=lire(), actif=active()["id"])


@bp.route("/boutiques/choisir/<int:bid>")
def choisir(bid):
    if not session.get("ok"):
        return redirect("/connexion")
    if any(b["id"] == bid for b in lire()):
        session["boutique_id"] = bid
    return redirect("/")


@bp.route("/boutiques/ajouter", methods=["POST"])
def ajouter():
    if not session.get("ok"):
        return redirect("/connexion")
    nom = request.form.get("nom", "").strip()[:60]
    if nom:
        liste = lire()
        nouvel_id = max(b["id"] for b in liste) + 1
        fichier = "boutique_%d.db" % nouvel_id
        creer_base(fichier)
        liste.append({"id": nouvel_id, "nom": nom, "fichier": fichier})
        ecrire(liste)
    return redirect("/boutiques")

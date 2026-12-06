import os, time
from flask import Blueprint, session, request, redirect, render_template_string
from werkzeug.security import check_password_hash, generate_password_hash

bp = Blueprint("securite", __name__)
DOSSIER = os.path.dirname(os.path.abspath(__file__))
MDP_FILE = os.path.join(DOSSIER, "motdepasse.txt")
PIN_FILE = os.path.join(DOSSIER, "pin.txt")
DELAI_MIN = 5
DELAI = DELAI_MIN * 60
MAX_ESSAIS = 5


def pin_actif():
    return os.path.exists(PIN_FILE)


def lire_fichier(chemin):
    try:
        with open(chemin, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def hash_ok(h, saisi):
    try:
        return bool(h) and check_password_hash(h, (saisi or "").strip())
    except Exception:
        return False


def mdp_ok(saisi):
    return hash_ok(lire_fichier(MDP_FILE), saisi)


def garde():
    return None if session.get("ok") else redirect("/connexion")


@bp.route("/parametres/motdepasse", methods=["POST"])
def changer_mdp():
    r = garde()
    if r:
        return r
    f = request.form
    if not mdp_ok(f.get("actuel")):
        return redirect("/parametres?m=mdp_err")
    nouveau = f.get("nouveau", "").strip()
    if len(nouveau) < 6:
        return redirect("/parametres?m=mdp_court")
    if nouveau != f.get("confirmation", "").strip():
        return redirect("/parametres?m=mdp_diff")
    with open(MDP_FILE, "w", encoding="utf-8") as fh:
        fh.write(generate_password_hash(nouveau))
    return redirect("/parametres?m=mdp")


@bp.route("/parametres/pin", methods=["POST"])
def definir_pin():
    r = garde()
    if r:
        return r
    f = request.form
    if not mdp_ok(f.get("actuel")):
        return redirect("/parametres?m=mdp_err")
    pin = f.get("pin", "").strip()
    if not (len(pin) == 4 and pin.isascii() and pin.isdigit() and pin == f.get("confirmation", "").strip()):
        return redirect("/parametres?m=pin_err")
    with open(PIN_FILE, "w", encoding="utf-8") as fh:
        fh.write(generate_password_hash(pin))
    session["derniere"] = time.time()
    return redirect("/parametres?m=pin")


@bp.route("/parametres/pin/desactiver", methods=["POST"])
def desactiver_pin():
    r = garde()
    if r:
        return r
    if not mdp_ok(request.form.get("actuel")):
        return redirect("/parametres?m=mdp_err")
    if os.path.exists(PIN_FILE):
        os.remove(PIN_FILE)
    return redirect("/parametres?m=pin_off")


@bp.before_app_request
def verrou():
    if not session.get("ok") or not pin_actif():
        return None
    p = request.path
    if p in ("/verrouillage", "/deconnexion", "/connexion", "/favicon.ico") or p.startswith("/static"):
        return None
    maintenant = time.time()
    d = session.get("derniere")
    if d is None:
        session["derniere"] = maintenant
        return None
    if maintenant - d > DELAI:
        return redirect("/verrouillage")
    session["derniere"] = maintenant
    return None


LOCK = """<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Verrouill&eacute;</title>
<style>
* { box-sizing: border-box; margin: 0; }
body { font-family: Roboto, "Segoe UI", Arial, sans-serif; min-height: 100vh; background: linear-gradient(160deg, #4a7c59, #2f5a40); display: flex; align-items: center; justify-content: center; padding: 20px; }
.c { background: #fff; border-radius: 24px; padding: 28px 22px; width: 100%; max-width: 380px; text-align: center; color: #1d2b22; }
.ic { width: 64px; height: 64px; border-radius: 50%; background: #e3ede6; color: #2f5a40; display: flex; align-items: center; justify-content: center; margin: 0 auto 14px; }
h1 { font-size: 1.3em; }
p { color: #6b7280; margin: 6px 0 18px; }
input { width: 100%; padding: 16px; font-size: 1.6em; letter-spacing: 12px; text-align: center; border: 1.5px solid #d1d5db; border-radius: 12px; }
button { width: 100%; margin-top: 14px; padding: 15px; border: 0; border-radius: 12px; background: #2f5a40; color: #fff; font-size: 1.05em; font-weight: 700; }
.e { background: #fdecea; color: #b42318; border-radius: 10px; padding: 10px; margin-bottom: 12px; font-weight: 600; }
a { display: inline-block; margin-top: 18px; color: #6b7280; text-decoration: none; }
</style></head><body><div class="c">
<div class="ic"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg></div>
<h1>Application verrouill&eacute;e</h1><p>Entrez votre code &agrave; 4 chiffres</p>
{% if erreur %}<div class="e">{{ erreur }}</div>{% endif %}
<form method="post"><input name="pin" type="password" inputmode="numeric" pattern="[0-9]*" maxlength="4" autocomplete="off" autofocus required>
<button type="submit">D&eacute;verrouiller</button></form>
<a href="/deconnexion">Se d&eacute;connecter</a>
</div></body></html>"""


@bp.route("/verrouillage", methods=["GET", "POST"])
def verrouillage():
    if not session.get("ok"):
        return redirect("/connexion")
    if not pin_actif():
        return redirect("/")
    erreur = ""
    if request.method == "POST":
        if hash_ok(lire_fichier(PIN_FILE), request.form.get("pin", "")):
            session["derniere"] = time.time()
            session["essais_pin"] = 0
            return redirect("/")
        n = session.get("essais_pin", 0) + 1
        session["essais_pin"] = n
        if n >= MAX_ESSAIS:
            session.clear()
            return redirect("/connexion")
        erreur = "Code incorrect (%d essai(s) restant(s))." % (MAX_ESSAIS - n)
    return render_template_string(LOCK, erreur=erreur)

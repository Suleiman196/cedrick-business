import glob, json, os, sqlite3
from datetime import datetime
from flask import Blueprint, session, request, redirect, render_template_string
from boutiques import active, lire, ecrire
from securite import pin_actif, DELAI_MIN

bp = Blueprint("parametres", __name__)
DOSSIER = os.path.dirname(os.path.abspath(__file__))
FICHIER = os.path.join(DOSSIER, "parametres.json")
MESSAGES = {
    "mdp": "Mot de passe modifié.",
    "mdp_err": "Mot de passe actuel incorrect.",
    "mdp_court": "Le nouveau mot de passe doit avoir 6 caractères minimum.",
    "mdp_diff": "Les deux mots de passe ne correspondent pas.",
    "pin": "Code de verrouillage enregistré.",
    "pin_off": "Verrouillage désactivé.",
    "pin_err": "Code invalide : 4 chiffres, identiques dans les deux champs.",
    "refus": "Nom incorrect : rien n'a été supprimé.",
    "efface": "Données supprimées (une sauvegarde a été créée avant).",
    "profil": "Profil enregistré.",
    "taux": "Taux de change enregistré.",
    "coord": "Coordonnées enregistrées.",
    "sauv": "Sauvegarde terminée.",
    "vide": "Aucune base de données à sauvegarder.",
}


def profil():
    try:
        with open(FICHIER, encoding="utf-8") as f:
            p = json.load(f)
    except Exception:
        p = {}
    return {"nom": p.get("nom") or "BIN", "telephone": p.get("telephone", "")}


def nom_profil():
    return profil()["nom"]


def initiales(nom):
    mots = [m for m in nom.split() if m]
    return "".join(m[0] for m in mots[:2]).upper() or "?"


def garde():
    return None if session.get("ok") else redirect("/connexion")


def derniere_sauvegarde():
    dossier = os.path.join(DOSSIER, "sauvegardes")
    try:
        items = [os.path.join(dossier, x) for x in os.listdir(dossier)]
        if not items:
            return "aucune"
        t = max(os.path.getmtime(x) for x in items)
        return datetime.fromtimestamp(t).strftime("%d/%m/%Y à %H:%M")
    except Exception:
        return "aucune"


PAGE = """<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Param&egrave;tres</title>
<style>
* { box-sizing: border-box; margin: 0; }
body { font-family: Roboto, "Segoe UI", Arial, sans-serif; background: #f4f6f5; color: #1d2b22; padding-bottom: 110px; }
.top { background: linear-gradient(160deg, #4a7c59, #2f5a40); color: #fff; padding: 26px 16px 34px; border-radius: 0 0 24px 24px; }
.top h1 { font-size: 1.7em; }
.wrap { padding: 0 14px; margin-top: -14px; }
h3 { margin: 22px 4px 10px; font-size: 1.05em; }
.carte { background: #fff; border: 1px solid #e8ece9; border-radius: 20px; padding: 16px; margin-bottom: 12px; box-shadow: 0 2px 10px rgba(15,23,42,.05); }
.ok { background: #eaf6ee; color: #2f855a; font-weight: 700; border-radius: 14px; padding: 12px 14px; margin-bottom: 12px; }
.profil { display: flex; align-items: center; gap: 16px; }
.avatar { width: 62px; height: 62px; border-radius: 50%; background: #e3ede6; color: #2f5a40; font-size: 1.5em; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.id b { font-size: 1.15em; }
.id div { color: #6b7280; margin-top: 4px; }
.badge { background: #e3ede6; color: #2f5a40; border-radius: 20px; padding: 3px 10px; font-size: .8em; font-weight: 700; white-space: nowrap; }
details summary { font-weight: 700; color: #2f5a40; cursor: pointer; }
details form { margin-top: 12px; }
label { display: block; font-size: .85em; color: #4b5563; margin: 10px 0 6px; }
input { width: 100%; padding: 12px 14px; border: 1px solid #d1d5db; border-radius: 10px; font-size: 1em; }
button { width: 100%; margin-top: 14px; padding: 14px; border: 0; border-radius: 10px; background: #2f5a40; color: #fff; font-weight: 700; font-size: 1em; }
small { color: #6b7280; display: block; margin-top: 10px; }
.liste { padding: 4px 16px; }
.liste a { display: flex; justify-content: space-between; align-items: center; padding: 15px 0; border-bottom: 1px solid #f0f2f1; color: #1d2b22; text-decoration: none; font-weight: 600; }
.liste a:last-child { border-bottom: 0; }
.liste a span { color: #9ca3af; font-size: 1.4em; }
</style></head><body>
<div class="top"><h1>Param&egrave;tres</h1></div>
<div class="wrap">
{% if msg %}<div class="ok">{{ msg }}</div>{% endif %}

<div class="carte profil">
  <div class="avatar">{{ initiales }}</div>
  <div class="id"><b>{{ nom }}</b>
    <div>{% if tel %}{{ tel }}{% else %}T&eacute;l&eacute;phone non renseign&eacute;{% endif %} <span class="badge">Administrateur</span></div>
  </div>
</div>
<div class="carte"><details><summary>Modifier mon profil</summary>
  <form method="post" action="/parametres/profil">
    <label>Nom</label><input name="nom" value="{{ nom }}" required>
    <label>T&eacute;l&eacute;phone</label><input name="telephone" value="{{ tel }}" placeholder="+243...">
    <button type="submit">Enregistrer</button>
  </form></details></div>

<h3>Boutique active : {{ boutique }}</h3>
<div class="carte"><details><summary>Taux de change (1 $ en FC)</summary>
  <form method="post" action="/parametres/taux">
    <label>1 $ =</label><input name="taux" type="number" step="any" min="1" value="{{ taux }}" required>
    <button type="submit">Enregistrer</button>
  </form></details></div>
<div class="carte"><details><summary>Coordonn&eacute;es de l'entreprise</summary>
  <form method="post" action="/parametres/coordonnees">
    <label>Nom de l'entreprise</label><input name="entreprise" value="{{ entreprise }}">
    <label>WhatsApp</label><input name="whatsapp" value="{{ whatsapp }}" placeholder="+243...">
    <label>E-mail</label><input name="email" type="email" value="{{ email }}">
    <button type="submit">Enregistrer</button>
  </form></details></div>

<h3>Sauvegarde</h3>
<div class="carte">
  <form method="post" action="/parametres/sauvegarde" style="margin:0"><button type="submit" style="margin-top:0">Sauvegarder maintenant</button></form>
  <small>Derni&egrave;re sauvegarde : {{ derniere }}. Les copies sont dans le dossier &laquo; sauvegardes &raquo;.</small>
</div>

<h3>Apparence</h3>
<div class="carte"><b>Taille du texte</b>
  <div style="display:flex;gap:8px;margin-top:12px">
    <button type="button" onclick="taille('0.9')" style="flex:1;margin:0;padding:12px 2px">Petit</button>
    <button type="button" onclick="taille('1')" style="flex:1;margin:0;padding:12px 2px">Normal</button>
    <button type="button" onclick="taille('1.15')" style="flex:1;margin:0;padding:12px 2px">Grand</button>
    <button type="button" onclick="taille('1.3')" style="flex:1;margin:0;padding:12px 2px">Tr&egrave;s grand</button>
  </div>
  <small>Ce r&eacute;glage est enregistr&eacute; sur cet appareil.</small></div>
<script>function taille(z){try{localStorage.setItem('taille',z);}catch(e){} document.documentElement.style.zoom=z;}</script>

<h3>S&eacute;curit&eacute;</h3>
<div class="carte"><details><summary>Changer le mot de passe</summary>
  <form method="post" action="/parametres/motdepasse">
    <label>Mot de passe actuel</label><input name="actuel" type="password" required autocomplete="current-password">
    <label>Nouveau mot de passe (6 caract&egrave;res minimum)</label><input name="nouveau" type="password" minlength="6" required autocomplete="new-password">
    <label>Confirmer le nouveau mot de passe</label><input name="confirmation" type="password" minlength="6" required autocomplete="new-password">
    <button type="submit">Enregistrer</button>
  </form></details></div>
<div class="carte"><b>Verrouillage</b>
  <small style="margin:4px 0 0">Un code &agrave; 4 chiffres demand&eacute; apr&egrave;s {{ delai }} minutes d'inactivit&eacute;.{% if pin %} <b>Actif.</b>{% endif %}</small>
  <details style="margin-top:12px"><summary>{% if pin %}Changer ou d&eacute;sactiver le code{% else %}Activer le code{% endif %}</summary>
    <form method="post" action="/parametres/pin">
      <label>Mot de passe actuel</label><input name="actuel" type="password" required autocomplete="current-password">
      <label>Code (4 chiffres)</label><input name="pin" type="password" inputmode="numeric" pattern="[0-9]{4}" maxlength="4" required autocomplete="off">
      <label>Confirmer le code</label><input name="confirmation" type="password" inputmode="numeric" pattern="[0-9]{4}" maxlength="4" required autocomplete="off">
      <button type="submit">Enregistrer le code</button>
    </form>
    {% if pin %}<form method="post" action="/parametres/pin/desactiver">
      <label>Mot de passe actuel</label><input name="actuel" type="password" required autocomplete="current-password">
      <button type="submit" style="background:#c0392b">D&eacute;sactiver le verrouillage</button>
    </form>{% endif %}
  </details></div>

<h3>Raccourcis</h3>
<div class="carte liste">
  <a href="/dettes">Dettes des clients <span>&rsaquo;</span></a>
  <a href="/finances">Gestion financi&egrave;re <span>&rsaquo;</span></a>
  <a href="/boutiques">Mes boutiques <span>&rsaquo;</span></a>
</div>

<h3>&Agrave; propos</h3>
<div class="carte liste">
  <a href="/mentions-legales">Mentions l&eacute;gales <span>&rsaquo;</span></a>
  <a href="/confidentialite">Politique de confidentialit&eacute; <span>&rsaquo;</span></a>
  <a href="/conditions">Conditions d'utilisation <span>&rsaquo;</span></a>
  {% if wa_num %}<a href="https://wa.me/{{ wa_num }}">Nous contacter sur WhatsApp <span>&rsaquo;</span></a>{% endif %}
</div>

<h3>Mon compte</h3>
<div class="carte"><details><summary style="color:#c0392b">Supprimer les donn&eacute;es de cette boutique</summary>
  <form method="post" action="/parametres/reinitialiser" onsubmit="return confirm('Cette action efface les produits, les ventes, les clients, les fournisseurs et les depenses de cette boutique. Une copie de sauvegarde est faite avant. Continuer ?');">
    <small>Une sauvegarde est cr&eacute;&eacute;e automatiquement avant l'effacement. Pour confirmer, &eacute;cris le nom de la boutique : <b>{{ boutique }}</b></small>
    <input name="confirmation" placeholder="Nom de la boutique" required autocomplete="off">
    <button type="submit" style="background:#c0392b">Supprimer les donn&eacute;es</button>
  </form></details></div>

{% if liens %}<h3>Suis-nous</h3>
<div class="carte" style="display:flex;gap:14px;justify-content:center">
{% if liens.facebook %}<a href="{{ liens.facebook }}" target="_blank" rel="noopener" aria-label="Facebook" style="width:54px;height:54px;border-radius:50%;background:#eef0ef;display:flex;align-items:center;justify-content:center;color:#2f5a40"><svg viewBox="0 0 24 24" width="26" height="26" fill="currentColor"><path d="M14 8V6.5c0-.8.2-1.3 1.4-1.3H17V2.3c-.3 0-1.3-.1-2.4-.1-2.4 0-4 1.5-4 4.1V8H8v3.2h2.6V21H14v-9.8h2.6L17 8z"/></svg></a>{% endif %}
</div>{% endif %}
<p style="text-align:center;margin:20px 0 6px"><a href="/deconnexion" style="color:#c0392b;font-weight:700;text-decoration:none;font-size:1.05em">Se d&eacute;connecter</a></p>
<p style="text-align:center;color:#6b7280;font-size:.85em;margin:14px 0">CEDRICK BUSINESS &middot; &copy; 2026{% if entreprise %} {{ entreprise }}{% endif %}</p>
</div>
<div class="bas"></div>
</body></html>"""


@bp.route("/parametres")
def parametres():
    r = garde()
    if r:
        return r
    b = active()
    p = profil()
    try:
        taux = float(b.get("taux", 2800))
    except Exception:
        taux = 2800.0
    return render_template_string(
        PAGE,
        msg=MESSAGES.get(request.args.get("m", "")),
        nom=p["nom"], tel=p["telephone"], initiales=initiales(p["nom"]),
        boutique=b["nom"], taux=int(taux) if taux == int(taux) else taux,
        entreprise=b.get("entreprise", ""), whatsapp=b.get("whatsapp", ""), email=b.get("email", ""),
        derniere=derniere_sauvegarde(),
        pin=pin_actif(), delai=DELAI_MIN,
        liens=liens(),
        wa_num="".join(ch for ch in b.get("whatsapp", "") if ch.isdigit()),
    )


@bp.route("/parametres/profil", methods=["POST"])
def enregistrer_profil():
    r = garde()
    if r:
        return r
    nom = request.form.get("nom", "").strip()[:60] or "BIN"
    tel = request.form.get("telephone", "").strip()[:30]
    with open(FICHIER, "w", encoding="utf-8") as f:
        json.dump({"nom": nom, "telephone": tel}, f, ensure_ascii=False, indent=2)
    return redirect("/parametres?m=profil")


@bp.route("/parametres/taux", methods=["POST"])
def enregistrer_taux():
    r = garde()
    if r:
        return r
    try:
        t = float(request.form.get("taux", "").replace(",", ".").replace(" ", ""))
    except ValueError:
        t = 0
    if t > 0:
        liste = lire()
        aid = active()["id"]
        for x in liste:
            if x["id"] == aid:
                x["taux"] = t
        ecrire(liste)
    return redirect("/parametres?m=taux")


@bp.route("/parametres/coordonnees", methods=["POST"])
def enregistrer_coordonnees():
    r = garde()
    if r:
        return r
    liste = lire()
    aid = active()["id"]
    for x in liste:
        if x["id"] == aid:
            x["entreprise"] = request.form.get("entreprise", "").strip()[:80]
            x["whatsapp"] = request.form.get("whatsapp", "").strip()[:30]
            x["email"] = request.form.get("email", "").strip()[:120]
    ecrire(liste)
    return redirect("/parametres?m=coord")


@bp.route("/parametres/sauvegarde", methods=["POST"])
def sauvegarder():
    r = garde()
    if r:
        return r
    bases = [f for f in glob.glob(os.path.join(DOSSIER, "*.db")) if not os.path.basename(f).startswith("sauvegarde_")]
    if not bases:
        return redirect("/parametres?m=vide")
    dossier = os.path.join(DOSSIER, "sauvegardes", datetime.now().strftime("manuel_%Y%m%d_%H%M%S"))
    os.makedirs(dossier, exist_ok=True)
    for f in bases:
        src = sqlite3.connect(f)
        dst = sqlite3.connect(os.path.join(dossier, os.path.basename(f)))
        src.backup(dst)
        dst.close()
        src.close()
    return redirect("/parametres?m=sauv")


@bp.route("/parametres/reinitialiser", methods=["POST"])
def reinitialiser():
    r = garde()
    if r:
        return r
    b = active()
    if request.form.get("confirmation", "").strip().lower() != b["nom"].strip().lower():
        return redirect("/parametres?m=refus")
    fichier = os.path.join(DOSSIER, b["fichier"])
    dossier = os.path.join(DOSSIER, "sauvegardes", datetime.now().strftime("avant_effacement_%Y%m%d_%H%M%S"))
    os.makedirs(dossier, exist_ok=True)
    src = sqlite3.connect(fichier)
    dst = sqlite3.connect(os.path.join(dossier, os.path.basename(fichier)))
    src.backup(dst)
    dst.close()
    src.close()
    c = sqlite3.connect(fichier)
    try:
        c.execute("PRAGMA foreign_keys = OFF")
        for t in ("ventes", "produits", "clients", "fournisseurs", "depenses"):
            try:
                c.execute("DELETE FROM " + t)
            except sqlite3.OperationalError:
                pass
        c.commit()
    finally:
        c.close()
    return redirect("/parametres?m=efface")


def liens():
    try:
        with open(os.path.join(DOSSIER, "liens.json"), encoding="utf-8") as f:
            d = json.load(f)
    except Exception:
        return {}
    return {k: v for k, v in d.items() if isinstance(v, str) and v.startswith("https://")}

import html, re
from flask import Blueprint, request, session
from boutiques import lire

bp = Blueprint("connexion", __name__)

THEME = "vert"
PALETTES = {"vert": ("#2f5a40", "#4a7c59"), "bleu": ("#0b3a9c", "#1d63e8")}


def svg(chemin, t=22):
    return ('<svg viewBox="0 0 24 24" width="%d" height="%d" fill="none" stroke="currentColor" stroke-width="1.8" '
            'stroke-linecap="round" stroke-linejoin="round">%s</svg>') % (t, t, chemin)


CLE = svg('<circle cx="8" cy="15" r="4"/><path d="M10.8 12.2L20 3"/><path d="M16 7l3 3"/>', 20)
OEIL = svg('<path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7S1 12 1 12z"/><circle cx="12" cy="12" r="3"/>', 22)
CADENAS = svg('<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>', 20)
BOUTIQUE = svg('<path d="M3 9l1.5-5h15L21 9"/><path d="M3 9a3 3 0 0 0 6 0 3 3 0 0 0 6 0 3 3 0 0 0 6 0"/><path d="M5 12v9h14v-9"/><path d="M10 21v-5h4v5"/>', 38)
BOUCLIER = svg('<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>', 28)
LUNE = svg('<path d="M21 13A9 9 0 1 1 11 3a7 7 0 0 0 10 10z"/>', 18)

PAGE = """<!doctype html><html lang="fr" id="connexion-pro"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Connexion</title>
<style>
:root { --c1: @@C1@@; --c2: @@C2@@; --fond: #f2f5f9; --carte: #fff; --texte: #14233a; --gris: #5f6f86; --ligne: #e3e8ef; --champ: #fff; --info: #eef3fb; }
[data-theme=dark] { --fond: #0f1720; --carte: #18222e; --texte: #e8eef5; --gris: #9aa9bb; --ligne: #2a3644; --champ: #101922; --info: #1c2a3a; }
* { box-sizing: border-box; margin: 0; }
body { font-family: Roboto, "Segoe UI", Arial, sans-serif; background: var(--fond); color: var(--texte); min-height: 100vh; }
.haut { background: linear-gradient(135deg, var(--c1), var(--c2)); color: #fff; text-align: center; padding: 30px 16px 60px; }
.haut h1 { font-size: 1.6em; letter-spacing: 1.5px; }
.haut p { opacity: .9; margin-top: 6px; }
.logo { width: 76px; height: 76px; border-radius: 50%; background: var(--carte); color: var(--c2); display: flex; align-items: center; justify-content: center; margin: -38px auto 0; position: relative; box-shadow: 0 6px 18px rgba(0,0,0,.18); }
.page { padding: 0 14px 30px; }
.carte { background: var(--carte); border: 1px solid var(--ligne); border-radius: 20px; max-width: 440px; margin: 16px auto 0; padding: 24px 20px; box-shadow: 0 8px 28px rgba(15,23,42,.08); }
h2 { text-align: center; font-size: 1.35em; }
.sous { text-align: center; color: var(--gris); margin: 6px 0 20px; }
label { font-weight: 700; display: block; margin-bottom: 8px; }
.champ { position: relative; }
.champ .ico { position: absolute; left: 14px; top: 50%; transform: translateY(-50%); color: var(--gris); display: flex; }
.champ input { width: 100%; padding: 15px 48px; border: 1.5px solid var(--ligne); border-radius: 12px; font-size: 1em; background: var(--champ); color: var(--texte); }
.champ input:focus { outline: none; border-color: var(--c2); box-shadow: 0 0 0 3px rgba(74,124,89,.18); }
.champ button { position: absolute; right: 8px; top: 50%; transform: translateY(-50%); background: none !important; border: 0; color: var(--gris) !important; padding: 8px !important; cursor: pointer; display: flex; }
.valider { width: 100%; margin-top: 16px; padding: 15px; border: 0; border-radius: 12px; background: linear-gradient(135deg, var(--c1), var(--c2)); color: #fff; font-size: 1.05em; font-weight: 700; display: flex; align-items: center; justify-content: center; gap: 10px; cursor: pointer; }
.err { background: #fdecea; color: #b42318; border-radius: 10px; padding: 10px 12px; margin-bottom: 14px; font-weight: 600; }
.oubli { margin-top: 18px; }
.oubli summary { color: var(--c2); font-weight: 700; cursor: pointer; }
.oubli p { margin-top: 8px; color: var(--gris); }
.oubli a { color: var(--c2); font-weight: 700; }
.info { display: flex; gap: 12px; align-items: center; background: var(--info); border: 1px solid var(--ligne); border-radius: 12px; padding: 14px; margin-top: 20px; }
.info svg { color: var(--c2); flex-shrink: 0; }
.info b { display: block; }
.info small { color: var(--gris); }
.info a { color: var(--c2); font-weight: 700; }
.pied { display: flex; justify-content: space-between; align-items: center; border-top: 1px solid var(--ligne); margin: 22px -20px -24px; padding: 14px 20px; }
.pied button { background: none; border: 0; color: var(--gris); font-size: .95em; display: flex; align-items: center; gap: 8px; cursor: pointer; }
.copy { text-align: center; color: var(--gris); font-size: .85em; margin-top: 20px; }
</style></head><body>
<div class="haut"><h1>CEDRICK BUSINESS</h1><p>Votre gestion commerciale simplifi&eacute;e</p></div>
<div class="logo">@@BOUTIQUE@@</div>
<div class="page"><div class="carte">
<h2>Connexion &agrave; votre compte</h2>
<p class="sous">Acc&eacute;dez &agrave; votre espace de gestion</p>
@@ERREUR@@
<form method="post" action="@@ACTION@@">
@@HIDDEN@@
<label for="mdp">Mot de passe</label>
<div class="champ"><span class="ico">@@CLE@@</span>
<input id="mdp" name="@@NAME@@" type="password" placeholder="Entrez votre mot de passe" autocomplete="current-password" required autofocus>
<button type="button" id="oeil" aria-label="Afficher le mot de passe">@@OEIL@@</button></div>
<button class="valider" type="submit">@@CADENAS@@ Se connecter</button>
</form>
<details class="oubli"><summary>Mot de passe oubli&eacute; ?</summary><p>Contactez l'administrateur de l'application@@CONTACT@@.</p></details>
<div class="info">@@BOUCLIER@@<div><b>Acc&egrave;s r&eacute;serv&eacute;</b><small>Vos donn&eacute;es restent enregistr&eacute;es sur l'appareil de l'entreprise. <a href="/confidentialite">Politique de confidentialit&eacute;</a></small></div></div>
<div class="pied"><button type="button" id="sombre">@@LUNE@@ Mode sombre</button></div>
</div>
<p class="copy">&copy; 2026 CEDRICK BUSINESS</p></div>
<script>
var h = document.documentElement;
try { if (localStorage.getItem('theme') === 'dark') { h.setAttribute('data-theme', 'dark'); } } catch (e) {}
document.getElementById('oeil').onclick = function () {
  var i = document.getElementById('mdp');
  i.type = i.type === 'password' ? 'text' : 'password';
};
document.getElementById('sombre').onclick = function () {
  var d = h.getAttribute('data-theme') === 'dark';
  if (d) { h.removeAttribute('data-theme'); } else { h.setAttribute('data-theme', 'dark'); }
  try { localStorage.setItem('theme', d ? 'light' : 'dark'); } catch (e) {}
};
</script></body></html>"""


def contact():
    try:
        wa = lire()[0].get("whatsapp", "")
    except Exception:
        wa = ""
    num = "".join(c for c in wa if c.isdigit())
    if not num:
        return ""
    return ' : <a href="https://wa.me/%s">%s</a>' % (num, html.escape(wa))


@bp.after_app_request
def page_connexion(resp):
    try:
        if request.path != "/connexion" or resp.status_code != 200 or resp.direct_passthrough:
            return resp
        if not resp.content_type.startswith("text/html") or session.get("ok"):
            return resp
        data = resp.get_data(as_text=True)
        if "connexion-pro" in data:
            return resp
        pw = re.findall(r'<input[^>]*type=["\']password["\'][^>]*>', data, re.I)
        if len(pw) != 1:
            return resp
        nm = re.search(r'name=["\']([^"\']+)["\']', pw[0])
        if not nm:
            return resp
        hidden = "".join(re.findall(r'<input[^>]*type=["\']hidden["\'][^>]*>', data, re.I))
        fa = re.search(r'<form[^>]*action=["\']([^"\']*)["\']', data, re.I)
        action = html.escape(fa.group(1)) if fa and fa.group(1) else "/connexion"
        e = re.search(r'<(?:p|div|span)[^>]*(?:color:\s*red|erreur|error|alerte|danger)[^>]*>(.*?)</(?:p|div|span)>', data, re.S | re.I)
        msg = re.sub(r"<[^>]+>", "", e.group(1)).strip() if e else ""
        erreur = '<div class="err">%s</div>' % html.escape(msg) if msg else ""
        c1, c2 = PALETTES.get(THEME, PALETTES["vert"])
        page = (PAGE.replace("@@C1@@", c1).replace("@@C2@@", c2)
                .replace("@@BOUTIQUE@@", BOUTIQUE).replace("@@CLE@@", CLE).replace("@@OEIL@@", OEIL)
                .replace("@@CADENAS@@", CADENAS).replace("@@BOUCLIER@@", BOUCLIER).replace("@@LUNE@@", LUNE)
                .replace("@@ERREUR@@", erreur).replace("@@HIDDEN@@", hidden)
                .replace("@@ACTION@@", action).replace("@@NAME@@", html.escape(nm.group(1)))
                .replace("@@CONTACT@@", contact()))
        resp.set_data(page)
    except Exception:
        pass
    return resp

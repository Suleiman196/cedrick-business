from flask import Blueprint, session, request, redirect, render_template_string
from database import connecter
from boutiques import active, lire, ecrire
from parametres import nom_profil

bp = Blueprint("design", __name__)
NOM = "BIN"


def fmt(n):
    return "{:,.0f}".format(n or 0).replace(",", " ")


def un(cur, sql):
    cur.execute(sql)
    v = cur.fetchone()[0]
    return v or 0


PAGE = """<!doctype html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ boutique }}</title>
<style>
* { box-sizing: border-box; margin: 0; }
body { font-family: Roboto, Arial, sans-serif; background: #f1f1f6; color: #1d2b22; padding-bottom: 100px; }
.top { background: linear-gradient(160deg, #4a7c59, #2f5a40); padding: 18px 16px 90px; color: #fff; }
.row { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.shop { display: flex; align-items: center; gap: 10px; background: rgba(255,255,255,.18); border: 1px solid rgba(255,255,255,.3); border-radius: 40px; padding: 6px 16px 6px 6px; color: #fff; text-decoration: none; font-weight: 700; font-size: 1.05em; min-width: 0; flex: 1; }
.shop i { width: 38px; height: 38px; border-radius: 50%; background: #fbeed8; color: #c07a2c; display: flex; align-items: center; justify-content: center; font-style: normal; font-size: 1.2em; flex-shrink: 0; }
.shop span { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.quit { color: #fff; text-decoration: none; background: rgba(255,255,255,.18); border-radius: 50%; width: 42px; height: 42px; display: flex; align-items: center; justify-content: center; font-size: 1.2em; }
h1 { font-size: 2em; margin: 18px 0 0; }
.taux { background: rgba(255,255,255,.18); border: 1px solid rgba(255,255,255,.3); border-radius: 30px; padding: 8px 14px; font-weight: 700; cursor: pointer; white-space: nowrap; }
.carte { background: #fff; border-radius: 28px; margin: -70px 14px 0; padding: 18px; box-shadow: 0 8px 24px #0f172a14; }
.carte small { color: #6b7280; font-size: 1em; }
.gros { font-size: 2.6em; font-weight: 800; color: #4a7c59; margin: 4px 0; }
.eye { background: none; border: 0; font-size: 1.4em; cursor: pointer; }
.cache .m { filter: blur(9px); }
.minis { scrollbar-width: none; display: flex; gap: 12px; overflow-x: auto; margin: 14px -4px 4px; padding: 4px; }
.mini { background: #f1f1f6; border-radius: 20px; padding: 14px; min-width: 150px; flex-shrink: 0; }
.mini small { display: block; font-size: .95em; }
.mini b { display: block; font-size: 1.4em; margin: 6px 0 2px; }
.mini em { font-style: normal; color: #6b7280; font-size: .85em; }
.pt { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; }
.port { border-top: 1px solid #eee; margin-top: 12px; padding-top: 14px; display: flex; align-items: center; gap: 14px; }
.port .ic { width: 54px; height: 54px; border-radius: 16px; background: #e6edf7; display: flex; align-items: center; justify-content: center; font-size: 1.6em; }
.port b { font-size: 1.5em; font-weight: 500; }
.sec { background: #fff; border-radius: 28px; margin: 16px 14px; padding: 18px; }
.sec h3 { margin-bottom: 12px; color: #1d2b22; }
.grille { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.grille a { display: block; background: #f1f1f6; border-radius: 18px; padding: 16px 8px; text-align: center; text-decoration: none; color: #2f5a40; font-weight: 700; }
.grille a span { display: block; font-size: 1.8em; margin-bottom: 4px; }
.grille a.vert { background: #4a7c59; color: #fff; grid-column: span 2; font-size: 1.15em; }
.bas { position: fixed; left: 0; right: 0; bottom: 0; background: #fafafa; border-top: 1px solid #e5e7eb; display: flex; justify-content: space-around; padding: 8px 4px calc(10px + env(safe-area-inset-bottom, 0px)); }
.bas a { text-decoration: none; color: #6b7280; font-size: .8em; text-align: center; flex: 1; font-weight: 600; }
.bas a span { display: block; font-size: 1.6em; }
.bas a.on { color: #4a7c59; }
/* mini-grille */
.minis { display: grid !important; grid-template-columns: 1fr 1fr; gap: 12px; overflow: visible; margin: 14px 0 4px; padding: 0; }
.mini { min-width: 0; }
.mini b { font-size: 1.2em; word-break: break-word; }
.mini:last-child:nth-child(odd) { grid-column: span 2; }
.eye { color: #6b7280; }
</style></head><body>
<div class="top">
  <div class="row">
    <a class="shop" href="/boutiques"><i>{{ lettre }}</i><span>{{ boutique }}</span><span>&#9662;</span></a>
    <a class="quit" href="/deconnexion"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="M16 17l5-5-5-5"/><path d="M21 12H9"/></svg></a>
  </div>
  <div class="row">
    <h1>Bonjour {{ nom }}</h1>
    <a class="taux" onclick="var v=prompt('1 $ = ? FC','{{ taux_brut }}');if(v){document.getElementById('tx').value=v;document.getElementById('ft').submit();}">1 $ = {{ taux }} FC <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/></svg></a>
  </div>
  <form id="ft" method="post" action="/taux"><input type="hidden" name="taux" id="tx"></form>
</div>

<div class="carte" id="carte">
  <div class="row"><small>Cash du jour</small><button class="eye" onclick="document.getElementById('carte').classList.toggle('cache')"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle"><path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7S1 12 1 12z"/><circle cx="12" cy="12" r="3"/></svg></button></div>
  <div class="gros m">{{ cash }} FC</div>
  <small>L'argent re&ccedil;u aujourd'hui, moins les d&eacute;penses.</small>
  <div class="minis">
    <div class="mini"><small><span class="pt" style="background:#4a7c59"></span>Total vendu</small><b class="m">{{ total }} FC</b><em>{{ nb }} vente(s)</em></div>
    <div class="mini"><small><span class="pt" style="background:#4a7c59"></span>Encaiss&eacute;</small><b class="m">{{ enc }} FC</b><em>Argent re&ccedil;u</em></div>
    <div class="mini"><small><span class="pt" style="background:#d97a3a"></span>Vendu &agrave; cr&eacute;dit</small><b class="m">{{ credit }} FC</b><em>Aujourd'hui</em></div>
    <div class="mini"><small><span class="pt" style="background:#c0392b"></span>Reste &agrave; recevoir</small><b class="m">{{ dette }} FC</b><em>Total des dettes</em></div>
    <div class="mini"><small><span class="pt" style="background:#6b4eaa"></span>Total d&eacute;penses</small><b class="m">{{ dep_tot }} FC</b><em>Aujourd'hui : {{ dep_jour }} FC</em></div>
  </div>
  <div class="port">
    <div class="ic" style="color:#2f5a40"><svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle"><path d="M3 7a2 2 0 0 1 2-2h13v4"/><path d="M3 7v11a2 2 0 0 0 2 2h15V9H5a2 2 0 0 1-2-2z"/><circle cx="16.5" cy="14.5" r="1"/></svg></div>
    <div><small>Portefeuille &middot; argent disponible</small><br><b class="m">{{ wallet }} FC</b> <small class="m">&middot; {{ wallet_usd }} $</small></div>
  </div>
</div>

<div class="sec">
  <h3>Actions rapides</h3>
  <div class="grille">
    <a class="vert" href="/ventes"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle"><circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.6 11.5a2 2 0 0 0 2 1.5H18a2 2 0 0 0 2-1.5L21.5 7H6"/></svg> Enregistrer une vente</a>
    <a href="/produits"><span><svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle"><path d="M21 8l-9-5-9 5 9 5 9-5z"/><path d="M3 8v8l9 5 9-5V8"/><path d="M12 13v8"/></svg></span>Produits</a>
    <a href="/clients"><span><svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle"><circle cx="9" cy="8" r="3.5"/><path d="M2 20v-1a5 5 0 0 1 5-5h4a5 5 0 0 1 5 5v1"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7"/><path d="M19 14.5a5 5 0 0 1 3 4.5v1"/></svg></span>Clients</a>
    <a href="/dettes"><span><svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle"><rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/></svg></span>Dettes</a>
    <a href="/finances"><span><svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle"><path d="M3 3v18h18"/><path d="M7 14l4-4 3 3 5-6"/></svg></span>Finances</a>
  </div>
</div>

<div class="sec">
  <h3>Coordonn&eacute;es</h3>
  <p style="font-weight:700;font-size:1.1em"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle"><path d="M3 21h18"/><path d="M5 21V7l7-4 7 4v14"/><path d="M9 21v-6h6v6"/></svg> {% if entreprise %}{{ entreprise }}{% else %}Non renseign&eacute;{% endif %}</p>
  <p style="margin-top:8px"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg> WhatsApp : {% if whatsapp %}<a href="https://wa.me/{{ whatsapp_num }}" style="color:#4a7c59;font-weight:700">{{ whatsapp }}</a>{% else %}Non renseign&eacute;{% endif %}</p>
  <p style="margin-top:8px"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="M22 7l-10 6L2 7"/></svg> {% if email %}<a href="mailto:{{ email }}" style="color:#4a7c59;font-weight:700">{{ email }}</a>{% else %}Non renseign&eacute;{% endif %}</p>
  <details style="margin-top:12px">
    <summary style="color:#4a7c59;font-weight:700;cursor:pointer">Modifier</summary>
    <form method="post" action="/coordonnees" style="margin-top:10px">
      <input name="entreprise" value="{{ entreprise }}" placeholder="Nom de l'entreprise" style="width:100%;padding:12px;margin-bottom:8px;border:1px solid #ddd;border-radius:12px">
      <input name="whatsapp" value="{{ whatsapp }}" placeholder="WhatsApp (+243...)" style="width:100%;padding:12px;margin-bottom:8px;border:1px solid #ddd;border-radius:12px">
      <input name="email" type="email" value="{{ email }}" placeholder="E-mail" style="width:100%;padding:12px;margin-bottom:8px;border:1px solid #ddd;border-radius:12px">
      <button type="submit" style="width:100%;padding:12px;background:#4a7c59;color:#fff;border:0;border-radius:14px;font-weight:700">Enregistrer</button>
    </form>
  </details>
</div>

<p style="text-align:center;margin:8px 14px 24px"><a href="/confidentialite" style="color:#6b7280;font-size:.9em">Politique de confidentialit&eacute;</a></p>

<div class="bas">
  <a class="on" href="/"><span>&#127968;</span>Accueil</a>
  <a href="/ventes"><span>&#128722;</span>Ventes</a>
  <a href="/produits"><span><svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle"><path d="M21 8l-9-5-9 5 9 5 9-5z"/><path d="M3 8v8l9 5 9-5V8"/><path d="M12 13v8"/></svg></span>Produits</a>
  <a href="/finances"><span>&#128202;</span>Rapport</a>
  <a href="/boutiques"><span>&#127978;</span>Boutiques</a>
</div>
</body></html>"""


def page_accueil():
    b = active()
    try:
        taux = float(b.get("taux", 2800)) or 2800.0
    except Exception:
        taux = 2800.0
    c = connecter()
    cur = c.cursor()
    jour = "date(date_vente)=date('now')"
    total = un(cur, "SELECT COALESCE(SUM(quantite*prix_unitaire),0) FROM ventes WHERE " + jour)
    nb = un(cur, "SELECT COUNT(*) FROM ventes WHERE " + jour)
    enc = un(cur, "SELECT COALESCE(SUM(COALESCE(montant_paye, quantite*prix_unitaire)),0) FROM ventes WHERE " + jour)
    dep = un(cur, "SELECT COALESCE(SUM(montant),0) FROM depenses WHERE date(date_depense)=date('now')")
    enc_tot = un(cur, "SELECT COALESCE(SUM(COALESCE(montant_paye, quantite*prix_unitaire)),0) FROM ventes")
    dep_tot = un(cur, "SELECT COALESCE(SUM(montant),0) FROM depenses")
    dette = un(cur, "SELECT COALESCE(SUM(quantite*prix_unitaire - COALESCE(montant_paye, quantite*prix_unitaire)),0) FROM ventes")
    c.close()
    wallet = enc_tot - dep_tot
    return render_template_string(
        PAGE,
        boutique=b["nom"], lettre=b["nom"][:1].upper(), nom=nom_profil(),
        taux=fmt(taux), taux_brut=int(taux) if taux == int(taux) else taux,
        cash=fmt(enc - dep), total=fmt(total), nb=nb, enc=fmt(enc),
        credit=fmt(total - enc), dette=fmt(dette),
        wallet=fmt(wallet), wallet_usd=fmt(wallet / taux), entreprise=b.get("entreprise", ""), whatsapp=b.get("whatsapp", ""), whatsapp_num="".join(ch for ch in b.get("whatsapp", "") if ch.isdigit()), email=b.get("email", ""), dep_tot=fmt(dep_tot), dep_jour=fmt(dep),
    )


@bp.before_app_request
def accueil_vert():
    if request.path == "/" and session.get("ok"):
        try:
            from accueil2 import page
            return page()
        except Exception:
            import traceback
            traceback.print_exc()
            return page_accueil()


@bp.route("/taux", methods=["POST"])
def changer_taux():
    if not session.get("ok"):
        return redirect("/connexion")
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
    return redirect("/")


@bp.route("/coordonnees", methods=["POST"])
def changer_coordonnees():
    if not session.get("ok"):
        return redirect("/connexion")
    liste = lire()
    aid = active()["id"]
    for x in liste:
        if x["id"] == aid:
            x["entreprise"] = request.form.get("entreprise", "").strip()[:80]
            x["whatsapp"] = request.form.get("whatsapp", "").strip()[:30]
            x["email"] = request.form.get("email", "").strip()[:120]
    ecrire(liste)
    return redirect("/")

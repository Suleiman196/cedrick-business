from flask import Blueprint, session, request, redirect, render_template_string
from boutiques import active, lire, ecrire

bp = Blueprint("legal", __name__)
DATE_MAJ = "26 novembre 2026"

STYLE = """<style>
* { box-sizing: border-box; margin: 0; }
body { font-family: Roboto, "Segoe UI", Arial, sans-serif; background: #f1f1f6; color: #1d2b22; line-height: 1.5; }
.top { background: linear-gradient(160deg, #4a7c59, #2f5a40); color: #fff; padding: 22px 16px 30px; }
.top a { color: #fff; text-decoration: none; font-weight: 700; }
.top h1 { font-size: 1.6em; margin-top: 12px; }
.top small { opacity: .85; }
.bloc { background: #fff; border-radius: 22px; margin: 14px; padding: 18px; }
.bloc h2 { font-size: 1.1em; color: #2f5a40; margin-bottom: 8px; }
.bloc p { margin: 6px 0; }
.bloc a { color: #4a7c59; font-weight: 700; }
.bloc summary { font-weight: 700; color: #2f5a40; cursor: pointer; }
.bloc label { display: block; font-size: .85em; color: #4b5563; margin: 10px 0 6px; }
.bloc input { width: 100%; padding: 12px 14px; border: 1px solid #d1d5db; border-radius: 10px; font-size: 1em; }
.bloc button { width: 100%; margin-top: 14px; padding: 14px; border: 0; border-radius: 10px; background: #2f5a40; color: #fff; font-weight: 700; font-size: 1em; }
</style>"""


def entete(titre):
    return ('<!doctype html><html lang="fr"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1"><title>' + titre + '</title>' + STYLE +
            '</head><body><div class="top"><a href="{{ retour }}">&larr; Retour</a><h1>' + titre +
            '</h1><small>Derni&egrave;re mise &agrave; jour : {{ date_maj }}</small></div>')


MENTIONS = entete("Mentions l&eacute;gales") + """
<div class="bloc"><h2>Exploitant</h2>
<p><b>{{ entreprise }}</b></p>
<p>Application de gestion commerciale &agrave; usage interne : CEDRICK BUSINESS.</p></div>
<div class="bloc"><h2>Contact</h2>
<p>{% if whatsapp %}WhatsApp : <a href="https://wa.me/{{ wa_num }}">{{ whatsapp }}</a><br>{% endif %}{% if email %}E-mail : <a href="mailto:{{ email }}">{{ email }}</a>{% endif %}</p>
{% if adresse %}<p>Adresse : {{ adresse }}</p>{% endif %}</div>
{% if rccm or idnat or nif %}<div class="bloc"><h2>Enregistrement de l'entreprise</h2>
{% if rccm %}<p>RCCM : {{ rccm }}</p>{% endif %}
{% if idnat %}<p>Id. Nat. : {{ idnat }}</p>{% endif %}
{% if nif %}<p>NIF : {{ nif }}</p>{% endif %}</div>{% endif %}
<div class="bloc"><h2>Donn&eacute;es personnelles</h2>
<p>Voir la <a href="/confidentialite">politique de confidentialit&eacute;</a>.</p></div>
{% if connecte %}<div class="bloc"><details><summary>Compl&eacute;ter ces informations</summary>
<form method="post" action="/mentions-legales">
<label>Adresse</label><input name="adresse" value="{{ adresse }}">
<label>RCCM</label><input name="rccm" value="{{ rccm }}">
<label>Id. Nat.</label><input name="idnat" value="{{ idnat }}">
<label>NIF</label><input name="nif" value="{{ nif }}">
<button type="submit">Enregistrer</button></form></details></div>{% endif %}
<div style="height:24px"></div></body></html>"""

CONDITIONS = entete("Conditions d'utilisation") + """
<div class="bloc"><h2>1. Objet</h2>
<p>CEDRICK BUSINESS est une application de gestion commerciale (produits, stocks, ventes, cr&eacute;dits, d&eacute;penses) destin&eacute;e &agrave; {{ entreprise }} et &agrave; ses collaborateurs autoris&eacute;s.</p></div>
<div class="bloc"><h2>2. Acc&egrave;s</h2>
<p>L'acc&egrave;s est r&eacute;serv&eacute; aux personnes autoris&eacute;es. Le mot de passe est confidentiel et ne doit pas &ecirc;tre partag&eacute;. Toute action faite avec ce mot de passe est consid&eacute;r&eacute;e comme faite par la personne autoris&eacute;e.</p></div>
<div class="bloc"><h2>3. Exactitude des donn&eacute;es</h2>
<p>L'utilisateur est responsable des informations saisies (prix, quantit&eacute;s, montants pay&eacute;s). Les totaux, b&eacute;n&eacute;fices et soldes sont calcul&eacute;s &agrave; partir de ces informations. Ils servent &agrave; la gestion et ne remplacent pas une comptabilit&eacute; officielle.</p></div>
<div class="bloc"><h2>4. Donn&eacute;es des clients et fournisseurs</h2>
<p>Elles sont utilis&eacute;es uniquement pour la gestion de l'activit&eacute;, comme d&eacute;crit dans la <a href="/confidentialite">politique de confidentialit&eacute;</a>. Il est interdit de les utiliser &agrave; d'autres fins.</p></div>
<div class="bloc"><h2>5. Sauvegardes</h2>
<p>L'entreprise doit faire des copies de sauvegarde r&eacute;guli&egrave;res et les conserver en lieu s&ucirc;r.</p></div>
<div class="bloc"><h2>6. Disponibilit&eacute;</h2>
<p>L'application peut &ecirc;tre interrompue (maintenance, panne, appareil &eacute;teint). Aucune disponibilit&eacute; continue n'est garantie.</p></div>
<div class="bloc"><h2>7. Modifications</h2>
<p>Ces conditions peuvent changer. La date de mise &agrave; jour figure en haut de la page.</p></div>
<div class="bloc"><h2>8. Contact</h2>
<p>{% if whatsapp %}WhatsApp : <a href="https://wa.me/{{ wa_num }}">{{ whatsapp }}</a><br>{% endif %}{% if email %}E-mail : <a href="mailto:{{ email }}">{{ email }}</a>{% endif %}</p></div>
<div style="height:24px"></div></body></html>"""


def contexte():
    try:
        b = active()
    except Exception:
        b = {}
    wa = b.get("whatsapp", "")
    return dict(
        entreprise=b.get("entreprise") or "Maison Microsoft Service",
        whatsapp=wa, wa_num="".join(c for c in wa if c.isdigit()), email=b.get("email", ""),
        adresse=b.get("adresse", ""), rccm=b.get("rccm", ""), idnat=b.get("idnat", ""), nif=b.get("nif", ""),
        date_maj=DATE_MAJ, retour="/parametres" if session.get("ok") else "/connexion",
        connecte=bool(session.get("ok")),
    )


@bp.route("/mentions-legales", methods=["GET", "POST"])
def mentions():
    if request.method == "POST":
        if not session.get("ok"):
            return redirect("/connexion")
        liste = lire()
        aid = active()["id"]
        for x in liste:
            if x["id"] == aid:
                for champ in ("adresse", "rccm", "idnat", "nif"):
                    x[champ] = request.form.get(champ, "").strip()[:120]
        ecrire(liste)
        return redirect("/mentions-legales")
    return render_template_string(MENTIONS, **contexte())


@bp.route("/conditions")
def conditions():
    return render_template_string(CONDITIONS, **contexte())

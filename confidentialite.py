from flask import Blueprint, render_template_string
from boutiques import active

bp = Blueprint("confidentialite", __name__)

ENTREPRISE = "Maison Microsoft Service"
WHATSAPP = "+243991342010"
EMAIL = "maisonmicrosoftservice@gmail.com"
DATE_MAJ = "26 novembre 2026"
DUREE = "pendant la durée de la relation commerciale, puis le temps nécessaire à la gestion des dettes, de la comptabilité et de nos obligations légales"

PAGE = """<!doctype html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Politique de confidentialit&eacute;</title>
<style>
* { box-sizing: border-box; margin: 0; }
body { font-family: Roboto, Arial, sans-serif; background: #f1f1f6; color: #1d2b22; line-height: 1.5; }
.top { background: linear-gradient(160deg, #4a7c59, #2f5a40); color: #fff; padding: 22px 16px 30px; }
.top a { color: #fff; text-decoration: none; font-weight: 700; }
.top h1 { font-size: 1.6em; margin-top: 12px; }
.top small { opacity: .85; }
.bloc { background: #fff; border-radius: 22px; margin: 14px; padding: 18px; }
.bloc h2 { font-size: 1.1em; color: #2f5a40; margin-bottom: 8px; }
.bloc ul { padding-left: 20px; }
.bloc li { margin: 4px 0; }
.bloc a { color: #4a7c59; font-weight: 700; }
.court { background: #eef5ee; border: 2px solid #4a7c59; }
</style></head><body>
<div class="top">
  <a href="/">&larr; Retour</a>
  <h1>Politique de confidentialit&eacute;</h1>
  <small>Derni&egrave;re mise &agrave; jour : {{ date_maj }}</small>
</div>

<div class="bloc"><h2>1. Qui est responsable ?</h2>
<p>{{ entreprise }} g&egrave;re cette application de gestion commerciale et d&eacute;cide des donn&eacute;es qui y sont enregistr&eacute;es.</p>
<p>Contact : WhatsApp <a href="https://wa.me/{{ whatsapp_num }}">{{ whatsapp }}</a> &middot; <a href="mailto:{{ email }}">{{ email }}</a></p></div>

<div class="bloc"><h2>2. Donn&eacute;es enregistr&eacute;es</h2>
<ul>
<li><b>Clients et fournisseurs :</b> nom, t&eacute;l&eacute;phone, adresse, e-mail.</li>
<li><b>Ventes :</b> produits, quantit&eacute;s, montants, avances pay&eacute;es, sommes restant dues.</li>
<li><b>D&eacute;penses et stocks de l'entreprise.</b></li>
<li><b>Acc&egrave;s &agrave; l'application :</b> un mot de passe, enregistr&eacute; sous une forme non lisible.</li>
</ul></div>

<div class="bloc"><h2>3. Pourquoi ces donn&eacute;es ?</h2>
<p>Pour enregistrer les ventes, suivre les stocks, g&eacute;rer les cr&eacute;dits et les dettes, contacter les clients et tenir la comptabilit&eacute; de l'entreprise.</p></div>

<div class="bloc"><h2>4. Dur&eacute;e de conservation</h2>
<p>Les donn&eacute;es sont conserv&eacute;es {{ duree }}.</p></div>

<div class="bloc"><h2>5. Partage des donn&eacute;es</h2>
<p>Nous ne vendons pas vos donn&eacute;es. L'application n'utilise ni outil de publicit&eacute; ni outil de mesure d'audience.</p></div>

<div class="bloc"><h2>6. O&ugrave; sont stock&eacute;es les donn&eacute;es ?</h2>
<p>Sur les appareils de l'entreprise, avec des copies de sauvegarde conserv&eacute;es par l'entreprise.</p></div>

<div class="bloc"><h2>7. S&eacute;curit&eacute;</h2>
<p>L'acc&egrave;s &agrave; l'application est prot&eacute;g&eacute; par un mot de passe. Aucun syst&egrave;me n'est totalement infaillible : en cas de probl&egrave;me touchant vos donn&eacute;es, nous vous pr&eacute;viendrons.</p></div>

<div class="bloc"><h2>8. Vos droits</h2>
<p>Vous pouvez demander &agrave; voir les informations vous concernant, &agrave; les corriger ou &agrave; les faire supprimer. &Eacute;crivez-nous par WhatsApp ou par e-mail : nous r&eacute;pondons dans un d&eacute;lai raisonnable.</p></div>

<div class="bloc"><h2>9. Cookies</h2>
<p>L'application utilise un seul cookie, indispensable pour rester connect&eacute; (cookie de session). Il n'y a pas de cookie publicitaire ni de mesure d'audience.</p></div>

<div class="bloc"><h2>10. Mises &agrave; jour</h2>
<p>Cette politique peut changer. La date de mise &agrave; jour est indiqu&eacute;e en haut de la page.</p></div>

<div class="bloc court"><h2>Version courte pour les clients</h2>
<p>&laquo; {{ entreprise }} enregistre votre nom et votre t&eacute;l&eacute;phone pour g&eacute;rer vos achats et vos cr&eacute;dits. Vous pouvez demander &agrave; les consulter, les corriger ou les supprimer : {{ whatsapp }}. &raquo;</p></div>
<div style="height:24px"></div>
</body></html>"""


@bp.route("/confidentialite")
def confidentialite():
    try:
        b = active()
    except Exception:
        b = {}
    wa = b.get("whatsapp") or WHATSAPP
    return render_template_string(
        PAGE,
        entreprise=b.get("entreprise") or ENTREPRISE,
        whatsapp=wa,
        whatsapp_num="".join(ch for ch in wa if ch.isdigit()),
        email=b.get("email") or EMAIL,
        date_maj=DATE_MAJ,
        duree=DUREE,
    )

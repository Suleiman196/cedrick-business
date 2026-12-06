from flask import Blueprint, render_template_string
from boutiques import lire

bp = Blueprint("vitrine", __name__)

PAGE = """<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CEDRICK BUSINESS &middot; Gestion commerciale</title>
<style>
* { box-sizing: border-box; margin: 0; }
html { scroll-behavior: smooth; }
body { font-family: Roboto, "Segoe UI", Arial, sans-serif; color: #1d2b22; background: #f4f6f5; line-height: 1.55; }
.wrap { max-width: 960px; margin: 0 auto; padding: 0 18px; }
.bar { display: flex; justify-content: space-between; align-items: center; padding: 14px 0; }
.logo { font-weight: 800; letter-spacing: 1.2px; color: #fff; }
.bar a { color: #fff; text-decoration: none; font-weight: 600; border: 1px solid rgba(255,255,255,.5); border-radius: 20px; padding: 7px 16px; }
.hero { background: linear-gradient(160deg, #4a7c59, #2f5a40); color: #fff; padding-bottom: 54px; }
.hero h1 { font-size: 2em; line-height: 1.2; margin: 30px 0 12px; }
.hero p { font-size: 1.1em; opacity: .92; max-width: 560px; }
.btns { display: flex; gap: 12px; flex-wrap: wrap; margin-top: 24px; }
.btn { display: inline-block; padding: 14px 22px; border-radius: 12px; font-weight: 700; text-decoration: none; }
.b1 { background: #fff; color: #2f5a40; }
.b2 { border: 1.5px solid rgba(255,255,255,.7); color: #fff; }
section { padding: 38px 0 6px; }
h2 { font-size: 1.4em; color: #2f5a40; margin-bottom: 18px; }
.grille { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 14px; }
.carte { background: #fff; border: 1px solid #e8ece9; border-radius: 18px; padding: 18px; }
.carte b { display: block; margin-bottom: 6px; }
.carte b::before { content: "\2713"; display: inline-flex; width: 24px; height: 24px; border-radius: 50%; background: #e3ede6; color: #2f5a40; align-items: center; justify-content: center; margin-right: 8px; font-size: .85em; }
.carte span { color: #5b6b61; font-size: .95em; }
.etapes { counter-reset: e; display: grid; gap: 12px; }
.etape { background: #fff; border-radius: 18px; padding: 16px 16px 16px 62px; position: relative; border: 1px solid #e8ece9; }
.etape::before { counter-increment: e; content: counter(e); position: absolute; left: 16px; top: 14px; width: 34px; height: 34px; border-radius: 50%; background: #2f5a40; color: #fff; display: flex; align-items: center; justify-content: center; font-weight: 700; }
.contact { background: #fff; border-radius: 22px; border: 1px solid #e8ece9; padding: 24px; margin-bottom: 30px; }
.contact p { margin: 6px 0; }
.contact a { color: #2f5a40; font-weight: 700; }
footer { text-align: center; color: #6b7280; font-size: .88em; padding: 6px 18px calc(30px + env(safe-area-inset-bottom, 0px)); }
footer a { color: #6b7280; margin: 0 6px; }
</style></head><body>
<div class="hero"><div class="wrap">
  <div class="bar"><span class="logo">CEDRICK BUSINESS</span><a href="/connexion">Se connecter</a></div>
  <h1>G&eacute;rez votre commerce depuis votre t&eacute;l&eacute;phone</h1>
  <p>Produits, stocks, ventes, cr&eacute;dits des clients et d&eacute;penses : tout au m&ecirc;me endroit, simple &agrave; utiliser.</p>
  <div class="btns">
    {% if wa_num %}<a class="btn b1" href="https://wa.me/{{ wa_num }}">Nous contacter sur WhatsApp</a>{% endif %}
    <a class="btn b2" href="#fonctions">Voir les fonctions</a>
  </div>
</div></div>

<div class="wrap">
<section id="fonctions"><h2>Ce que fait le logiciel</h2>
<div class="grille">
  <div class="carte"><b>Produits et stocks</b><span>Prix d&rsquo;achat, prix de vente et quantit&eacute;s toujours &agrave; jour.</span></div>
  <div class="carte"><b>Ventes pay&eacute;es ou &agrave; cr&eacute;dit</b><span>Choisissez en un geste, avec le client et l&rsquo;avance vers&eacute;e.</span></div>
  <div class="carte"><b>Dettes des clients</b><span>Voyez qui doit combien et enregistrez chaque paiement.</span></div>
  <div class="carte"><b>Argent et d&eacute;penses</b><span>Cash du jour, total des d&eacute;penses et portefeuille.</span></div>
  <div class="carte"><b>Plusieurs boutiques</b><span>Une base s&eacute;par&eacute;e par boutique, avec changement rapide.</span></div>
  <div class="carte"><b>Franc congolais et dollar</b><span>Un taux de change que vous modifiez vous-m&ecirc;me.</span></div>
  <div class="carte"><b>Sauvegarde</b><span>Une copie de vos donn&eacute;es en un bouton.</span></div>
  <div class="carte"><b>Acc&egrave;s prot&eacute;g&eacute;</b><span>Mot de passe et code de verrouillage &agrave; 4 chiffres.</span></div>
</div></section>

<section><h2>Comment &ccedil;a marche</h2>
<div class="etapes">
  <div class="etape"><b>Enregistrez vos produits</b><br><span>Nom, prix et quantit&eacute; en stock.</span></div>
  <div class="etape"><b>Vendez</b><br><span>Pay&eacute; ou &agrave; cr&eacute;dit : le stock et les dettes se mettent &agrave; jour.</span></div>
  <div class="etape"><b>Suivez votre argent</b><br><span>L&rsquo;accueil montre ce que vous avez encaiss&eacute; et ce qu&rsquo;on vous doit.</span></div>
</div></section>

<section><h2>Contact</h2>
<div class="contact">
  <p><b>{{ entreprise }}</b></p>
  {% if wa_num %}<p>WhatsApp : <a href="https://wa.me/{{ wa_num }}">{{ whatsapp }}</a></p>{% endif %}
  {% if email %}<p>E-mail : <a href="mailto:{{ email }}">{{ email }}</a></p>{% endif %}
  {% if facebook %}<p>Facebook : <a href="{{ facebook }}" target="_blank" rel="noopener">notre page</a></p>{% endif %}
</div></section>
</div>
<footer>&copy; 2026 CEDRICK BUSINESS<br>
<a href="/confidentialite">Confidentialit&eacute;</a> &middot; <a href="/mentions-legales">Mentions l&eacute;gales</a> &middot; <a href="/conditions">Conditions</a></footer>
</body></html>"""


@bp.route("/site")
def site():
    try:
        b = lire()[0]
    except Exception:
        b = {}
    try:
        from parametres import liens
        facebook = liens().get("facebook", "")
    except Exception:
        facebook = ""
    wa = b.get("whatsapp", "")
    return render_template_string(
        PAGE,
        entreprise=b.get("entreprise") or "Maison Microsoft Service",
        whatsapp=wa, wa_num="".join(c for c in wa if c.isdigit()),
        email=b.get("email", ""), facebook=facebook,
    )

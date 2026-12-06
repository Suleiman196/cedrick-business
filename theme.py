import re
from flask import Blueprint, session, request

bp = Blueprint("theme", __name__)

SV = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">%s</svg>'
ICONES = {
    "home": SV % '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h5v-6h4v6h5V10"/>',
    "cart": SV % '<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.6 11.5a2 2 0 0 0 2 1.5H18a2 2 0 0 0 2-1.5L21.5 7H6"/>',
    "box": SV % '<path d="M21 8l-9-5-9 5 9 5 9-5z"/><path d="M3 8v8l9 5 9-5V8"/><path d="M12 13v8"/>',
    "users": SV % '<circle cx="9" cy="8" r="3.5"/><path d="M2 20v-1a5 5 0 0 1 5-5h4a5 5 0 0 1 5 5v1"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7"/><path d="M19 14.5a5 5 0 0 1 3 4.5v1"/>',
    "menu": SV % '<path d="M4 7h16M4 12h16M4 17h16"/>',
}

BAR_CSS = """
.bas { position: fixed; left: 0; right: 0; bottom: 0; background: #fff; border-top: 1px solid #e5e7eb; display: flex; justify-content: space-around; padding: 8px 4px calc(10px + env(safe-area-inset-bottom, 0px)); z-index: 50; }
.bas a { text-decoration: none; color: #6b7280; font-size: .75em; text-align: center; flex: 1; font-weight: 600; }
.bas a svg { display: block; width: 24px; height: 24px; margin: 0 auto 4px; }
.bas a.on { color: #2f5a40; }
.bas a.on svg { stroke-width: 2.3; }
.plus { display: none; position: fixed; left: 12px; right: 12px; bottom: 84px; background: #fff; border-radius: 18px; box-shadow: 0 10px 30px rgba(15,23,42,.18); padding: 6px 4px; z-index: 60; }
.plus.ouvert { display: block; }
.plus a { display: block; padding: 14px 16px; text-decoration: none; color: #1d2b22; font-weight: 600; border-bottom: 1px solid #f0f2f1; }
.plus a:last-child { border-bottom: 0; }
"""

THEME_CSS = """
body { background: #f4f6f5 !important; color: #1d2b22; font-family: Roboto, "Segoe UI", Arial, sans-serif; padding-bottom: 100px !important; }
nav.menu { display: none !important; }
header { background: linear-gradient(160deg, #4a7c59, #2f5a40) !important; border-radius: 0 0 22px 22px !important; padding: 18px 16px 22px !important; text-align: left !important; box-shadow: none !important; }
header h1 { font-size: .78em !important; letter-spacing: 1.6px !important; opacity: .8; margin: 0 !important; text-transform: uppercase; }
header p { font-size: 1.45em !important; font-weight: 700; margin: 6px 0 0 !important; opacity: 1 !important; }
main { padding: 16px 14px !important; }
main > a[href="/"]:first-child { display: none !important; }
main a { text-decoration: none; }
.card { border-radius: 18px !important; border: 1px solid #e8ece9 !important; box-shadow: 0 2px 10px rgba(15,23,42,.05) !important; padding: 18px !important; overflow-x: auto; }
h2 { color: #2f5a40 !important; font-size: 1.1em !important; }
label { font-size: .85em; color: #4b5563; }
input:not([type=radio]):not([type=checkbox]):not([type=hidden]), select, textarea { border-radius: 10px !important; padding: 12px 14px !important; border: 1px solid #d1d5db !important; background: #fff !important; font-size: 1em !important; }
button, input[type=submit] { background: #2f5a40 !important; background-image: none !important; border-radius: 10px !important; box-shadow: none !important; font-weight: 700 !important; font-size: 1em !important; padding: 14px !important; }
input[type=radio] { accent-color: #2f5a40; width: 20px !important; height: 20px !important; }
label:has(input[value=paye]:checked) { background: #eaf4ee; }
label:has(input[value=credit]:checked) { background: #fff3e9; }
p[style*="color:red"]:empty { display: none; }
p[style*="color:red"] { background: #fdecea; padding: 10px 12px; border-radius: 10px; }
table { border-collapse: collapse; width: 100%; }
th { background: #f3f5f4 !important; color: #4b5563 !important; font-size: .75em !important; text-transform: uppercase; letter-spacing: .5px; padding: 10px 8px !important; }
td { padding: 12px 8px !important; border-bottom: 1px solid #eef0ef !important; font-size: .92em !important; }
.stat { border-radius: 14px !important; box-shadow: none !important; }
"""

SCRIPT = """<script>
document.querySelectorAll('p[style*="color:red"]').forEach(function (p) {
  if (/succ/i.test(p.textContent)) { p.style.color = '#2f855a'; p.style.background = '#eaf6ee'; }
});
</script>"""


def lien(href, nom, icone, actif):
    return '<a%s href="%s">%s%s</a>' % (' class="on"' if actif else '', href, ICONES[icone], nom)


def barre():
    p = request.path
    a = p == "/"
    v = p.startswith("/ventes")
    pr = p.startswith("/produits")
    c = p.startswith("/clients")
    x = not (a or v or pr or c)
    plus = '<a%s href="#" onclick="document.getElementById(\'plus-pro\').classList.toggle(\'ouvert\');return false;">%sPlus</a>' % (' class="on"' if x else '', ICONES["menu"])
    return ('<div class="bas" id="barre-pro">'
            + lien("/", "Accueil", "home", a) + lien("/ventes", "Ventes", "cart", v)
            + lien("/produits", "Produits", "box", pr) + lien("/clients", "Clients", "users", c)
            + plus + '</div>'
            '<div class="plus" id="plus-pro">'
            '<a href="/dettes">Dettes</a><a href="/finances">Finances</a>'
            '<a href="/boutiques">Boutiques</a><a href="/confidentialite">Confidentialit&eacute;</a>'
            '<a href="/deconnexion" style="color:#c0392b">Quitter</a></div>')


@bp.after_app_request
def appliquer(resp):
    try:
        if resp.status_code != 200 or resp.direct_passthrough:
            return resp
        if not resp.content_type.startswith("text/html") or not session.get("ok"):
            return resp
        data = resp.get_data(as_text=True)
        if "theme-pro" in data or "barre-pro" in data:
            return resp
        doctype = data.lstrip()[:9].lower() == "<!doctype"
        if doctype and 'class="bas"' in data:
            data = re.sub(r'<div class="bas">.*?</div>', lambda m: barre(), data, count=1, flags=re.S)
            data += '<style id="theme-pro">' + BAR_CSS + "</style>"
        elif not doctype:
            data += '<style id="theme-pro">' + BAR_CSS + THEME_CSS + "</style>" + barre() + SCRIPT
        else:
            return resp
        resp.set_data(data)
    except Exception:
        pass
    return resp


# parametres
ICONES["reglages"] = SV % '<path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12M20 18h0"/><circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="18" r="2"/>'


def barre():
    p = request.path
    gestion = ("/parametres", "/dettes", "/finances", "/boutiques", "/confidentialite")
    return ('<div class="bas" id="barre-pro">'
            + lien("/", "Accueil", "home", p == "/")
            + lien("/ventes", "Ventes", "cart", p.startswith("/ventes"))
            + lien("/produits", "Produits", "box", p.startswith("/produits"))
            + lien("/clients", "Clients", "users", p.startswith("/clients"))
            + lien("/parametres", "Param&egrave;tres", "reglages", p.startswith(gestion))
            + '</div>')

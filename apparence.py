from flask import Blueprint

bp = Blueprint("apparence", __name__)

SCRIPT = ("<script>try{var t=localStorage.getItem('taille');"
          "if(t){document.documentElement.style.zoom=t;}}catch(e){}</script>")

BASE = """<style id="palette-pro">
:root { --c1: #2f5468 !important; --c2: #3f7188 !important; }
html body header, html body .top, html body .hero, html body .haut { background: #355f73 !important; background-image: none !important; }
html body h2 { color: #355f73 !important; }
html body th { background: #eaf0f3 !important; color: #355f73 !important; }
html body details summary { color: #355f73 !important; }
html body .bas a.on { color: #355f73 !important; }
"""

BOUTONS = """html body .card, html body .carte:not(.jaune) { border: 2px solid #355f73 !important; box-shadow: none !important; }
html body main button:not([style*="background"]),
html body .card button:not([style*="background"]),
html body .carte button:not([style*="background"]),
html body input[type=submit] { background: #355f73 !important; background-image: none !important; color: #fff !important; }
"""


@bp.after_app_request
def appliquer(resp):
    try:
        if resp.status_code != 200 or resp.direct_passthrough or not resp.content_type.startswith("text/html"):
            return resp
        data = resp.get_data(as_text=True)
        if "palette-pro" in data:
            return resp
        if "<head>" in data:
            data = data.replace("<head>", "<head>" + SCRIPT, 1)
        elif data.lstrip()[:9].lower() != "<!doctype":
            data = SCRIPT + data
        else:
            data += SCRIPT
        css = BASE + ("" if "connexion-pro" in data else BOUTONS) + "</style>"
        resp.set_data(data + css)
    except Exception:
        pass
    return resp

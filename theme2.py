from flask import Blueprint, session

bp = Blueprint("theme2", __name__)

CSS = r"""
.card a { color: #2f5a40; font-weight: 700; }
@media (max-width: 700px) {
  .card table, .card tbody { display: block; width: 100%; }
  .card tr:has(th) { display: none; }
  .card tr { display: block; border: 1px solid #e8ece9; border-radius: 14px; padding: 6px 14px; margin-bottom: 10px; background: #fff; }
  .card td { display: flex; justify-content: space-between; align-items: center; gap: 12px; padding: 9px 0 !important; border-bottom: 1px dashed #eef0ef !important; text-align: right; }
  .card td:last-child { border-bottom: 0 !important; }
  .card td::before { content: attr(data-label); color: #6b7280; font-size: .75em; text-transform: uppercase; letter-spacing: .4px; text-align: left; flex-shrink: 0; }
  .card td:has(form) { flex-direction: column; align-items: stretch; text-align: left; }
  .card td form { width: 100%; display: flex; flex-direction: column; gap: 8px; }
  .card td input, .card td select { width: 100% !important; min-width: 0; }
}
"""

JS = r"""<script>
document.querySelectorAll('table').forEach(function (t) {
  var th = Array.prototype.map.call(t.querySelectorAll('tr:first-child th'), function (x) { return x.textContent.trim(); });
  t.querySelectorAll('tr').forEach(function (tr) {
    Array.prototype.forEach.call(tr.children, function (td, i) {
      if (td.tagName === 'TD') { td.setAttribute('data-label', th[i] || ''); }
    });
  });
});
var zone = document.querySelector('main') || document.body;
var walker = document.createTreeWalker(zone, NodeFilter.SHOW_TEXT);
var noeuds = [];
var n;
while ((n = walker.nextNode())) { noeuds.push(n); }
noeuds.forEach(function (nd) {
  var p = nd.parentNode;
  if (p && /^(SCRIPT|STYLE|TEXTAREA|OPTION|INPUT)$/.test(p.tagName)) { return; }
  nd.nodeValue = nd.nodeValue.replace(/(\d+)\.(\d{2})(?!\d)/g, function (m, a, b) {
    var e = a.replace(/\B(?=(\d{3})+(?!\d))/g, '\u00a0');
    return b === '00' ? e : e + ',' + b;
  });
});
</script>"""


@bp.after_app_request
def extra(resp):
    try:
        if resp.status_code != 200 or resp.direct_passthrough:
            return resp
        if not resp.content_type.startswith("text/html") or not session.get("ok"):
            return resp
        data = resp.get_data(as_text=True)
        if "extra-pro" in data or data.lstrip()[:9].lower() == "<!doctype":
            return resp
        data += '<style id="extra-pro">' + CSS + "</style>" + JS
        resp.set_data(data)
    except Exception:
        pass
    return resp

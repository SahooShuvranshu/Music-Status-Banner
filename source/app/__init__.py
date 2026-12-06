import logging
from hashlib import blake2b
from html import escape

from flask import Flask, Response, request

from app.modules.functions import make_about_page, make_svg_widget

logger = logging.getLogger(__name__)

FAVICON_SVG = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'>
<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0%' stop-color='#4F46E5'/><stop offset='55%' stop-color='#7C3AED'/><stop offset='100%' stop-color='#06B6D4'/></linearGradient></defs>
<rect width='100' height='100' rx='24' fill='url(#g)'/>
<path d='M42 66V30l30-6v34M42 40l30-6' fill='none' stroke='#FFF' stroke-width='6.5' stroke-linecap='round' stroke-linejoin='round'/>
<circle cx='34' cy='68' r='9.5' fill='#FFF'/>
<circle cx='64' cy='61' r='9.5' fill='#FFF'/>
</svg>"""


def _truncate(text: str, limit: int) -> str:
    clean = " ".join(text.split())
    return clean if len(clean) <= limit else f"{clean[: limit - 1].rstrip()}…"


def _render_error_svg(
    badge: str,
    title: str,
    subtitle: str,
    detail: str,
    accent: str,
    status: int,
) -> Response:
    safe_badge = escape(_truncate(badge, 24))
    safe_title = escape(_truncate(title, 34))
    safe_subtitle = escape(_truncate(subtitle, 52))
    safe_detail = escape(_truncate(detail, 56))
    error_svg = (
        '<svg width="495" height="160" viewBox="0 0 495 160" xmlns="http://www.w3.org/2000/svg">'
        "<defs>"
        '<linearGradient id="err-bg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#0a0f0c"/>'
        '<stop offset="100%" stop-color="#111614"/>'
        "</linearGradient>"
        "</defs>"
        '<rect x="0.5" y="0.5" width="494" height="159" rx="14" fill="url(#err-bg)" stroke="#232c27"/>'
        f'<circle cx="66" cy="80" r="32" fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-opacity="0.35"/>'
        f'<path d="M66 64v18m0 7v3" stroke="{accent}" stroke-width="3.5" stroke-linecap="round"/>'
        f'<rect x="118" y="30" width="136" height="22" rx="11" fill="{accent}" fill-opacity="0.16" stroke="{accent}" stroke-opacity="0.4"/>'
        f'<text x="186" y="45" text-anchor="middle" fill="{accent}" '
        'font-family="-apple-system, BlinkMacSystemFont, Segoe UI, sans-serif" font-size="10.5" font-weight="700" letter-spacing="0.8">'
        f"{safe_badge}</text>"
        f'<text x="118" y="80" fill="#f8fafc" '
        'font-family="-apple-system, BlinkMacSystemFont, Segoe UI, sans-serif" font-size="17" font-weight="700">'
        f"{safe_title}</text>"
        f'<text x="118" y="104" fill="#a1a1aa" '
        'font-family="-apple-system, BlinkMacSystemFont, Segoe UI, sans-serif" font-size="12.5">'
        f"{safe_subtitle}</text>"
        f'<text x="118" y="126" fill="#71717a" '
        'font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11">'
        f"{safe_detail}</text>"
        "</svg>"
    )
    resp = Response(response=error_svg, mimetype="image/svg+xml", status=status)
    resp.headers["Cache-Control"] = "no-store"
    return resp



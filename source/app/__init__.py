import logging
from hashlib import blake2b
from html import escape
from pathlib import Path

from flask import Flask, Response, request

from app.modules.functions import make_about_page, make_svg_widget

logger = logging.getLogger(__name__)

FAVICON_SVG = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'>
<defs>
  <linearGradient id='g' x1='0' y1='0' x2='1' y2='1'>
    <stop offset='0%' stop-color='#18181b'/>
    <stop offset='100%' stop-color='#09090b'/>
  </linearGradient>
  <linearGradient id='shine' x1='0' y1='0' x2='0' y2='1'>
    <stop offset='0%' stop-color='#ffffff' stop-opacity='0.28'/>
    <stop offset='45%' stop-color='#ffffff' stop-opacity='0.04'/>
    <stop offset='100%' stop-color='#ffffff' stop-opacity='0'/>
  </linearGradient>
</defs>
<rect width='100' height='100' rx='24' fill='url(#g)' stroke='#ffffff' stroke-opacity='0.22' stroke-width='2'/>
<rect x='3' y='3' width='94' height='94' rx='21' fill='url(#shine)'/>
<path d='M42 66V30l30-6v34M42 40l30-6' fill='none' stroke='#ffffff' stroke-width='6.5' stroke-linecap='round' stroke-linejoin='round'/>
<circle cx='34' cy='68' r='9.5' fill='#ffffff'/>
<circle cx='64' cy='61' r='9.5' fill='#ffffff'/>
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


def create_app() -> Flask:
    app: Flask = Flask(__name__)

    @app.after_request
    def add_security_headers(resp: Response) -> Response:
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        resp.headers.setdefault("Access-Control-Allow-Origin", "*")
        return resp

    @app.route("/about")
    def about() -> Response:
        """Display setup instructions as well as the current song."""
        try:
            resp: Response = Response(
                response=make_about_page(),
                mimetype="text/html",
            )
            resp.headers["Cache-Control"] = "s-maxage=1"
            return resp
        except Exception:
            logger.exception("Error loading about page")
            error_html = (
                "<!DOCTYPE html><html><body>"
                "<h1>Unable to Load Showcase</h1>"
                "<p>Please verify server configuration and try again.</p>"
                "</body></html>"
            )
            err_resp = Response(response=error_html, mimetype="text/html", status=500)
            err_resp.headers["Cache-Control"] = "no-store"
            return err_resp

    @app.route("/favicon.ico")
    def favicon() -> Response:
        resp: Response = Response(response=FAVICON_SVG, mimetype="image/svg+xml")
        resp.headers["Cache-Control"] = "public, max-age=86400"
        return resp

    @app.route("/logo.png")
    def logo_png() -> Response:
        logo_path = Path(app.static_folder or "") / "logo.png"
        resp: Response = Response(response=logo_path.read_bytes(), mimetype="image/png")
        resp.headers["Cache-Control"] = "public, max-age=86400"
        return resp

    @app.route("/robots.txt")
    def robots_txt() -> Response:
        body = (
            "User-agent: *\n"
            "Allow: /\n"
            "Sitemap: https://music-status-banner.vercel.app/sitemap.xml\n"
        )
        resp = Response(response=body, mimetype="text/plain")
        resp.headers["Cache-Control"] = "public, max-age=86400"
        return resp

    @app.route("/sitemap.xml")
    def sitemap_xml() -> Response:
        xml = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            "  <url><loc>https://music-status-banner.vercel.app/about</loc><changefreq>weekly</changefreq><priority>1.0</priority></url>\n"
            "  <url><loc>https://music-status-banner.vercel.app/</loc><changefreq>always</changefreq><priority>0.8</priority></url>\n"
            "</urlset>\n"
        )
        resp = Response(response=xml, mimetype="application/xml")
        resp.headers["Cache-Control"] = "public, max-age=86400"
        return resp

    @app.route("/llms.txt")
    def llms_txt() -> Response:
        body = (
            "# Music Status Banner\n\n"
            "> Server-rendered monochrome liquid-glass SVG playback banners for GitHub profiles and websites.\n"
            "> Free and keyless with ListenBrainz; also supports Spotify Direct and Last.fm.\n\n"
            "## Key URLs\n"
            "- Live Studio & Configurator: https://music-status-banner.vercel.app/about\n"
            "- SVG Widget Endpoint: https://music-status-banner.vercel.app/?username=YOUR_LISTENBRAINZ_USERNAME&theme=glass&adaptive=true\n"
            "- GitHub Repository: https://github.com/SahooShuvranshu/Music-Status-Banner\n"
            "- Release v1.0.0: https://github.com/SahooShuvranshu/Music-Status-Banner/releases/tag/v1.0.0\n\n"
            "## Query Parameters\n"
            "- `username`: ListenBrainz handle (keyless, no server setup needed)\n"
            "- `provider`: `auto` | `listenbrainz` | `spotify` | `lastfm`\n"
            "- `theme`: `default` | `dark` | `glass` | `tokyo` | `catppuccin` | `retro` | `apple`\n"
            "- `layout`: `card` | `compact` | `minimal` | `history`\n"
            "- `eq_style`: `bars` | `wave` | `glow`\n"
            "- `eq_color`: hex (e.g. `FFFFFF`) or `rainbow`\n"
            "- `adaptive`, `blur`, `spin`, `progress`, `clean_title`: `true` | `false`\n"
        )
        resp = Response(response=body, mimetype="text/plain; charset=utf-8")
        resp.headers["Cache-Control"] = "public, max-age=86400"
        return resp

    @app.route("/link")
    def link_alias() -> Response:
        """Backward-compatible alias for /about."""
        return about()

    @app.route(rule="/", defaults={"path": ""})
    @app.route(rule="/<path:path>")
    def catch_all(path: str) -> Response:
        """Catch all requests and return the rendered SVG."""
        try:
            svg_body = make_svg_widget()
            etag = blake2b(svg_body.encode("utf-8"), digest_size=16).hexdigest()
            if request.if_none_match.contains(etag):
                not_mod = Response(status=304)
                not_mod.set_etag(etag)
                not_mod.headers["Cache-Control"] = "s-maxage=1"
                return not_mod
            resp: Response = Response(
                response=svg_body,
                mimetype="image/svg+xml",
            )
            resp.set_etag(etag)
            resp.headers["Cache-Control"] = "s-maxage=1"
            return resp
        except (ValueError, TypeError) as exc:
            return _render_error_svg(
                badge="INVALID PARAMETER",
                title="Invalid Banner Parameter",
                subtitle="Check theme, provider, eq_color, or username.",
                detail=str(exc),
                accent="#fbbf24",
                status=400,
            )
        except OSError as exc:
            return _render_error_svg(
                badge="SETUP REQUIRED",
                title="No Music Provider Configured",
                subtitle="Set LISTENBRAINZ_USERNAME or pass ?username=...",
                detail=str(exc),
                accent="#1ed760",
                status=503,
            )
        except Exception:
            logger.exception("Error rendering widget")
            return _render_error_svg(
                badge="PROVIDER ERROR",
                title="Unable to Fetch Playback Data",
                subtitle="Upstream API timed out or rejected the key.",
                detail="Check provider credentials or try ListenBrainz.",
                accent="#f87171",
                status=502,
            )

    @app.route("/health")
    def health() -> Response:
        """Health check endpoint."""
        return Response(response="OK", mimetype="text/plain", status=200)

    return app

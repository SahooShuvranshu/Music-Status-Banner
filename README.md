<div align="center">

<img src="Images/logo.png" width="96" alt="Music Status Banner Logo" />

# 🎵 Music Status Banner

**Real-time, server-rendered SVG music status banners for your GitHub profile &amp; website.**  
Powered by **ListenBrainz (Free &amp; Keyless)**, **Spotify**, and **Last.fm**.

[![Live Preview](https://music-status-banner.vercel.app/?recently_playing=true&spin=false&blur=true&eq_color=rainbow&theme=glass)](https://music-status-banner.vercel.app/about)

<p>
  <a href="#-api-status--free-setup">API Status</a> •
  <a href="#-provider-comparison">Providers</a> •
  <a href="#-how-it-works">How It Works</a> •
  <a href="#-quick-start--deployment">Quick Start</a> •
  <a href="#-customization">Customization</a> •
  <a href="#-style-gallery">Gallery</a> •
  <a href="#-project-structure">Files</a>
</p>

<!-- Tech Stack & Providers -->
[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0+-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![Pillow](https://img.shields.io/badge/Pillow-Color%20Engine-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python-pillow.org)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](source/Dockerfile)
[![Vercel](https://img.shields.io/badge/Vercel-Serverless-000000?style=for-the-badge&logo=vercel&logoColor=white)](source/vercel.json)

[![ListenBrainz](https://img.shields.io/badge/ListenBrainz-Free%20%26%20Keyless-353070?style=for-the-badge&logo=musicbrainz&logoColor=white)](https://listenbrainz.org)
[![Spotify](https://img.shields.io/badge/Spotify-API-1DB954?style=for-the-badge&logo=spotify&logoColor=white)](https://developer.spotify.com/documentation/web-api/)
[![Last.fm](https://img.shields.io/badge/Last.fm-Pro%20API-D51007?style=for-the-badge&logo=lastdotfm&logoColor=white)](https://www.last.fm/api)

<!-- Project & Community Stats -->
[![Live Demo](https://img.shields.io/badge/Live%20Showcase-Open%20Builder-0070F3?style=for-the-badge&logo=vercel)](https://music-status-banner.vercel.app/about)
[![CI](https://img.shields.io/github/actions/workflow/status/SahooShuvranshu/Music-Status-Banner/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/SahooShuvranshu/Music-Status-Banner/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-GPL--3.0-success?style=for-the-badge)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen?style=for-the-badge)](CONTRIBUTING.md)
[![Discord](https://img.shields.io/badge/Discord-Join%20Server-5865F2?style=for-the-badge&logo=discord&logoColor=white)](https://discord.gg/EdbUJHNv9J)

[![GitHub Stars](https://img.shields.io/github/stars/SahooShuvranshu/Music-Status-Banner?style=for-the-badge&color=FFD700&logo=star)](https://github.com/SahooShuvranshu/Music-Status-Banner/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/SahooShuvranshu/Music-Status-Banner?style=for-the-badge&color=E91E63&logo=git)](https://github.com/SahooShuvranshu/Music-Status-Banner/network/members)
[![GitHub Issues](https://img.shields.io/github/issues/SahooShuvranshu/Music-Status-Banner?style=for-the-badge&logo=issue&color=red)](https://github.com/SahooShuvranshu/Music-Status-Banner/issues)
[![Last Commit](https://img.shields.io/github/last-commit/SahooShuvranshu/Music-Status-Banner?style=for-the-badge&color=orange&logo=git)](https://github.com/SahooShuvranshu/Music-Status-Banner/commits/main)

</div>

---

<div align="center">
  <h3>Visitors 👀:</h3>
  <img src="https://count.getloli.com/@MusicStatusBanner?theme=3d-num&darkmode=1" alt="Visitor Counter" />
</div>

---

## ⚠️ API Status & Free Setup

> [!WARNING]
> **Important Changes to Spotify &amp; Last.fm:**
> - **Spotify** restricts free developer API access for many accounts and new applications.
> - **Last.fm** requires a paid **Last.fm Pro (\$4.99/mo)** subscription to create or use API keys starting **December 1, 2026**.

> [!TIP]
> **Recommended 100% Free Alternative — ListenBrainz:**  
> **[ListenBrainz](https://listenbrainz.org)** (by MetaBrainz) is completely **free, open-source, and requires NO API key** to read your listening activity. You can connect Spotify directly in ListenBrainz Settings, or scrobble from Spotify, Apple Music, YouTube Music, Plex, Jellyfin, Web Scrobbler, and Pano Scrobbler.

---

## ✨ Features

- **Pure Server-Side SVG** — Zero client-side JS; renders natively in GitHub Markdown with `1s` edge caching.
- **Multi-Provider Cascade (`provider=auto`)** — Automatically checks **Spotify → ListenBrainz → Last.fm**.
- **Automatic Cover Art Fallback** — Uses Cover Art Archive (`release_mbid`) and the keyless **iTunes Search API** when album art is missing.
- **Adaptive Theming** — Extracts dominant album colors via Pillow (`1×1` LANCZOS) for equalizer bars and glass/blur contrast.
- **Interactive Showcase (`/about`)** — Built-in live banner customizer with real-time preview and one-click URL copy.

---

## 🔀 Provider Comparison

| Provider | Cost | Credentials Required | `recently_playing` | Spotify Scan (`scan=true`) |
| :--- | :--- | :--- | :---: | :---: |
| **ListenBrainz** *(Recommended)* | **100% Free** | `LISTENBRAINZ_USERNAME` only | ✅ Yes | ❌ No |
| **Spotify Direct** | Free *(Restricted)* | `CLIENT_ID`, `CLIENT_SECRET`, `REFRESH_TOKEN` | ✅ Yes | ✅ Yes |
| **Last.fm** | **Pro (\$4.99/mo)** *(from Dec 1, 2026)* | `LASTFM_API_KEY`, `LASTFM_USERNAME` | ✅ Yes | ❌ No |

---

## ⚙️ How It Works

<div align="center">

```mermaid
flowchart TD
    A["GitHub README / Browser"] -->|"GET /?theme=glass&adaptive=true"| B["Flask Router (app/__init__.py)"]
    B --> C["Parse Query Args (ParsedArgs)"]
    C --> D{"Provider Cascade"}
    D -->|"1. If configured"| E["Spotify API"]
    D -->|"2. Free & Keyless"| F["ListenBrainz API"]
    D -->|"3. Pro Key"| G["Last.fm API"]
    E & F & G --> H["Normalize Track + Cover Art"]
    H -->|"Missing art?"| I["Cover Art Archive / iTunes API"]
    H & I --> J["Base64 Inline + Pillow Color (LRU Cache)"]
    J --> K["Render widget.html -> image/svg+xml"]
```

</div>

1. **Request & Parsing**: GitHub (or a browser) requests `/` with query options (`theme`, `provider`, `adaptive`, `blur`, `spin`, `eq_color`, `recently_playing`). `ParsedArgs` validates and normalizes every parameter.
2. **Provider Cascade**: In `provider=auto` mode, `get_track_with_provider()` checks **Spotify** → **ListenBrainz** → **Last.fm** and normalizes the track into a unified structure.
3. **Cover Art & Color Extraction**: `ImageLoader` fetches album art (falling back to **Cover Art Archive** or the keyless **iTunes Search API**), Base64-encodes it for self-contained SVG embedding, and uses **Pillow** (`1×1` LANCZOS) to extract the dominant color when `adaptive=true`. Both are cached in-memory (`OrderedDict`, 300s TTL, max 256 items).
4. **SVG Output**: Flask renders [widget.html](source/app/templates/widget.html) as a `495×160` SVG (`image/svg+xml`) with CSS animations and `Cache-Control: s-maxage=1`.

---

## 🧠 Architecture Mindmap

<div align="center">

```mermaid
mindmap
  root((Music Status Banner))
    Providers
      ListenBrainz (Free & Keyless)
      Spotify Direct (OAuth Refresh)
      Last.fm (Pro API Key)
    Image & Color Engine
      Cover Art Archive (MBID)
      iTunes Search API (Fallback)
      Pillow 1x1 Dominant Color
      LRU Base64 & Color Cache (300s)
    SVG Renderer
      495x160 foreignObject SVG
      Light / Dark / Glass Themes
      CSS Equalizer & Vinyl Spin
      Spotify Scannable Code
    Deployment
      Vercel Serverless
      Render & Railway
      Docker & Local Flask
```

</div>

---


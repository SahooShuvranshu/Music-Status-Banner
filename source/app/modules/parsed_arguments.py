import re
from dataclasses import dataclass
from enum import Enum
from typing import Any

from app.modules.colors import COLORS
from werkzeug.datastructures import MultiDict

USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
HEX_COLOR_PATTERN = re.compile(r"^[0-9a-fA-F]{6}$")


class THEME(Enum):
    LIGHT = "light"
    DARK = "dark"
    GLASS = "glass"
    APPLE = "apple"
    TOKYO = "tokyo"
    CATPPUCCIN = "catppuccin"
    RETRO = "retro"


class LAYOUT(Enum):
    CARD = "card"
    COMPACT = "compact"
    MINIMAL = "minimal"
    HISTORY = "history"


class EQ_STYLE(Enum):
    BARS = "bars"
    WAVE = "wave"
    NONE = "none"


class SOURCE(Enum):
    AUTO = "auto"
    SPOTIFY = "spotify"
    YOUTUBE = "youtube"
    YTMUSIC = "ytmusic"
    YMUSIC = "ymusic"
    NUCLEAR = "nuclear"
    SOUNDCLOUD = "soundcloud"
    APPLE = "apple"
    LISTENBRAINZ = "listenbrainz"
    LASTFM = "lastfm"


class PROVIDER(Enum):
    AUTO = "auto"
    SPOTIFY = "spotify"
    LISTENBRAINZ = "listenbrainz"
    LASTFM = "lastfm"


class CONSTANTS:
    HEX_CODE_LENGTH: int = 6
    MIN_WIDGET_WIDTH: int = 400
    MAX_WIDGET_WIDTH: int = 800


@dataclass(frozen=True)

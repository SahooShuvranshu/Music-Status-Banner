from os import getenv

from app.modules.paths import PATHS
from dotenv import load_dotenv


def _clean_env(name: str) -> str | None:
    value = getenv(name)
    if value is None:
        return None
    stripped = value.strip()
    return stripped if stripped else None


class ENV_VARS:
    load_dotenv(PATHS.ROOT_DIRECTORY / ".env")

    REFRESH_TOKEN: str | None = _clean_env("REFRESH_TOKEN")
    CLIENT_ID: str | None = _clean_env("CLIENT_ID")
    CLIENT_SECRET: str | None = _clean_env("CLIENT_SECRET")
    LASTFM_API_KEY: str | None = _clean_env("LASTFM_API_KEY")
    LASTFM_USERNAME: str | None = _clean_env("LASTFM_USERNAME")
    LISTENBRAINZ_USERNAME: str | None = _clean_env("LISTENBRAINZ_USERNAME")

    @classmethod
    def has_spotify(cls) -> bool:
        return all({cls.REFRESH_TOKEN, cls.CLIENT_ID, cls.CLIENT_SECRET})

    @classmethod
    def has_lastfm(cls) -> bool:
        return all({cls.LASTFM_API_KEY, cls.LASTFM_USERNAME})

    @classmethod
    def has_listenbrainz(cls) -> bool:
        return bool(cls.LISTENBRAINZ_USERNAME)

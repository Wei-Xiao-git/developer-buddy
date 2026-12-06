"""Read only server-side configuration; callers never display credential values."""
import os
from dataclasses import dataclass, field

from buddy import config
from buddy.provider import ModelUnavailable


@dataclass(frozen=True)
class ModelSettings:
    provider: str
    api_key: str = field(repr=False)
    model: str


def read_settings(secrets=None):
    def value(name, default=""):
        configured = os.environ.get(name)
        if configured:
            return configured.strip()
        if secrets is not None:
            try:
                return str(secrets.get(name, default)).strip()
            except (FileNotFoundError, KeyError):
                pass
        return default

    provider = config.MODEL_PROVIDER.strip().lower()
    if provider == "deepseek":
        return ModelSettings(provider, value("DEEPSEEK_API_KEY"),
                             value("DEEPSEEK_MODEL") or config.DEEPSEEK_MODEL)
    if provider == "gemini":
        return ModelSettings(provider, value("GEMINI_API_KEY") or value("GOOGLE_API_KEY"),
                             value("GEMINI_MODEL") or config.GEMINI_MODEL)
    raise ModelUnavailable('Invalid MODEL_PROVIDER in buddy/config.py. Choose "deepseek" or "gemini".')

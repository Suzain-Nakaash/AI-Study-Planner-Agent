"""
Configuration package — loads environment variables and app settings.
"""

from app.config.settings import get_settings, Settings

__all__ = ["get_settings", "Settings"]

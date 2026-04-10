"""Construct Plaid API client from app settings."""

from functools import lru_cache

from plaid.api import plaid_api
from plaid.api_client import ApiClient
from plaid.configuration import Configuration

from app.config import get_settings, plaid_host_for_env


@lru_cache
def get_plaid_api() -> plaid_api.PlaidApi:
    """Singleton Plaid API client (credentials from env)."""
    settings = get_settings()
    host = plaid_host_for_env(settings.plaid_env)
    configuration = Configuration(host=host)
    configuration.api_key["clientId"] = settings.plaid_client_id
    configuration.api_key["secret"] = settings.plaid_secret
    api_client = ApiClient(configuration)
    return plaid_api.PlaidApi(api_client)

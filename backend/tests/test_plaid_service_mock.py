"""Plaid service uses real SDK; smoke-test helpers with mocked client in future."""

from unittest.mock import MagicMock, patch

from app.services import plaid_service


@patch("app.services.plaid_service.get_plaid_api")
def test_create_link_token_uses_plaid(mock_get_api):
    mock_client = MagicMock()
    mock_get_api.return_value = mock_client
    mock_client.link_token_create.return_value.to_dict.return_value = {"link_token": "link-sandbox-xxx"}

    # Patch _as_dict path: link_token_create returns object with to_dict
    class R:
        def to_dict(self):
            return {"link_token": "link-sandbox-xxx"}

    mock_client.link_token_create.return_value = R()

    token = plaid_service.create_link_token("user-1")
    assert token == "link-sandbox-xxx"

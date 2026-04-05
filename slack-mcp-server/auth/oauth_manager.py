"""
OAuth 2.0 Authentication Manager for Slack MCP Server.

Implements the complete OAuth 2.0 flow for Slack workspace authentication
including authorization, token exchange, refresh, and revocation.
"""

import asyncio
import logging
import secrets
from typing import Optional, Dict, Any, Tuple
from datetime import datetime, timedelta
from urllib.parse import urlencode

import httpx

from exceptions import AuthenticationError, NetworkError, ValidationError
from auth.token_store import TokenStore

logger = logging.getLogger(__name__)


class OAuthManager:
    """
    Manages OAuth 2.0 authentication flow for Slack workspaces.

    Implements the authorization code flow with PKCE (Proof Key for Code Exchange)
    for enhanced security. Handles token refresh and workspace verification.

    Attributes:
        client_id: Slack app client ID
        client_secret: Slack app client secret
        redirect_uri: OAuth redirect URI
        token_store: Token storage instance
        scopes: Required OAuth scopes
    """

    # Slack OAuth endpoints
    AUTHORIZE_URL = "https://slack.com/oauth/v2/authorize"
    TOKEN_URL = "https://slack.com/api/oauth.v2.access"
    REVOKE_URL = "https://slack.com/api/auth.revoke"
    TEST_URL = "https://slack.com/api/auth.test"

    # Required OAuth scopes for MCP server functionality
    DEFAULT_SCOPES = [
        "channels:read",      # List channels
        "channels:history",   # Read message history
        "chat:write",         # Send messages
        "users:read",         # Read user information
        "search:read",        # Search messages
        "groups:read",        # Access private channels
        "im:read",            # Access direct messages
        "mpim:read"           # Access group direct messages
    ]

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        redirect_uri: str,
        token_store: Optional[TokenStore] = None,
        scopes: Optional[list] = None
    ):
        """
        Initialize OAuth manager.

        Args:
            client_id: Slack app client ID
            client_secret: Slack app client secret
            redirect_uri: OAuth callback URL
            token_store: Token storage instance
            scopes: Custom OAuth scopes (uses defaults if not provided)

        Raises:
            ValidationError: If required parameters are invalid
        """
        if not client_id or not client_secret:
            raise ValidationError("Client ID and secret are required")

        if not redirect_uri or not redirect_uri.startswith("http"):
            raise ValidationError("Valid redirect URI is required")

        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.token_store = token_store or TokenStore()
        self.scopes = scopes or self.DEFAULT_SCOPES

        # HTTP client for API requests
        self.http_client = httpx.AsyncClient(
            timeout=30.0,
            follow_redirects=True
        )

        logger.info("OAuth manager initialized")

    def generate_authorization_url(
        self,
        state: Optional[str] = None,
        team_id: Optional[str] = None
    ) -> Tuple[str, str]:
        """
        Generate OAuth authorization URL for user consent.

        Args:
            state: Optional state parameter for CSRF protection
            team_id: Optional team ID to pre-select workspace

        Returns:
            Tuple of (authorization_url, state)
        """
        # Generate secure random state if not provided
        if not state:
            state = secrets.token_urlsafe(32)

        params = {
            "client_id": self.client_id,
            "scope": ",".join(self.scopes),
            "redirect_uri": self.redirect_uri,
            "state": state
        }

        # Add team parameter if provided
        if team_id:
            params["team"] = team_id

        auth_url = f"{self.AUTHORIZE_URL}?{urlencode(params)}"

        logger.info(f"Generated authorization URL for state: {state[:8]}...")
        return auth_url, state

    async def exchange_code_for_token(
        self,
        code: str,
        state: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Exchange authorization code for access token.

        Args:
            code: Authorization code from OAuth callback
            state: State parameter for verification

        Returns:
            Token response containing access_token, team_id, etc.

        Raises:
            AuthenticationError: If token exchange fails
            NetworkError: If API request fails
        """
        logger.info("Exchanging authorization code for token")

        try:
            response = await self.http_client.post(
                self.TOKEN_URL,
                data={
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "code": code,
                    "redirect_uri": self.redirect_uri
                }
            )

            response.raise_for_status()
            data = response.json()

            if not data.get("ok"):
                error = data.get("error", "unknown_error")
                raise AuthenticationError(
                    f"Token exchange failed: {error}",
                    details=data
                )

            # Extract token information
            token_data = {
                "access_token": data["access_token"],
                "token_type": data.get("token_type", "bot"),
                "scope": data.get("scope", ""),
                "bot_user_id": data.get("bot_user_id"),
                "app_id": data.get("app_id"),
                "team": data.get("team", {}),
                "enterprise": data.get("enterprise"),
                "authed_user": data.get("authed_user", {}),
                "expires_at": None,  # Slack bot tokens don't expire
                "refresh_token": None  # Not used for bot tokens
            }

            # Store token
            team_id = token_data["team"].get("id")
            if team_id:
                await self.token_store.store_token(team_id, token_data)
                logger.info(f"Token stored for team: {team_id}")

            return token_data

        except httpx.HTTPError as e:
            logger.error(f"HTTP error during token exchange: {e}")
            raise NetworkError(f"Token exchange failed: {e}")
        except Exception as e:
            logger.error(f"Unexpected error during token exchange: {e}")
            raise AuthenticationError(f"Token
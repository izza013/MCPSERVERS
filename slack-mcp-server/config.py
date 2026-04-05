"""
Configuration management for Slack MCP Server.

Handles loading and validation of configuration from environment variables
and configuration files. Follows security best practices for credential storage.
"""

import os
import logging
from typing import Optional, Dict, Any
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class Config:
    """
    Configuration container for Slack MCP Server.
    
    All sensitive credentials are loaded from environment variables
    to prevent hardcoding secrets in the codebase.
    
    Attributes:
        slack_bot_token: Slack Bot User OAuth Token
        slack_app_token: Slack App-Level Token (for Socket Mode)
        workspace_id: Slack Workspace ID
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        rate_limit_tier: Slack API rate limit tier (1-4)
        max_retries: Maximum retry attempts for failed requests
        retry_delay: Base delay for exponential backoff (seconds)
    """
    
    slack_bot_token: Optional[str] = field(default=None)
    slack_app_token: Optional[str] = field(default=None)
    workspace_id: Optional[str] = field(default=None)
    log_level: str = field(default="INFO")
    rate_limit_tier: int = field(default=3)
    max_retries: int = field(default=3)
    retry_delay: float = field(default=1.0)
    
    def __post_init__(self) -> None:
        """Load configuration from environment variables."""
        self._load_from_env()
        self._configure_logging()
    
    def _load_from_env(self) -> None:
        """
        Load configuration from environment variables.
        
        Environment variables:
            SLACK_BOT_TOKEN: Bot User OAuth Token
            SLACK_APP_TOKEN: App-Level Token
            SLACK_WORKSPACE_ID: Workspace ID
            LOG_LEVEL: Logging level
            RATE_LIMIT_TIER: API rate limit tier
            MAX_RETRIES: Maximum retry attempts
            RETRY_DELAY: Base retry delay
        """
        self.slack_bot_token = os.getenv("SLACK_BOT_TOKEN")
        self.slack_app_token = os.getenv("SLACK_APP_TOKEN")
        self.workspace_id = os.getenv("SLACK_WORKSPACE_ID")
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        
        # Load numeric configurations with defaults
        try:
            self.rate_limit_tier = int(
                os.getenv("RATE_LIMIT_TIER", "3")
            )
            self.max_retries = int(
                os.getenv("MAX_RETRIES", "3")
            )
            self.retry_delay = float(
                os.getenv("RETRY_DELAY", "1.0")
            )
        except ValueError as e:
            logger.warning(f"Invalid numeric config, using defaults: {e}")
    
    def _configure_logging(self) -> None:
        """Configure logging based on log level setting."""
        numeric_level = getattr(logging, self.log_level.upper(), logging.INFO)
        logging.getLogger().setLevel(numeric_level)
    
    def validate(self) -> bool:
        """
        Validate configuration completeness.
        
        Returns:
            True if configuration is valid, False otherwise
        """
        # For MVP, we'll validate that at least bot token is present
        # Full OAuth implementation will be added in SINDH-15
        
        if not self.slack_bot_token:
            logger.error("SLACK_BOT_TOKEN is required")
            return False
        
        if not self.slack_bot_token.startswith("xoxb-"):
            logger.error("Invalid SLACK_BOT_TOKEN format")
            return False
        
        if self.rate_limit_tier not in [1, 2, 3, 4]:
            logger.error("RATE_LIMIT_TIER must be 1-4")
            return False
        
        if self.max_retries < 0:
            logger.error("MAX_RETRIES must be non-negative")
            return False
        
        if self.retry_delay < 0:
            logger.error("RETRY_DELAY must be non-negative")
            return False
        
        logger.info("Configuration validation passed")
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert configuration to dictionary.
        
        Sensitive fields are masked for security.
        
        Returns:
            Dictionary representation of configuration
        """
        return {
            "slack_bot_token": self._mask_token(self.slack_bot_token),
            "slack_app_token": self._mask_token(self.slack_app_token),
            "workspace_id": self.workspace_id,
            "log_level": self.log_level,
            "rate_limit_tier": self.rate_limit_tier,
            "max_retries": self.max_retries,
            "retry_delay": self.retry_delay
        }
    
    @staticmethod
    def _mask_token(token: Optional[str]) -> str:
        """
        Mask sensitive token for logging.
        
        Args:
            token: Token to mask
            
        Returns:
            Masked token string
        """
        if not token:
            return "None"
        if len(token) < 8:
            return "***"
        return f"{token[:4]}...{token[-4:]}"
    
    def __repr__(self) -> str:
        """String representation with masked sensitive data."""
        return f"Config({self.to_dict()})"

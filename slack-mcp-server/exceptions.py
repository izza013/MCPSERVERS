"""
Custom exception classes for Slack MCP Server.

Provides structured error handling with specific exception types
for different failure scenarios.
"""


class SlackMCPError(Exception):
    """
    Base exception for all Slack MCP Server errors.
    
    All custom exceptions inherit from this base class to enable
    catch-all error handling when needed.
    """
    
    def __init__(self, message: str, details: dict = None):
        """
        Initialize exception with message and optional details.
        
        Args:
            message: Human-readable error message
            details: Optional dictionary with additional error context
        """
        super().__init__(message)
        self.message = message
        self.details = details or {}
    
    def __str__(self) -> str:
        """String representation of the error."""
        if self.details:
            return f"{self.message} | Details: {self.details}"
        return self.message


class ConfigurationError(SlackMCPError):
    """
    Raised when configuration is invalid or incomplete.
    
    Examples:
        - Missing required environment variables
        - Invalid token format
        - Invalid numeric configuration values
    """
    pass


class ProtocolError(SlackMCPError):
    """
    Raised when MCP protocol communication fails.
    
    Examples:
        - Invalid tool name
        - Missing required arguments
        - Malformed request/response
        - Protocol version mismatch
    """
    pass


class AuthenticationError(SlackMCPError):
    """
    Raised when Slack authentication fails.
    
    Examples:
        - Invalid or expired token
        - Insufficient permissions
        - Workspace access denied
    
    Note: Full implementation in SINDH-15
    """
    pass


class RateLimitError(SlackMCPError):
    """
    Raised when Slack API rate limit is exceeded.
    
    Includes retry-after information for exponential backoff.
    
    Attributes:
        retry_after: Seconds to wait before retrying
    """
    
    def __init__(self, message: str, retry_after: int = 60, details: dict = None):
        """
        Initialize rate limit error.
        
        Args:
            message: Error message
            retry_after: Seconds to wait before retry
            details: Additional error context
        """
        super().__init__(message, details)
        self.retry_after = retry_after


class SlackAPIError(SlackMCPError):
    """
    Raised when Slack API returns an error response.
    
    Attributes:
        error_code: Slack API error code
        status_code: HTTP status code
    
    Note: Full implementation in subsequent tickets
    """
    
    def __init__(
        self,
        message: str,
        error_code: str = None,
        status_code: int = None,
        details: dict = None
    ):
        """
        Initialize Slack API error.
        
        Args:
            message: Error message
            error_code: Slack API error code
            status_code: HTTP status code
            details: Additional error context
        """
        super().__init__(message, details)
        self.error_code = error_code
        self.status_code = status_code


class ValidationError(SlackMCPError):
    """
    Raised when input validation fails.
    
    Examples:
        - Invalid argument types
        - Missing required fields
        - Value out of acceptable range
    """
    pass


class NetworkError(SlackMCPError):
    """
    Raised when network communication fails.
    
    Examples:
        - Connection timeout
        - DNS resolution failure
        - Network unreachable
    """
    pass

"""Pydantic models for request/response validation."""

from pydantic import BaseModel, Field


class CleanRequest(BaseModel):
    """Request model for text cleaning endpoint."""
    text: str = Field(..., description="Raw text content to be cleaned")


class CleanResponse(BaseModel):
    """Response model for cleaned text."""
    clean: str = Field(..., description="Cleaned text content")


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str = Field(..., description="Error message")
    detail: str = Field(None, description="Additional error details")

"""Tests for the FastAPI application."""

import pytest
from fastapi.testclient import TestClient
from src.api import app
from src.config import settings


class TestAPI:
    """Test cases for the API endpoints."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.client = TestClient(app)
        self.valid_token = settings.api_token
        self.headers = {"Authorization": f"Bearer {self.valid_token}"}
    
    def test_root_endpoint(self):
        """Test the root health check endpoint."""
        response = self.client.get("/")
        assert response.status_code == 200
        assert "Content-Cleaner API is running" in response.json()["message"]
    
    def test_clean_endpoint_success(self):
        """Test successful text cleaning."""
        payload = {"text": "Hello\u2014world  test"}
        response = self.client.post("/clean", json=payload, headers=self.headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "clean" in data
        assert "\u2014" not in data["clean"]  # EM DASH should be removed
        assert "  " not in data["clean"]     # Double spaces should be removed
    
    def test_clean_endpoint_missing_auth(self):
        """Test endpoint without authentication."""
        payload = {"text": "Hello world"}
        response = self.client.post("/clean", json=payload)

        # FastAPI HTTPBearer returns 403 when no credentials provided
        assert response.status_code == 403
        assert "error" in response.json()
    
    def test_clean_endpoint_invalid_token(self):
        """Test endpoint with invalid token."""
        headers = {"Authorization": "Bearer invalid-token"}
        payload = {"text": "Hello world"}
        response = self.client.post("/clean", json=payload, headers=headers)
        
        assert response.status_code == 401
        assert "error" in response.json()
    
    def test_clean_endpoint_invalid_json(self):
        """Test endpoint with invalid JSON structure."""
        payload = {"wrong_field": "Hello world"}
        response = self.client.post("/clean", json=payload, headers=self.headers)
        
        assert response.status_code == 422  # Validation error
    
    def test_clean_endpoint_empty_text(self):
        """Test endpoint with empty text."""
        payload = {"text": ""}
        response = self.client.post("/clean", json=payload, headers=self.headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["clean"] == ""
    
    def test_swagger_docs_available(self):
        """Test that Swagger documentation is available."""
        response = self.client.get("/docs")
        assert response.status_code == 200
    
    def test_openapi_spec_available(self):
        """Test that OpenAPI specification is available."""
        response = self.client.get("/openapi.json")
        assert response.status_code == 200
        spec = response.json()
        assert "paths" in spec
        assert "/clean" in spec["paths"]
    
    def test_web_gui_available(self):
        """Test that web GUI is accessible."""
        response = self.client.get("/gui")
        assert response.status_code == 200

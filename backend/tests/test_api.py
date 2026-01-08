"""Tests for FastAPI endpoints (/api/query, /api/courses, /)"""
import pytest
from unittest.mock import Mock, patch
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestQueryEndpoint:
    """Test suite for POST /api/query endpoint"""

    def test_query_returns_200_with_valid_request(self, test_client):
        """Test successful query returns 200 status"""
        response = test_client.post(
            "/api/query",
            json={"query": "What is machine learning?"}
        )
        assert response.status_code == 200

    def test_query_returns_answer_in_response(self, test_client):
        """Test response contains answer field"""
        response = test_client.post(
            "/api/query",
            json={"query": "What is machine learning?"}
        )
        data = response.json()
        assert "answer" in data
        assert isinstance(data["answer"], str)
        assert len(data["answer"]) > 0

    def test_query_returns_sources_in_response(self, test_client):
        """Test response contains sources list"""
        response = test_client.post(
            "/api/query",
            json={"query": "What is machine learning?"}
        )
        data = response.json()
        assert "sources" in data
        assert isinstance(data["sources"], list)

    def test_query_sources_have_text_field(self, test_client):
        """Test each source has required text field"""
        response = test_client.post(
            "/api/query",
            json={"query": "What is machine learning?"}
        )
        data = response.json()
        for source in data["sources"]:
            assert "text" in source
            assert isinstance(source["text"], str)

    def test_query_sources_have_link_field(self, test_client):
        """Test each source has link field (can be null)"""
        response = test_client.post(
            "/api/query",
            json={"query": "What is machine learning?"}
        )
        data = response.json()
        for source in data["sources"]:
            assert "link" in source
            # link can be string or None
            assert source["link"] is None or isinstance(source["link"], str)

    def test_query_returns_session_id(self, test_client):
        """Test response contains session_id"""
        response = test_client.post(
            "/api/query",
            json={"query": "What is machine learning?"}
        )
        data = response.json()
        assert "session_id" in data
        assert isinstance(data["session_id"], str)
        assert len(data["session_id"]) > 0

    def test_query_creates_new_session_when_not_provided(self, test_client, mock_rag_system):
        """Test new session is created when session_id not provided"""
        response = test_client.post(
            "/api/query",
            json={"query": "What is ML?"}
        )
        data = response.json()
        assert data["session_id"] == "test-session-123"
        mock_rag_system.session_manager.create_session.assert_called_once()

    def test_query_uses_provided_session_id(self, test_client, mock_rag_system):
        """Test provided session_id is used"""
        response = test_client.post(
            "/api/query",
            json={"query": "What is ML?", "session_id": "existing-session"}
        )
        data = response.json()
        assert data["session_id"] == "existing-session"
        mock_rag_system.session_manager.create_session.assert_not_called()

    def test_query_passes_query_to_rag_system(self, test_client, mock_rag_system):
        """Test query string is passed to RAG system"""
        test_client.post(
            "/api/query",
            json={"query": "Explain neural networks"}
        )
        mock_rag_system.query.assert_called_once()
        call_args = mock_rag_system.query.call_args
        assert call_args[0][0] == "Explain neural networks"

    def test_query_passes_session_id_to_rag_system(self, test_client, mock_rag_system):
        """Test session_id is passed to RAG system query"""
        test_client.post(
            "/api/query",
            json={"query": "Test query", "session_id": "my-session"}
        )
        call_args = mock_rag_system.query.call_args
        assert call_args[0][1] == "my-session"

    def test_query_returns_422_for_missing_query(self, test_client):
        """Test 422 error when query field is missing"""
        response = test_client.post(
            "/api/query",
            json={}
        )
        assert response.status_code == 422

    def test_query_returns_422_for_invalid_json(self, test_client):
        """Test 422 error for invalid request body"""
        response = test_client.post(
            "/api/query",
            content="not valid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422

    def test_query_returns_500_on_rag_system_error(self, test_client_error):
        """Test 500 error when RAG system fails"""
        response = test_client_error.post(
            "/api/query",
            json={"query": "Test query"}
        )
        assert response.status_code == 500
        data = response.json()
        assert "detail" in data

    def test_query_returns_empty_sources_when_no_matches(self, test_client_empty):
        """Test empty sources list when no content matches"""
        response = test_client_empty.post(
            "/api/query",
            json={"query": "Something not in courses"}
        )
        data = response.json()
        assert data["sources"] == []


class TestCoursesEndpoint:
    """Test suite for GET /api/courses endpoint"""

    def test_courses_returns_200(self, test_client):
        """Test courses endpoint returns 200 status"""
        response = test_client.get("/api/courses")
        assert response.status_code == 200

    def test_courses_returns_total_courses(self, test_client):
        """Test response contains total_courses count"""
        response = test_client.get("/api/courses")
        data = response.json()
        assert "total_courses" in data
        assert isinstance(data["total_courses"], int)

    def test_courses_returns_course_titles(self, test_client):
        """Test response contains course_titles list"""
        response = test_client.get("/api/courses")
        data = response.json()
        assert "course_titles" in data
        assert isinstance(data["course_titles"], list)

    def test_courses_titles_are_strings(self, test_client):
        """Test all course titles are strings"""
        response = test_client.get("/api/courses")
        data = response.json()
        for title in data["course_titles"]:
            assert isinstance(title, str)

    def test_courses_count_matches_titles_length(self, test_client):
        """Test total_courses matches number of course_titles"""
        response = test_client.get("/api/courses")
        data = response.json()
        assert data["total_courses"] == len(data["course_titles"])

    def test_courses_returns_correct_data(self, test_client):
        """Test courses returns expected mock data"""
        response = test_client.get("/api/courses")
        data = response.json()
        assert data["total_courses"] == 3
        assert "Introduction to ML" in data["course_titles"]
        assert "Deep Learning Basics" in data["course_titles"]
        assert "NLP Fundamentals" in data["course_titles"]

    def test_courses_returns_empty_when_no_courses(self, test_client_empty):
        """Test response when no courses available"""
        response = test_client_empty.get("/api/courses")
        data = response.json()
        assert data["total_courses"] == 0
        assert data["course_titles"] == []

    def test_courses_returns_500_on_error(self, test_client_error):
        """Test 500 error when analytics fails"""
        response = test_client_error.get("/api/courses")
        assert response.status_code == 500
        data = response.json()
        assert "detail" in data

    def test_courses_calls_get_course_analytics(self, test_client, mock_rag_system):
        """Test endpoint calls get_course_analytics"""
        test_client.get("/api/courses")
        mock_rag_system.get_course_analytics.assert_called_once()


class TestRootEndpoint:
    """Test suite for GET / endpoint"""

    def test_root_returns_200(self, test_client):
        """Test root endpoint returns 200 status"""
        response = test_client.get("/")
        assert response.status_code == 200

    def test_root_returns_json(self, test_client):
        """Test root endpoint returns JSON"""
        response = test_client.get("/")
        assert response.headers["content-type"] == "application/json"

    def test_root_returns_message(self, test_client):
        """Test root endpoint returns welcome message"""
        response = test_client.get("/")
        data = response.json()
        assert "message" in data


class TestAPIResponseFormats:
    """Test suite for API response format validation"""

    def test_query_response_matches_pydantic_model(self, test_client):
        """Test query response can be validated against expected schema"""
        response = test_client.post(
            "/api/query",
            json={"query": "test"}
        )
        data = response.json()

        # Validate required fields exist
        assert "answer" in data
        assert "sources" in data
        assert "session_id" in data

        # Validate types
        assert isinstance(data["answer"], str)
        assert isinstance(data["sources"], list)
        assert isinstance(data["session_id"], str)

        # Validate sources structure
        for source in data["sources"]:
            assert isinstance(source, dict)
            assert "text" in source
            assert "link" in source

    def test_courses_response_matches_pydantic_model(self, test_client):
        """Test courses response can be validated against expected schema"""
        response = test_client.get("/api/courses")
        data = response.json()

        # Validate required fields
        assert "total_courses" in data
        assert "course_titles" in data

        # Validate types
        assert isinstance(data["total_courses"], int)
        assert isinstance(data["course_titles"], list)

    def test_error_response_has_detail_field(self, test_client_error):
        """Test error responses contain detail field"""
        response = test_client_error.post(
            "/api/query",
            json={"query": "test"}
        )
        data = response.json()
        assert "detail" in data
        assert isinstance(data["detail"], str)


class TestAPIConcurrency:
    """Test suite for concurrent API request handling"""

    def test_multiple_queries_with_different_sessions(self, test_client, mock_rag_system):
        """Test handling multiple queries with different session IDs"""
        # First query without session
        response1 = test_client.post(
            "/api/query",
            json={"query": "First query"}
        )

        # Second query with explicit session
        response2 = test_client.post(
            "/api/query",
            json={"query": "Second query", "session_id": "session-2"}
        )

        assert response1.status_code == 200
        assert response2.status_code == 200

        # Verify both queries were processed
        assert mock_rag_system.query.call_count == 2


class TestAPIEdgeCases:
    """Test suite for API edge cases"""

    def test_query_with_empty_string(self, test_client):
        """Test query with empty string"""
        response = test_client.post(
            "/api/query",
            json={"query": ""}
        )
        # Empty string should still be accepted (validation at app level)
        assert response.status_code == 200

    def test_query_with_very_long_string(self, test_client):
        """Test query with very long string"""
        long_query = "a" * 10000
        response = test_client.post(
            "/api/query",
            json={"query": long_query}
        )
        assert response.status_code == 200

    def test_query_with_special_characters(self, test_client):
        """Test query with special characters"""
        response = test_client.post(
            "/api/query",
            json={"query": "What about <script>alert('xss')</script>?"}
        )
        assert response.status_code == 200

    def test_query_with_unicode(self, test_client):
        """Test query with unicode characters"""
        response = test_client.post(
            "/api/query",
            json={"query": "¿Qué es el aprendizaje automático? 机器学习是什么?"}
        )
        assert response.status_code == 200

    def test_query_with_null_session_id(self, test_client, mock_rag_system):
        """Test query with explicit null session_id"""
        response = test_client.post(
            "/api/query",
            json={"query": "test", "session_id": None}
        )
        assert response.status_code == 200
        # Should create new session when session_id is None
        mock_rag_system.session_manager.create_session.assert_called()

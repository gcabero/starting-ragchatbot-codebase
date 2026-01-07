"""Shared fixtures for RAG system tests"""
import pytest
from unittest.mock import Mock, MagicMock, patch
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
import sys
import os

# Add backend to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vector_store import SearchResults
from models import Course, Lesson, CourseChunk


@pytest.fixture
def sample_search_results():
    """Create sample SearchResults with documents and metadata"""
    return SearchResults(
        documents=[
            "This is content about machine learning basics.",
            "Neural networks are a key component of deep learning."
        ],
        metadata=[
            {"course_title": "Introduction to ML", "lesson_number": 1, "chunk_index": 0},
            {"course_title": "Introduction to ML", "lesson_number": 2, "chunk_index": 5}
        ],
        distances=[0.1, 0.2]
    )


@pytest.fixture
def empty_search_results():
    """Create empty SearchResults"""
    return SearchResults(
        documents=[],
        metadata=[],
        distances=[]
    )


@pytest.fixture
def error_search_results():
    """Create SearchResults with an error"""
    return SearchResults(
        documents=[],
        metadata=[],
        distances=[],
        error="No course found matching 'nonexistent'"
    )


@pytest.fixture
def mock_vector_store():
    """Create a mock VectorStore"""
    mock_store = Mock()
    mock_store.max_results = 5
    return mock_store


@pytest.fixture
def sample_course():
    """Create a sample Course object"""
    return Course(
        title="Introduction to ML",
        course_link="https://example.com/ml-course",
        instructor="Dr. Smith",
        lessons=[
            Lesson(lesson_number=1, title="ML Basics", lesson_link="https://example.com/ml-course/1"),
            Lesson(lesson_number=2, title="Neural Networks", lesson_link="https://example.com/ml-course/2"),
            Lesson(lesson_number=3, title="Deep Learning", lesson_link="https://example.com/ml-course/3")
        ]
    )


@pytest.fixture
def sample_course_metadata():
    """Sample course metadata as returned by get_all_courses_metadata"""
    return [
        {
            "title": "Introduction to ML",
            "course_link": "https://example.com/ml-course",
            "instructor": "Dr. Smith",
            "lessons": [
                {"lesson_number": 1, "lesson_title": "ML Basics", "lesson_link": "https://example.com/ml-course/1"},
                {"lesson_number": 2, "lesson_title": "Neural Networks", "lesson_link": "https://example.com/ml-course/2"}
            ],
            "lesson_count": 2
        }
    ]


@pytest.fixture
def mock_anthropic_response_with_text():
    """Mock Anthropic API response with text content"""
    mock_response = Mock()
    mock_response.stop_reason = "end_turn"
    mock_text_block = Mock()
    mock_text_block.type = "text"
    mock_text_block.text = "Machine learning is a subset of AI that enables systems to learn from data."
    mock_response.content = [mock_text_block]
    return mock_response


@pytest.fixture
def mock_anthropic_response_with_tool_use():
    """Mock Anthropic API response with tool use"""
    mock_response = Mock()
    mock_response.stop_reason = "tool_use"

    # Create tool use block
    mock_tool_block = Mock()
    mock_tool_block.type = "tool_use"
    mock_tool_block.id = "tool_123"
    mock_tool_block.name = "search_course_content"
    mock_tool_block.input = {"query": "machine learning basics"}

    mock_response.content = [mock_tool_block]
    return mock_response


@pytest.fixture
def mock_anthropic_final_response():
    """Mock final response after tool execution"""
    mock_response = Mock()
    mock_response.stop_reason = "end_turn"
    mock_text_block = Mock()
    mock_text_block.type = "text"
    mock_text_block.text = "Based on the course materials, machine learning basics include supervised and unsupervised learning."
    mock_response.content = [mock_text_block]
    return mock_response


@pytest.fixture
def mock_tool_manager():
    """Create a mock ToolManager"""
    mock_manager = Mock()
    mock_manager.execute_tool = Mock(return_value="[Introduction to ML - Lesson 1]\nThis is content about machine learning basics.")
    mock_manager.get_tool_definitions = Mock(return_value=[
        {
            "name": "search_course_content",
            "description": "Search course materials",
            "input_schema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"}
                },
                "required": ["query"]
            }
        }
    ])
    mock_manager.get_last_sources = Mock(return_value=[
        {"text": "Introduction to ML - Lesson 1", "link": "https://example.com/ml-course/1"}
    ])
    mock_manager.reset_sources = Mock()
    return mock_manager

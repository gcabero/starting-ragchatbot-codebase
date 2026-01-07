"""Tests for CourseSearchTool.execute() method"""
import pytest
from unittest.mock import Mock, patch
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from search_tools import CourseSearchTool
from vector_store import SearchResults


class TestCourseSearchToolExecute:
    """Test suite for CourseSearchTool.execute() method"""

    def test_execute_returns_formatted_results_on_success(self, mock_vector_store, sample_search_results):
        """Test that execute returns properly formatted results when search succeeds"""
        mock_vector_store.search.return_value = sample_search_results
        mock_vector_store.get_lesson_link.return_value = "https://example.com/ml-course/1"

        tool = CourseSearchTool(mock_vector_store)
        result = tool.execute(query="machine learning")

        assert "[Introduction to ML - Lesson 1]" in result
        assert "[Introduction to ML - Lesson 2]" in result
        assert "machine learning basics" in result
        assert "Neural networks" in result

    def test_execute_calls_vector_store_search_with_correct_params(self, mock_vector_store, sample_search_results):
        """Test that execute passes correct parameters to vector store"""
        mock_vector_store.search.return_value = sample_search_results
        mock_vector_store.get_lesson_link.return_value = None

        tool = CourseSearchTool(mock_vector_store)
        tool.execute(query="test query", course_name="Test Course", lesson_number=3)

        mock_vector_store.search.assert_called_once_with(
            query="test query",
            course_name="Test Course",
            lesson_number=3
        )

    def test_execute_returns_error_message_on_search_error(self, mock_vector_store, error_search_results):
        """Test that execute returns error message when search fails"""
        mock_vector_store.search.return_value = error_search_results

        tool = CourseSearchTool(mock_vector_store)
        result = tool.execute(query="test query")

        assert result == "No course found matching 'nonexistent'"

    def test_execute_returns_empty_message_when_no_results(self, mock_vector_store, empty_search_results):
        """Test that execute returns appropriate message when no results found"""
        mock_vector_store.search.return_value = empty_search_results

        tool = CourseSearchTool(mock_vector_store)
        result = tool.execute(query="obscure topic")

        assert "No relevant content found" in result

    def test_execute_includes_course_filter_in_empty_message(self, mock_vector_store, empty_search_results):
        """Test that empty result message includes course filter info"""
        mock_vector_store.search.return_value = empty_search_results

        tool = CourseSearchTool(mock_vector_store)
        result = tool.execute(query="obscure topic", course_name="Specific Course")

        assert "No relevant content found" in result
        assert "in course 'Specific Course'" in result

    def test_execute_includes_lesson_filter_in_empty_message(self, mock_vector_store, empty_search_results):
        """Test that empty result message includes lesson filter info"""
        mock_vector_store.search.return_value = empty_search_results

        tool = CourseSearchTool(mock_vector_store)
        result = tool.execute(query="obscure topic", lesson_number=5)

        assert "No relevant content found" in result
        assert "in lesson 5" in result

    def test_execute_includes_both_filters_in_empty_message(self, mock_vector_store, empty_search_results):
        """Test that empty result message includes both course and lesson filters"""
        mock_vector_store.search.return_value = empty_search_results

        tool = CourseSearchTool(mock_vector_store)
        result = tool.execute(query="obscure topic", course_name="Test Course", lesson_number=3)

        assert "No relevant content found" in result
        assert "in course 'Test Course'" in result
        assert "in lesson 3" in result

    def test_execute_stores_sources_after_successful_search(self, mock_vector_store, sample_search_results):
        """Test that sources are stored after successful search"""
        mock_vector_store.search.return_value = sample_search_results
        mock_vector_store.get_lesson_link.return_value = "https://example.com/lesson"

        tool = CourseSearchTool(mock_vector_store)
        tool.execute(query="machine learning")

        assert len(tool.last_sources) == 2
        assert tool.last_sources[0]["text"] == "Introduction to ML - Lesson 1"
        assert tool.last_sources[1]["text"] == "Introduction to ML - Lesson 2"

    def test_execute_stores_lesson_links_in_sources(self, mock_vector_store, sample_search_results):
        """Test that lesson links are included in sources"""
        mock_vector_store.search.return_value = sample_search_results
        mock_vector_store.get_lesson_link.return_value = "https://example.com/lesson-link"

        tool = CourseSearchTool(mock_vector_store)
        tool.execute(query="machine learning")

        assert tool.last_sources[0]["link"] == "https://example.com/lesson-link"

    def test_execute_handles_missing_lesson_number_in_metadata(self, mock_vector_store):
        """Test handling of results without lesson numbers"""
        results = SearchResults(
            documents=["Content without lesson number"],
            metadata=[{"course_title": "Test Course", "chunk_index": 0}],  # No lesson_number
            distances=[0.1]
        )
        mock_vector_store.search.return_value = results

        tool = CourseSearchTool(mock_vector_store)
        result = tool.execute(query="test")

        assert "[Test Course]" in result
        assert "Lesson" not in result.split("]")[0]  # No lesson in header

    def test_execute_calls_get_lesson_link_for_each_result(self, mock_vector_store, sample_search_results):
        """Test that get_lesson_link is called for each result with lesson number"""
        mock_vector_store.search.return_value = sample_search_results
        mock_vector_store.get_lesson_link.return_value = None

        tool = CourseSearchTool(mock_vector_store)
        tool.execute(query="test")

        assert mock_vector_store.get_lesson_link.call_count == 2
        mock_vector_store.get_lesson_link.assert_any_call("Introduction to ML", 1)
        mock_vector_store.get_lesson_link.assert_any_call("Introduction to ML", 2)

    def test_execute_does_not_call_get_lesson_link_when_no_lesson_number(self, mock_vector_store):
        """Test that get_lesson_link is not called when lesson_number is None"""
        results = SearchResults(
            documents=["Content"],
            metadata=[{"course_title": "Test Course", "chunk_index": 0}],
            distances=[0.1]
        )
        mock_vector_store.search.return_value = results

        tool = CourseSearchTool(mock_vector_store)
        tool.execute(query="test")

        mock_vector_store.get_lesson_link.assert_not_called()


class TestCourseSearchToolFormatResults:
    """Test suite for _format_results helper method"""

    def test_format_results_joins_with_double_newline(self, mock_vector_store, sample_search_results):
        """Test that multiple results are joined with double newlines"""
        mock_vector_store.search.return_value = sample_search_results
        mock_vector_store.get_lesson_link.return_value = None

        tool = CourseSearchTool(mock_vector_store)
        result = tool.execute(query="test")

        # Should have double newline between results
        assert "\n\n" in result
        parts = result.split("\n\n")
        assert len(parts) == 2

    def test_format_results_includes_header_and_content(self, mock_vector_store):
        """Test that each result has header followed by content"""
        results = SearchResults(
            documents=["The actual content here"],
            metadata=[{"course_title": "My Course", "lesson_number": 5, "chunk_index": 0}],
            distances=[0.1]
        )
        mock_vector_store.search.return_value = results
        mock_vector_store.get_lesson_link.return_value = None

        tool = CourseSearchTool(mock_vector_store)
        result = tool.execute(query="test")

        assert "[My Course - Lesson 5]" in result
        assert "The actual content here" in result
        # Header should come before content
        header_pos = result.find("[My Course")
        content_pos = result.find("The actual content")
        assert header_pos < content_pos


class TestCourseSearchToolDefinition:
    """Test suite for get_tool_definition method"""

    def test_tool_definition_has_correct_name(self, mock_vector_store):
        """Test that tool definition has correct name"""
        tool = CourseSearchTool(mock_vector_store)
        definition = tool.get_tool_definition()

        assert definition["name"] == "search_course_content"

    def test_tool_definition_has_required_query_field(self, mock_vector_store):
        """Test that query is a required field"""
        tool = CourseSearchTool(mock_vector_store)
        definition = tool.get_tool_definition()

        assert "query" in definition["input_schema"]["required"]

    def test_tool_definition_has_optional_course_name(self, mock_vector_store):
        """Test that course_name is defined but not required"""
        tool = CourseSearchTool(mock_vector_store)
        definition = tool.get_tool_definition()

        assert "course_name" in definition["input_schema"]["properties"]
        assert "course_name" not in definition["input_schema"]["required"]

    def test_tool_definition_has_optional_lesson_number(self, mock_vector_store):
        """Test that lesson_number is defined but not required"""
        tool = CourseSearchTool(mock_vector_store)
        definition = tool.get_tool_definition()

        assert "lesson_number" in definition["input_schema"]["properties"]
        assert "lesson_number" not in definition["input_schema"]["required"]

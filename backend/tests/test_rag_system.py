"""Tests for RAG system query handling"""
import pytest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestRAGSystemQuery:
    """Test suite for RAGSystem.query() method handling content queries"""

    @pytest.fixture
    def mock_config(self):
        """Create a mock configuration"""
        config = Mock()
        config.CHUNK_SIZE = 800
        config.CHUNK_OVERLAP = 100
        config.CHROMA_PATH = "./test_chroma_db"
        config.EMBEDDING_MODEL = "all-MiniLM-L6-v2"
        config.MAX_RESULTS = 5
        config.ANTHROPIC_API_KEY = "test-key"
        config.ANTHROPIC_MODEL = "test-model"
        config.MAX_HISTORY = 2
        return config

    @pytest.fixture
    def rag_system(self, mock_config):
        """Create RAGSystem with mocked dependencies"""
        with patch('rag_system.DocumentProcessor') as mock_dp, \
             patch('rag_system.VectorStore') as mock_vs, \
             patch('rag_system.AIGenerator') as mock_ai, \
             patch('rag_system.SessionManager') as mock_sm:

            # Set up mock returns
            mock_vs_instance = Mock()
            mock_vs.return_value = mock_vs_instance

            mock_ai_instance = Mock()
            mock_ai.return_value = mock_ai_instance

            mock_sm_instance = Mock()
            mock_sm.return_value = mock_sm_instance

            from rag_system import RAGSystem
            system = RAGSystem(mock_config)

            # Store references for tests
            system._mock_ai = mock_ai_instance
            system._mock_sm = mock_sm_instance
            system._mock_vs = mock_vs_instance

            return system

    def test_query_passes_tools_to_ai_generator(self, rag_system):
        """Test that query passes tool definitions to ai_generator"""
        rag_system._mock_ai.generate_response.return_value = "Test response"
        rag_system._mock_sm.get_conversation_history.return_value = None

        rag_system.query("What is machine learning?")

        call_kwargs = rag_system._mock_ai.generate_response.call_args[1]
        assert "tools" in call_kwargs
        assert call_kwargs["tools"] is not None

    def test_query_passes_tool_manager_to_ai_generator(self, rag_system):
        """Test that query passes tool_manager to ai_generator"""
        rag_system._mock_ai.generate_response.return_value = "Test response"
        rag_system._mock_sm.get_conversation_history.return_value = None

        rag_system.query("What is machine learning?")

        call_kwargs = rag_system._mock_ai.generate_response.call_args[1]
        assert "tool_manager" in call_kwargs
        assert call_kwargs["tool_manager"] == rag_system.tool_manager

    def test_query_wraps_user_question_in_prompt(self, rag_system):
        """Test that user query is wrapped in a prompt"""
        rag_system._mock_ai.generate_response.return_value = "Test response"
        rag_system._mock_sm.get_conversation_history.return_value = None

        rag_system.query("What is machine learning?")

        call_kwargs = rag_system._mock_ai.generate_response.call_args[1]
        assert "What is machine learning?" in call_kwargs["query"]
        assert "course materials" in call_kwargs["query"].lower()

    def test_query_returns_response_and_sources(self, rag_system):
        """Test that query returns both response and sources"""
        rag_system._mock_ai.generate_response.return_value = "ML is a subset of AI"
        rag_system._mock_sm.get_conversation_history.return_value = None

        response, sources = rag_system.query("What is ML?")

        assert response == "ML is a subset of AI"
        assert isinstance(sources, list)

    def test_query_retrieves_sources_from_tool_manager(self, rag_system):
        """Test that sources are retrieved from tool_manager after query"""
        rag_system._mock_ai.generate_response.return_value = "Response"
        rag_system._mock_sm.get_conversation_history.return_value = None

        # Set up sources on search tool
        rag_system.search_tool.last_sources = [
            {"text": "Course A - Lesson 1", "link": "https://example.com/1"}
        ]

        response, sources = rag_system.query("Test query")

        assert len(sources) == 1
        assert sources[0]["text"] == "Course A - Lesson 1"

    def test_query_resets_sources_after_retrieval(self, rag_system):
        """Test that sources are reset after being retrieved"""
        rag_system._mock_ai.generate_response.return_value = "Response"
        rag_system._mock_sm.get_conversation_history.return_value = None

        rag_system.search_tool.last_sources = [{"text": "Source", "link": None}]

        rag_system.query("Test query")

        # Sources should be reset
        assert rag_system.search_tool.last_sources == []

    def test_query_gets_conversation_history_with_session(self, rag_system):
        """Test that conversation history is retrieved when session_id provided"""
        rag_system._mock_ai.generate_response.return_value = "Response"
        rag_system._mock_sm.get_conversation_history.return_value = "Previous: Hi\nAssistant: Hello"

        rag_system.query("Follow up question", session_id="session123")

        rag_system._mock_sm.get_conversation_history.assert_called_once_with("session123")

    def test_query_passes_history_to_ai_generator(self, rag_system):
        """Test that conversation history is passed to ai_generator"""
        rag_system._mock_ai.generate_response.return_value = "Response"
        rag_system._mock_sm.get_conversation_history.return_value = "Previous conversation"

        rag_system.query("Question", session_id="session123")

        call_kwargs = rag_system._mock_ai.generate_response.call_args[1]
        assert call_kwargs["conversation_history"] == "Previous conversation"

    def test_query_updates_session_history_after_response(self, rag_system):
        """Test that conversation history is updated after successful query"""
        rag_system._mock_ai.generate_response.return_value = "AI Response"
        rag_system._mock_sm.get_conversation_history.return_value = None

        rag_system.query("User question", session_id="session123")

        rag_system._mock_sm.add_exchange.assert_called_once_with(
            "session123",
            "User question",
            "AI Response"
        )

    def test_query_does_not_update_history_without_session(self, rag_system):
        """Test that history is not updated when no session_id provided"""
        rag_system._mock_ai.generate_response.return_value = "Response"
        rag_system._mock_sm.get_conversation_history.return_value = None

        rag_system.query("Question")  # No session_id

        rag_system._mock_sm.add_exchange.assert_not_called()

    def test_query_does_not_get_history_without_session(self, rag_system):
        """Test that history is not retrieved when no session_id"""
        rag_system._mock_ai.generate_response.return_value = "Response"

        rag_system.query("Question")  # No session_id

        rag_system._mock_sm.get_conversation_history.assert_not_called()


class TestRAGSystemToolRegistration:
    """Test suite for tool registration in RAG system"""

    @pytest.fixture
    def mock_config(self):
        """Create a mock configuration"""
        config = Mock()
        config.CHUNK_SIZE = 800
        config.CHUNK_OVERLAP = 100
        config.CHROMA_PATH = "./test_chroma_db"
        config.EMBEDDING_MODEL = "all-MiniLM-L6-v2"
        config.MAX_RESULTS = 5
        config.ANTHROPIC_API_KEY = "test-key"
        config.ANTHROPIC_MODEL = "test-model"
        config.MAX_HISTORY = 2
        return config

    @pytest.fixture
    def rag_system(self, mock_config):
        """Create RAGSystem with mocked dependencies"""
        with patch('rag_system.DocumentProcessor'), \
             patch('rag_system.VectorStore'), \
             patch('rag_system.AIGenerator'), \
             patch('rag_system.SessionManager'):

            from rag_system import RAGSystem
            return RAGSystem(mock_config)

    def test_search_tool_is_registered(self, rag_system):
        """Test that CourseSearchTool is registered"""
        tool_defs = rag_system.tool_manager.get_tool_definitions()
        tool_names = [t["name"] for t in tool_defs]

        assert "search_course_content" in tool_names

    def test_outline_tool_is_registered(self, rag_system):
        """Test that CourseOutlineTool is registered"""
        tool_defs = rag_system.tool_manager.get_tool_definitions()
        tool_names = [t["name"] for t in tool_defs]

        assert "get_course_outline" in tool_names

    def test_tool_manager_can_execute_search_tool(self, rag_system):
        """Test that tool_manager can execute search_course_content"""
        # Mock the vector store search
        rag_system.search_tool.store.search = Mock()
        rag_system.search_tool.store.search.return_value = Mock(
            error=None,
            is_empty=Mock(return_value=True)
        )

        result = rag_system.tool_manager.execute_tool(
            "search_course_content",
            query="test query"
        )

        assert "No relevant content found" in result

    def test_tool_manager_returns_error_for_unknown_tool(self, rag_system):
        """Test that tool_manager returns error for unknown tool"""
        result = rag_system.tool_manager.execute_tool("unknown_tool", query="test")

        assert "not found" in result.lower()


class TestRAGSystemIntegration:
    """Integration tests for RAG system query flow"""

    @pytest.fixture
    def mock_config(self):
        """Create a mock configuration"""
        config = Mock()
        config.CHUNK_SIZE = 800
        config.CHUNK_OVERLAP = 100
        config.CHROMA_PATH = "./test_chroma_db"
        config.EMBEDDING_MODEL = "all-MiniLM-L6-v2"
        config.MAX_RESULTS = 5
        config.ANTHROPIC_API_KEY = "test-key"
        config.ANTHROPIC_MODEL = "test-model"
        config.MAX_HISTORY = 2
        return config

    def test_full_query_flow_with_tool_execution(self, mock_config):
        """Test complete query flow where AI uses search tool"""
        with patch('rag_system.DocumentProcessor'), \
             patch('rag_system.VectorStore') as mock_vs, \
             patch('rag_system.AIGenerator') as mock_ai, \
             patch('rag_system.SessionManager'):

            # Set up vector store mock
            mock_vs_instance = Mock()
            mock_vs.return_value = mock_vs_instance
            mock_vs_instance.search.return_value = Mock(
                error=None,
                is_empty=Mock(return_value=False),
                documents=["ML content here"],
                metadata=[{"course_title": "ML Course", "lesson_number": 1}]
            )
            mock_vs_instance.get_lesson_link.return_value = "https://example.com/lesson1"

            # Set up AI generator to simulate tool use
            mock_ai_instance = Mock()
            mock_ai.return_value = mock_ai_instance

            def simulate_tool_call(query, conversation_history, tools, tool_manager):
                # Simulate AI calling the search tool
                tool_manager.execute_tool("search_course_content", query="machine learning")
                return "Machine learning is explained in the course materials."

            mock_ai_instance.generate_response.side_effect = simulate_tool_call

            from rag_system import RAGSystem
            system = RAGSystem(mock_config)

            response, sources = system.query("What is machine learning?")

            assert "machine learning" in response.lower()
            # Sources should be captured
            assert len(sources) > 0

    def test_query_without_tool_use(self, mock_config):
        """Test query flow where AI responds without using tools"""
        with patch('rag_system.DocumentProcessor'), \
             patch('rag_system.VectorStore'), \
             patch('rag_system.AIGenerator') as mock_ai, \
             patch('rag_system.SessionManager'):

            mock_ai_instance = Mock()
            mock_ai.return_value = mock_ai_instance
            mock_ai_instance.generate_response.return_value = "2 + 2 equals 4."

            from rag_system import RAGSystem
            system = RAGSystem(mock_config)

            response, sources = system.query("What is 2 + 2?")

            assert response == "2 + 2 equals 4."
            assert sources == []  # No sources when tool wasn't used


class TestToolManagerSourceHandling:
    """Test suite for ToolManager source handling"""

    def test_get_last_sources_returns_sources_from_search_tool(self):
        """Test that get_last_sources returns sources from search tool"""
        from search_tools import ToolManager, CourseSearchTool

        mock_store = Mock()
        tool_manager = ToolManager()
        search_tool = CourseSearchTool(mock_store)

        search_tool.last_sources = [
            {"text": "Course A", "link": "https://a.com"},
            {"text": "Course B", "link": "https://b.com"}
        ]

        tool_manager.register_tool(search_tool)

        sources = tool_manager.get_last_sources()

        assert len(sources) == 2
        assert sources[0]["text"] == "Course A"

    def test_get_last_sources_returns_empty_when_no_sources(self):
        """Test that get_last_sources returns empty list when no searches done"""
        from search_tools import ToolManager, CourseSearchTool

        mock_store = Mock()
        tool_manager = ToolManager()
        search_tool = CourseSearchTool(mock_store)
        tool_manager.register_tool(search_tool)

        sources = tool_manager.get_last_sources()

        assert sources == []

    def test_reset_sources_clears_all_tool_sources(self):
        """Test that reset_sources clears sources from all tools"""
        from search_tools import ToolManager, CourseSearchTool

        mock_store = Mock()
        tool_manager = ToolManager()
        search_tool = CourseSearchTool(mock_store)

        search_tool.last_sources = [{"text": "Source", "link": None}]
        tool_manager.register_tool(search_tool)

        tool_manager.reset_sources()

        assert search_tool.last_sources == []


class TestConfigValidation:
    """Test that configuration values are valid"""

    def test_max_results_is_positive(self):
        """
        BUG TEST: MAX_RESULTS must be > 0, otherwise all searches return empty.
        A value of 0 means ChromaDB returns 0 results for every query.
        """
        from config import config

        assert config.MAX_RESULTS > 0, (
            f"MAX_RESULTS is {config.MAX_RESULTS}, but must be > 0. "
            "A value of 0 causes all searches to return empty results!"
        )

    def test_max_results_is_reasonable(self):
        """MAX_RESULTS should be a reasonable number (1-20)"""
        from config import config

        assert 1 <= config.MAX_RESULTS <= 20, (
            f"MAX_RESULTS is {config.MAX_RESULTS}, expected between 1 and 20"
        )

    def test_chunk_size_is_positive(self):
        """CHUNK_SIZE must be positive for document processing"""
        from config import config

        assert config.CHUNK_SIZE > 0, "CHUNK_SIZE must be > 0"

    def test_chunk_overlap_is_valid(self):
        """CHUNK_OVERLAP must be >= 0 and < CHUNK_SIZE"""
        from config import config

        assert config.CHUNK_OVERLAP >= 0, "CHUNK_OVERLAP must be >= 0"
        assert config.CHUNK_OVERLAP < config.CHUNK_SIZE, (
            "CHUNK_OVERLAP must be less than CHUNK_SIZE"
        )


class TestSourcesFormatValidation:
    """Test that sources format matches what the API expects"""

    def test_sources_have_required_text_field(self):
        """Verify sources always have 'text' field as required by SourceItem model"""
        from search_tools import CourseSearchTool
        from vector_store import SearchResults

        mock_store = Mock()
        mock_store.get_lesson_link.return_value = None

        tool = CourseSearchTool(mock_store)

        # Create results with minimal metadata
        results = SearchResults(
            documents=["Content"],
            metadata=[{"course_title": "Test", "lesson_number": 1}],
            distances=[0.1]
        )

        tool._format_results(results)

        # Verify each source has 'text' key
        for source in tool.last_sources:
            assert "text" in source, "Source must have 'text' field for SourceItem validation"
            assert isinstance(source["text"], str), "Source 'text' must be a string"

    def test_sources_have_link_field(self):
        """Verify sources always have 'link' field (can be None)"""
        from search_tools import CourseSearchTool
        from vector_store import SearchResults

        mock_store = Mock()
        mock_store.get_lesson_link.return_value = "https://example.com"

        tool = CourseSearchTool(mock_store)

        results = SearchResults(
            documents=["Content"],
            metadata=[{"course_title": "Test", "lesson_number": 1}],
            distances=[0.1]
        )

        tool._format_results(results)

        for source in tool.last_sources:
            assert "link" in source, "Source must have 'link' field for SourceItem validation"

    def test_sources_format_compatible_with_pydantic_model(self):
        """
        Integration test: Verify sources can be validated by Pydantic SourceItem model.
        This catches format mismatches between search_tools and app.py models.
        """
        from pydantic import BaseModel
        from typing import Optional, List

        # Mirror the SourceItem model from app.py
        class SourceItem(BaseModel):
            text: str
            link: Optional[str] = None

        from search_tools import CourseSearchTool
        from vector_store import SearchResults

        mock_store = Mock()
        mock_store.get_lesson_link.return_value = "https://example.com/lesson"

        tool = CourseSearchTool(mock_store)

        results = SearchResults(
            documents=["Content about ML"],
            metadata=[{"course_title": "ML Course", "lesson_number": 1}],
            distances=[0.1]
        )

        tool._format_results(results)

        # This should NOT raise ValidationError
        validated_sources = [SourceItem(**source) for source in tool.last_sources]

        assert len(validated_sources) == 1
        assert validated_sources[0].text == "ML Course - Lesson 1"
        assert validated_sources[0].link == "https://example.com/lesson"

    def test_sources_with_none_link_compatible_with_pydantic(self):
        """Verify sources with link=None pass Pydantic validation"""
        from pydantic import BaseModel
        from typing import Optional

        class SourceItem(BaseModel):
            text: str
            link: Optional[str] = None

        from search_tools import CourseSearchTool
        from vector_store import SearchResults

        mock_store = Mock()
        mock_store.get_lesson_link.return_value = None  # No link available

        tool = CourseSearchTool(mock_store)

        results = SearchResults(
            documents=["Content"],
            metadata=[{"course_title": "Test", "lesson_number": 1}],
            distances=[0.1]
        )

        tool._format_results(results)

        # Should not raise
        validated = [SourceItem(**s) for s in tool.last_sources]
        assert validated[0].link is None

    def test_sources_without_lesson_number_compatible_with_pydantic(self):
        """Verify sources work when metadata has no lesson_number"""
        from pydantic import BaseModel
        from typing import Optional

        class SourceItem(BaseModel):
            text: str
            link: Optional[str] = None

        from search_tools import CourseSearchTool
        from vector_store import SearchResults

        mock_store = Mock()

        tool = CourseSearchTool(mock_store)

        # No lesson_number in metadata
        results = SearchResults(
            documents=["Content"],
            metadata=[{"course_title": "Test Course"}],  # No lesson_number!
            distances=[0.1]
        )

        tool._format_results(results)

        # Should not raise
        validated = [SourceItem(**s) for s in tool.last_sources]
        assert validated[0].text == "Test Course"  # No " - Lesson X" suffix

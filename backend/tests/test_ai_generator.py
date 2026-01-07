"""Tests for AIGenerator tool calling functionality"""
import pytest
from unittest.mock import Mock, patch, MagicMock, call
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_generator import AIGenerator


class TestAIGeneratorToolCalling:
    """Test suite for AIGenerator's tool calling functionality"""

    @pytest.fixture
    def ai_generator(self):
        """Create AIGenerator with mocked client"""
        with patch('ai_generator.anthropic.Anthropic') as mock_anthropic:
            generator = AIGenerator(api_key="test-key", model="test-model")
            return generator

    @pytest.fixture
    def mock_client(self, ai_generator):
        """Get the mocked client from ai_generator"""
        return ai_generator.client

    def test_tools_are_passed_to_api_call(self, ai_generator, mock_client, mock_anthropic_response_with_text):
        """Test that tools are included in the API call when provided"""
        mock_client.messages.create.return_value = mock_anthropic_response_with_text

        tools = [{"name": "search_course_content", "description": "Search courses"}]
        ai_generator.generate_response(query="test query", tools=tools)

        # Verify tools were passed to the API
        call_kwargs = mock_client.messages.create.call_args[1]
        assert "tools" in call_kwargs
        assert call_kwargs["tools"] == tools

    def test_tool_choice_is_auto_when_tools_provided(self, ai_generator, mock_client, mock_anthropic_response_with_text):
        """Test that tool_choice is set to 'auto' when tools are provided"""
        mock_client.messages.create.return_value = mock_anthropic_response_with_text

        tools = [{"name": "search_course_content", "description": "Search courses"}]
        ai_generator.generate_response(query="test query", tools=tools)

        call_kwargs = mock_client.messages.create.call_args[1]
        assert call_kwargs["tool_choice"] == {"type": "auto"}

    def test_no_tools_in_api_call_when_none_provided(self, ai_generator, mock_client, mock_anthropic_response_with_text):
        """Test that tools are not included when not provided"""
        mock_client.messages.create.return_value = mock_anthropic_response_with_text

        ai_generator.generate_response(query="test query")

        call_kwargs = mock_client.messages.create.call_args[1]
        assert "tools" not in call_kwargs

    def test_returns_text_response_when_no_tool_use(self, ai_generator, mock_client, mock_anthropic_response_with_text):
        """Test that text response is returned when stop_reason is not tool_use"""
        mock_client.messages.create.return_value = mock_anthropic_response_with_text

        result = ai_generator.generate_response(query="What is ML?")

        assert result == "Machine learning is a subset of AI that enables systems to learn from data."

    def test_tool_manager_execute_called_on_tool_use(
        self, ai_generator, mock_client,
        mock_anthropic_response_with_tool_use, mock_anthropic_final_response, mock_tool_manager
    ):
        """Test that tool_manager.execute_tool is called when response contains tool_use"""
        mock_client.messages.create.side_effect = [
            mock_anthropic_response_with_tool_use,
            mock_anthropic_final_response
        ]

        tools = [{"name": "search_course_content"}]
        ai_generator.generate_response(
            query="Search for ML basics",
            tools=tools,
            tool_manager=mock_tool_manager
        )

        mock_tool_manager.execute_tool.assert_called_once_with(
            "search_course_content",
            query="machine learning basics"
        )

    def test_tool_result_sent_back_to_api(
        self, ai_generator, mock_client,
        mock_anthropic_response_with_tool_use, mock_anthropic_final_response, mock_tool_manager
    ):
        """Test that tool execution result is sent back to the API"""
        mock_client.messages.create.side_effect = [
            mock_anthropic_response_with_tool_use,
            mock_anthropic_final_response
        ]

        tools = [{"name": "search_course_content"}]
        ai_generator.generate_response(
            query="Search for ML basics",
            tools=tools,
            tool_manager=mock_tool_manager
        )

        # Check the second API call (after tool execution)
        second_call_kwargs = mock_client.messages.create.call_args_list[1][1]
        messages = second_call_kwargs["messages"]

        # Should have: user query, assistant tool_use, user tool_result
        assert len(messages) == 3
        assert messages[0]["role"] == "user"
        assert messages[1]["role"] == "assistant"
        assert messages[2]["role"] == "user"

        # Check tool result format
        tool_result_content = messages[2]["content"]
        assert len(tool_result_content) == 1
        assert tool_result_content[0]["type"] == "tool_result"
        assert tool_result_content[0]["tool_use_id"] == "tool_123"

    def test_returns_final_response_after_tool_execution(
        self, ai_generator, mock_client,
        mock_anthropic_response_with_tool_use, mock_anthropic_final_response, mock_tool_manager
    ):
        """Test that final response text is returned after tool execution"""
        mock_client.messages.create.side_effect = [
            mock_anthropic_response_with_tool_use,
            mock_anthropic_final_response
        ]

        tools = [{"name": "search_course_content"}]
        result = ai_generator.generate_response(
            query="Search for ML basics",
            tools=tools,
            tool_manager=mock_tool_manager
        )

        assert "machine learning basics include supervised and unsupervised learning" in result

    def test_second_api_call_has_no_tools(
        self, ai_generator, mock_client,
        mock_anthropic_response_with_tool_use, mock_anthropic_final_response, mock_tool_manager
    ):
        """Test that the follow-up API call after tool execution has no tools"""
        mock_client.messages.create.side_effect = [
            mock_anthropic_response_with_tool_use,
            mock_anthropic_final_response
        ]

        tools = [{"name": "search_course_content"}]
        ai_generator.generate_response(
            query="Search for ML basics",
            tools=tools,
            tool_manager=mock_tool_manager
        )

        # Check the second API call doesn't have tools
        second_call_kwargs = mock_client.messages.create.call_args_list[1][1]
        assert "tools" not in second_call_kwargs

    def test_tool_not_executed_without_tool_manager(
        self, ai_generator, mock_client, mock_anthropic_response_with_tool_use
    ):
        """Test that tool_use response returns text if no tool_manager provided"""
        # Create a response that has both tool_use block and text block
        mock_response = Mock()
        mock_response.stop_reason = "tool_use"

        mock_text_block = Mock()
        mock_text_block.type = "text"
        mock_text_block.text = "I need to search for that."

        mock_tool_block = Mock()
        mock_tool_block.type = "tool_use"
        mock_tool_block.id = "tool_123"
        mock_tool_block.name = "search_course_content"
        mock_tool_block.input = {"query": "test"}

        # Put text block first
        mock_response.content = [mock_text_block, mock_tool_block]
        mock_client.messages.create.return_value = mock_response

        # Without tool_manager, should return text content
        result = ai_generator.generate_response(query="test", tools=[{"name": "test"}])

        # Should return the text from the response
        assert result == "I need to search for that."


class TestAIGeneratorSystemPrompt:
    """Test suite for system prompt handling"""

    @pytest.fixture
    def ai_generator(self):
        """Create AIGenerator with mocked client"""
        with patch('ai_generator.anthropic.Anthropic') as mock_anthropic:
            generator = AIGenerator(api_key="test-key", model="test-model")
            return generator

    @pytest.fixture
    def mock_client(self, ai_generator):
        """Get the mocked client from ai_generator"""
        return ai_generator.client

    def test_system_prompt_includes_search_tool_guidance(self, ai_generator):
        """Test that system prompt mentions search_course_content tool"""
        assert "search_course_content" in ai_generator.SYSTEM_PROMPT

    def test_system_prompt_includes_outline_tool_guidance(self, ai_generator):
        """Test that system prompt mentions get_course_outline tool"""
        assert "get_course_outline" in ai_generator.SYSTEM_PROMPT

    def test_conversation_history_appended_to_system_prompt(
        self, ai_generator, mock_client, mock_anthropic_response_with_text
    ):
        """Test that conversation history is included in system content"""
        mock_client.messages.create.return_value = mock_anthropic_response_with_text

        ai_generator.generate_response(
            query="test query",
            conversation_history="User: Previous question\nAssistant: Previous answer"
        )

        call_kwargs = mock_client.messages.create.call_args[1]
        system_content = call_kwargs["system"]

        assert "Previous conversation:" in system_content
        assert "Previous question" in system_content


class TestAIGeneratorAPIParameters:
    """Test suite for API parameter handling"""

    @pytest.fixture
    def ai_generator(self):
        """Create AIGenerator with mocked client"""
        with patch('ai_generator.anthropic.Anthropic') as mock_anthropic:
            generator = AIGenerator(api_key="test-key", model="claude-test-model")
            return generator

    @pytest.fixture
    def mock_client(self, ai_generator):
        """Get the mocked client from ai_generator"""
        return ai_generator.client

    def test_model_is_passed_to_api(self, ai_generator, mock_client, mock_anthropic_response_with_text):
        """Test that the configured model is passed to the API"""
        mock_client.messages.create.return_value = mock_anthropic_response_with_text

        ai_generator.generate_response(query="test")

        call_kwargs = mock_client.messages.create.call_args[1]
        assert call_kwargs["model"] == "claude-test-model"

    def test_temperature_is_zero(self, ai_generator, mock_client, mock_anthropic_response_with_text):
        """Test that temperature is set to 0 for deterministic responses"""
        mock_client.messages.create.return_value = mock_anthropic_response_with_text

        ai_generator.generate_response(query="test")

        call_kwargs = mock_client.messages.create.call_args[1]
        assert call_kwargs["temperature"] == 0

    def test_max_tokens_is_set(self, ai_generator, mock_client, mock_anthropic_response_with_text):
        """Test that max_tokens is configured"""
        mock_client.messages.create.return_value = mock_anthropic_response_with_text

        ai_generator.generate_response(query="test")

        call_kwargs = mock_client.messages.create.call_args[1]
        assert call_kwargs["max_tokens"] == 800

    def test_query_is_passed_as_user_message(self, ai_generator, mock_client, mock_anthropic_response_with_text):
        """Test that the query is passed as a user message"""
        mock_client.messages.create.return_value = mock_anthropic_response_with_text

        ai_generator.generate_response(query="What is machine learning?")

        call_kwargs = mock_client.messages.create.call_args[1]
        messages = call_kwargs["messages"]
        assert len(messages) == 1
        assert messages[0]["role"] == "user"
        assert messages[0]["content"] == "What is machine learning?"


class TestAIGeneratorMultipleToolCalls:
    """Test handling of responses with multiple tool use blocks"""

    @pytest.fixture
    def ai_generator(self):
        """Create AIGenerator with mocked client"""
        with patch('ai_generator.anthropic.Anthropic') as mock_anthropic:
            generator = AIGenerator(api_key="test-key", model="test-model")
            return generator

    @pytest.fixture
    def mock_client(self, ai_generator):
        """Get the mocked client from ai_generator"""
        return ai_generator.client

    def test_handles_multiple_tool_use_blocks(self, ai_generator, mock_client, mock_tool_manager):
        """Test handling of response with multiple tool_use blocks"""
        # Create response with two tool_use blocks
        mock_response = Mock()
        mock_response.stop_reason = "tool_use"

        mock_tool_block1 = Mock()
        mock_tool_block1.type = "tool_use"
        mock_tool_block1.id = "tool_1"
        mock_tool_block1.name = "search_course_content"
        mock_tool_block1.input = {"query": "ML basics"}

        mock_tool_block2 = Mock()
        mock_tool_block2.type = "tool_use"
        mock_tool_block2.id = "tool_2"
        mock_tool_block2.name = "search_course_content"
        mock_tool_block2.input = {"query": "deep learning"}

        mock_response.content = [mock_tool_block1, mock_tool_block2]

        mock_final = Mock()
        mock_final.stop_reason = "end_turn"
        mock_text = Mock()
        mock_text.type = "text"
        mock_text.text = "Combined answer"
        mock_final.content = [mock_text]

        mock_client.messages.create.side_effect = [mock_response, mock_final]

        ai_generator.generate_response(
            query="Tell me about ML and deep learning",
            tools=[{"name": "search_course_content"}],
            tool_manager=mock_tool_manager
        )

        # Should have called execute_tool twice
        assert mock_tool_manager.execute_tool.call_count == 2


class TestAIGeneratorEdgeCases:
    """Test edge cases that should be handled gracefully"""

    @pytest.fixture
    def ai_generator(self):
        """Create AIGenerator with mocked client"""
        with patch('ai_generator.anthropic.Anthropic') as mock_anthropic:
            generator = AIGenerator(api_key="test-key", model="test-model")
            return generator

    @pytest.fixture
    def mock_client(self, ai_generator):
        """Get the mocked client from ai_generator"""
        return ai_generator.client

    def test_tool_use_response_without_tool_manager_only_tool_blocks(self, ai_generator, mock_client):
        """
        When stop_reason is 'tool_use' but no tool_manager provided,
        and response contains ONLY tool_use blocks (no text),
        should return a graceful fallback message instead of crashing.
        """
        mock_response = Mock()
        mock_response.stop_reason = "tool_use"

        # Simulate real Anthropic response: ONLY tool_use block, NO text block
        mock_tool_block = Mock(spec=['type', 'id', 'name', 'input'])  # No .text attribute!
        mock_tool_block.type = "tool_use"
        mock_tool_block.id = "tool_123"
        mock_tool_block.name = "search_course_content"
        mock_tool_block.input = {"query": "test"}

        mock_response.content = [mock_tool_block]  # Only tool block, no text!

        mock_client.messages.create.return_value = mock_response

        # Should return graceful fallback, not crash
        result = ai_generator.generate_response(
            query="test",
            tools=[{"name": "search"}],
            tool_manager=None  # No tool manager!
        )

        assert isinstance(result, str)
        assert "tool" in result.lower()  # Should mention tools are needed

    def test_empty_response_content_returns_fallback(self, ai_generator, mock_client):
        """
        If API returns empty content array, should return a fallback message
        instead of raising IndexError.
        """
        mock_response = Mock()
        mock_response.stop_reason = "end_turn"
        mock_response.content = []  # Empty content!

        mock_client.messages.create.return_value = mock_response

        result = ai_generator.generate_response(query="test")

        assert isinstance(result, str)
        assert len(result) > 0  # Should have some fallback message

    def test_response_content_first_block_is_not_text(self, ai_generator, mock_client):
        """
        If first content block is not TextBlock, should handle gracefully
        instead of raising AttributeError.
        """
        mock_response = Mock()
        mock_response.stop_reason = "end_turn"

        # First block has no .text attribute
        mock_other_block = Mock(spec=['type', 'data'])
        mock_other_block.type = "other"

        mock_response.content = [mock_other_block]

        mock_client.messages.create.return_value = mock_response

        result = ai_generator.generate_response(query="test")

        assert isinstance(result, str)
        assert len(result) > 0  # Should have some fallback message

    def test_finds_text_block_when_not_first(self, ai_generator, mock_client):
        """
        Should find and return text from a TextBlock even if it's not the first block.
        """
        mock_response = Mock()
        mock_response.stop_reason = "end_turn"

        # First block has no .text, second does
        mock_other_block = Mock(spec=['type', 'data'])
        mock_other_block.type = "other"

        mock_text_block = Mock()
        mock_text_block.type = "text"
        mock_text_block.text = "This is the actual response"

        mock_response.content = [mock_other_block, mock_text_block]

        mock_client.messages.create.return_value = mock_response

        result = ai_generator.generate_response(query="test")

        assert result == "This is the actual response"

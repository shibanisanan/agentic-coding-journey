import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from claude_agent_sdk import AssistantMessage, TextBlock, ToolUseBlock, ResultMessage
from first_agent import run_agent, MAX_ITERS


def make_text_message(text: str) -> AssistantMessage:
    msg = MagicMock(spec=AssistantMessage)
    block = MagicMock(spec=TextBlock)
    block.text = text
    msg.content = [block]
    return msg


def make_tool_use_message(name: str, input: dict) -> AssistantMessage:
    msg = MagicMock(spec=AssistantMessage)
    block = MagicMock(spec=ToolUseBlock)
    block.name = name
    block.input = input
    msg.content = [block]
    return msg


def make_result_message(cost: float = 0.001) -> ResultMessage:
    msg = MagicMock(spec=ResultMessage)
    msg.total_cost_usd = cost
    return msg


async def fake_query(*args, **kwargs):
    yield make_text_message("The answer is 42.")
    yield make_result_message()


async def fake_query_multi_text(*args, **kwargs):
    msg = MagicMock(spec=AssistantMessage)
    block1 = MagicMock(spec=TextBlock)
    block1.text = "First part."
    block2 = MagicMock(spec=TextBlock)
    block2.text = "Second part."
    msg.content = [block1, block2]
    yield msg
    yield make_result_message()


async def fake_query_with_tool(*args, **kwargs):
    yield make_tool_use_message("mcp__calc__calculator", {"expression": "6*7"})
    yield make_text_message("The result is 42.")
    yield make_result_message()


async def fake_query_runaway(*args, **kwargs):
    for _ in range(MAX_ITERS + 5):
        yield make_text_message("still going...")


@pytest.mark.asyncio
async def test_run_agent_returns_text():
    with patch("first_agent.query", side_effect=fake_query), \
         patch("first_agent.create_sdk_mcp_server"):
        result = await run_agent("what is 6 times 7?")
    assert result == "The answer is 42."


@pytest.mark.asyncio
async def test_run_agent_joins_multiple_text_blocks():
    with patch("first_agent.query", side_effect=fake_query_multi_text), \
         patch("first_agent.create_sdk_mcp_server"):
        result = await run_agent("explain something")
    assert result == "First part.\nSecond part."


@pytest.mark.asyncio
async def test_run_agent_handles_tool_use_without_error():
    with patch("first_agent.query", side_effect=fake_query_with_tool), \
         patch("first_agent.create_sdk_mcp_server"):
        result = await run_agent("what is 6 times 7?")
    assert "42" in result


@pytest.mark.asyncio
async def test_run_agent_stops_at_max_iters():
    with patch("first_agent.query", side_effect=fake_query_runaway), \
         patch("first_agent.create_sdk_mcp_server"):
        result = await run_agent("loop forever")
    assert result.count("still going...") == MAX_ITERS

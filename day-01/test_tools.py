import pytest
from first_agent import text_result, calculator, lookup_ticker


def test_text_result_shape():
    result = text_result("hello")
    assert result == {"content": [{"type": "text", "text": "hello"}]}


def test_text_result_empty():
    result = text_result("")
    assert result["content"][0]["text"] == ""


class TestCalculator:
    @pytest.mark.asyncio
    async def test_basic_arithmetic(self):
        result = await calculator.handler({"expression": "2 + 3"})
        assert result["content"][0]["text"] == "5"

    @pytest.mark.asyncio
    async def test_multiplication(self):
        result = await calculator.handler({"expression": "6 * 7"})
        assert result["content"][0]["text"] == "42"

    @pytest.mark.asyncio
    async def test_power(self):
        result = await calculator.handler({"expression": "2 ** 10"})
        assert result["content"][0]["text"] == "1024"

    @pytest.mark.asyncio
    async def test_math_sqrt(self):
        result = await calculator.handler({"expression": "sqrt(144)"})
        assert result["content"][0]["text"] == "12.0"

    @pytest.mark.asyncio
    async def test_math_pi(self):
        result = await calculator.handler({"expression": "pi"})
        assert float(result["content"][0]["text"]) == pytest.approx(3.14159, rel=1e-4)

    @pytest.mark.asyncio
    async def test_division_by_zero(self):
        result = await calculator.handler({"expression": "1 / 0"})
        assert result["content"][0]["text"].startswith("error:")

    @pytest.mark.asyncio
    async def test_invalid_expression(self):
        result = await calculator.handler({"expression": "not_a_function()"})
        assert result["content"][0]["text"].startswith("error:")

    @pytest.mark.asyncio
    async def test_builtins_blocked(self):
        result = await calculator.handler({"expression": "__import__('os')"})
        assert result["content"][0]["text"].startswith("error:")


class TestLookupTicker:
    @pytest.mark.asyncio
    async def test_known_ticker(self):
        result = await lookup_ticker.handler({"symbol": "AAPL"})
        assert result["content"][0]["text"] == "AAPL: $195.30"

    @pytest.mark.asyncio
    async def test_lowercase_input(self):
        result = await lookup_ticker.handler({"symbol": "msft"})
        assert result["content"][0]["text"] == "MSFT: $415.60"

    @pytest.mark.asyncio
    async def test_mixed_case_input(self):
        result = await lookup_ticker.handler({"symbol": "Tsla"})
        assert result["content"][0]["text"] == "TSLA: $247.15"

    @pytest.mark.asyncio
    async def test_unknown_ticker(self):
        result = await lookup_ticker.handler({"symbol": "FAKE"})
        assert "error" in result["content"][0]["text"]
        assert "FAKE" in result["content"][0]["text"]

    @pytest.mark.asyncio
    async def test_all_known_tickers(self):
        for symbol in ["AAPL", "GOOGL", "MSFT", "TSLA", "AMZN"]:
            result = await lookup_ticker.handler({"symbol": symbol})
            assert result["content"][0]["text"].startswith(f"{symbol}: $")

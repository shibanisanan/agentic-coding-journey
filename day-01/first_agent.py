import math
import anyio
from claude_agent_sdk import (
    query,
    tool,
    create_sdk_mcp_server,
    ClaudeAgentOptions,
    AssistantMessage,
    TextBlock,
    ToolUseBlock,
    ToolResultBlock,
    ResultMessage,
)


@tool(
    "calculator",
    "Evaluates a Python math expression. Supports +, -, *, /, **, "
    "and the math module (pi, sqrt, log, exp, etc.). Returns the numeric result as a string.",
    {"expression": str},
)
async def calculator(args):
    """Execute a math expression in a restricted namespace."""
    expression = args["expression"]
    safe_globals = {
        "__builtins__": {},
        **{k: getattr(math, k) for k in dir(math) if not k.startswith("_")},
    }
    print(f"my calc got: {expression}")
    try:
        result = str(eval(expression, safe_globals))
    except Exception as e:
        result = f"error: {e}"
    return {"content": [{"type": "text", "text": result}]}


FAKE_PRICES = {
    "AAPL": 195.30,
    "GOOGL": 178.92,
    "MSFT": 415.60,
    "TSLA": 247.15,
    "AMZN": 209.44,
}


@tool(
    "lookup_ticker",
    "Returns the current price of a stock given its ticker symbol (e.g. AAPL, MSFT). "
    "Returns an error if the symbol is not recognized.",
    {"symbol": str},
)
async def lookup_ticker(args):
    symbol = args["symbol"].upper()
    print(f"lookup_ticker got: {symbol}")
    if symbol in FAKE_PRICES:
        result = f"{symbol}: ${FAKE_PRICES[symbol]:.2f}"
    else:
        result = f"error: unknown ticker '{symbol}'"
    return {"content": [{"type": "text", "text": result}]}


async def run_agent(user_question: str) -> str:
    calc_server = create_sdk_mcp_server(
        name="calc",
        version="1.0.0",
        tools=[calculator, lookup_ticker],
    )

    options = ClaudeAgentOptions(
        mcp_servers={"calc": calc_server},
        allowed_tools=["mcp__calc__calculator", "mcp__calc__lookup_ticker"],
        model="sonnet",
    )

    final_text_parts = []
    iter_count = 0

    async for message in query(prompt=user_question, options=options):
        if isinstance(message, AssistantMessage):
            iter_count += 1
            print(f"\n--- iter {iter_count} ---")
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(f"[text] {block.text}")
                    final_text_parts.append(block.text)
                elif isinstance(block, ToolUseBlock):
                    print(f"[tool_use] {block.name}({block.input})")
                elif isinstance(block, ToolResultBlock):
                    # Tool result blocks can sometimes appear in assistant messages
                    print(f"[tool_result] {block.content}")
        elif isinstance(message, ResultMessage):
            # Final summary message at the end of the run
            if hasattr(message, "total_cost_usd") and message.total_cost_usd:
                print(f"\n[cost] ${message.total_cost_usd:.4f}")

    return "\n".join(final_text_parts)


async def main():
    question = input("Ask a question (math or stock prices): ").strip()
    if not question:
        print("No question provided.")
        return
    answer = await run_agent(question)
    print("\n=== FINAL ANSWER ===")
    print(answer)


if __name__ == "__main__":
    anyio.run(main)

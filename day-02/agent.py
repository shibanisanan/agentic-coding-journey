import asyncio

import math

from claude_agent_sdk import (

    AssistantMessage,

    ClaudeAgentOptions,

    TextBlock,

    ToolUseBlock,

    create_sdk_mcp_server,

    query,

    tool,

)


# ---- Tools ---------------------------------------------------------------

@tool(

    "calculator",

    "Evaluates a Python math expression. Supports +, -, *, /, **, and the "

    "math module (pi, sqrt, log, exp, etc.). Returns the numeric result as a string.",

    {"expression": str},

)

async def calculator(args):

    safe_globals = {

        "__builtins__": {},

        **{k: getattr(math, k) for k in dir(math) if not k.startswith("_")},

    }

    try:

        result = str(eval(args["expression"], safe_globals))

    except Exception as e:

        result = f"error: {e}"

    return {"content": [{"type": "text", "text": result}]}


FAKE_PRICES = {"AAPL": 195.30, "MSFT": 412.15, "NVDA": 1102.40, "SPY": 587.25}

@tool(

    "lookup_ticker",

    (

        "Returns the latest closing price (USD) for a US equity ticker. "

        "Use this for ANY question that mentions a ticker symbol — do NOT "

        "guess prices from your training data, which is stale."

    ),

    {"symbol": str},

)

async def lookup_ticker(args):

    sym = args["symbol"].upper()

    price = FAKE_PRICES.get(sym)

    text = f"{sym}: ${price}" if price else f"unknown ticker {args['symbol']}"

    return {"content": [{"type": "text", "text": text}]}


# ---- Agent wrapper -------------------------------------------------------

async def run_agent(user_question: str, system_prompt: str) -> dict:

    """Returns {'final_text': str, 'tool_calls': list, 'turns': int}.

    Tool names in tool_calls are stripped of the mcp__finance__ prefix so the

    eval can compare against plain names like 'calculator' / 'lookup_ticker'.

    """

    server = create_sdk_mcp_server(

        name="finance",

        version="1.0.0",

        tools=[calculator, lookup_ticker],

    )

    options = ClaudeAgentOptions(

        mcp_servers={"finance": server},

        allowed_tools=[

            "mcp__finance__calculator",

            "mcp__finance__lookup_ticker",

        ],

        system_prompt=system_prompt,

        max_turns=6,

    )

    final_text_parts: list[str] = []

    tool_calls: list[dict] = []

    turns = 0

    async for message in query(prompt=user_question, options=options):

        if isinstance(message, AssistantMessage):

            turns += 1

            for block in message.content:

                if isinstance(block, TextBlock):

                    final_text_parts.append(block.text)

                elif isinstance(block, ToolUseBlock):

                    short = block.name.replace("mcp__finance__", "")

                    tool_calls.append({"name": short, "input": block.input})

    return {

        "final_text": "".join(final_text_parts),

        "tool_calls": tool_calls,

        "turns": turns,

    }


# ---- Manual smoke test (optional) ----------------------------------------

if __name__ == "__main__":

    from prompts import GOOD_PROMPT

    async def _smoke():

        r = await run_agent("What's 0.30 * 0.12 + 0.70 * 0.05?", GOOD_PROMPT)

        print(r)

    asyncio.run(_smoke())


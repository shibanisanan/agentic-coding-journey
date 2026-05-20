# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Environment

Python 3.12 with a local venv at `venv/`. Always activate it before running scripts:

```bash
source venv/bin/activate
python day-01/first_agent.py
```

Key dependencies: `claude-agent-sdk` (0.2.82), `anyio`, `mcp`.

## Running agents

Each day's agent is a standalone script run directly:

```bash
source venv/bin/activate
python day-XX/agent_name.py
```

No build step, no test runner — agents are executed interactively.

## Architecture pattern

All agents follow the same structure:

1. **Define tools** using the `@tool` decorator from `claude_agent_sdk`. Each tool returns `{"content": [{"type": "text", "text": ...}]}`.
2. **Register tools as an in-process MCP server** via `create_sdk_mcp_server`, giving Claude structured tool-call access without a network hop.
3. **Run the agent** with `query(prompt=..., options=ClaudeAgentOptions(...))`, which returns an async iterator of `AssistantMessage` and `ResultMessage` objects.
4. **Stream and handle messages**: `AssistantMessage` contains `TextBlock` (model text), `ToolUseBlock` (tool invocations), and occasionally `ToolResultBlock`. `ResultMessage` carries final metadata like `total_cost_usd`.

The `allowed_tools` list in `ClaudeAgentOptions` pre-approves specific tools (format: `mcp__<server_name>__<tool_name>`) so the agent doesn't pause for permission prompts.

## Tool sandboxing

The `calculator` tool uses `eval` with a restricted `safe_globals` that strips `__builtins__` and exposes only the `math` module. This is a learning-appropriate sandbox — not a security boundary for untrusted input.

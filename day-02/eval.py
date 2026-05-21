import asyncio

from agent import run_agent

from prompts import BAD_PROMPT, GOOD_PROMPT

QUESTIONS = [

    # (question, expected_tools_called_at_least_once)

    ("What's 0.30 * 0.12 + 0.70 * 0.05?", {"calculator"}),

    ("If I own 100 AAPL and 50 MSFT, what's my position value?", {"lookup_ticker", "calculator"}),

    ("Compute the 5-year future value of $50,000 at a 7.1% annual return.", {"calculator"}),

    ("What is NVDA trading at right now?", {"lookup_ticker"}),

    ("In one sentence, what's the difference between alpha and beta?", set()),  # no tool needed

  ("/What's the implied vol of AAPL?", set()),

]

def score_run(result, expected_tools):

    called = {tc["name"] for tc in result["tool_calls"]}

    return {

        "called":  sorted(called),

        "missing": sorted(expected_tools - called),

        "extras":  sorted(called - expected_tools),

    }

async def main():

    for label, prompt in [("BAD", BAD_PROMPT), ("GOOD", GOOD_PROMPT)]:

        print(f"\n========== {label} ==========")

        for q, expected in QUESTIONS:

            r = await run_agent(q, prompt)

            s = score_run(r, expected)

            print(f"\nQ: {q}")

            print(f"   tools_called: {s['called']}  missing: {s['missing']}  extras: {s['extras']}  turns: {r['turns']}")

            print(f"   final: {r['final_text'][:200]}")

if __name__ == "__main__":

    asyncio.run(main())


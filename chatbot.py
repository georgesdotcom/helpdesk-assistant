import asyncio
import os

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from client.helpdesk_client import call_tool, connect, list_tools, read_summary

load_dotenv()

MODEL = "gemini-3.8-flash"
MAX_TOOL_ROUNDS = 5
MAX_ATTEMPTS = 4
RETRY_CODES = (429, 500, 503, 504)
WRITE_TOOLS = {"close_ticket", "create_ticket"}  # these change data

SYSTEM_PROMPT = (
    "You are HelpDesk Assistant. Use the tools to answer questions about "
    "support tickets. Never invent ticket data. For close_ticket and "
    "create_ticket, say what you are about to do and call the tool; the "
    "user will be asked to confirm."
)

gemini = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"],
    http_options=types.HttpOptions(timeout=30000),  # 30 s per request
)


def to_declarations(tools):
    """Turn MCP tool info into Gemini function declarations."""
    return [
        types.FunctionDeclaration(
            name=t.name,
            description=t.description or "",
            parameters_json_schema=getattr(t, "inputSchema", None)
            or getattr(t, "input_schema", None),
        )
        for t in tools
    ]


async def ask_gemini(contents, config):
    """One Gemini call. Retry busy errors; stop at once on the daily quota."""
    for attempt in range(MAX_ATTEMPTS):
        try:
            return await gemini.aio.models.generate_content(
                model=MODEL, contents=contents, config=config
            )
        except errors.APIError as e:
            daily = "perday" in str(e).lower().replace(" ", "")
            if e.code == 429 and daily:
                raise RuntimeError(
                    "Daily Gemini quota used up. Try again after the reset "
                    "(about 10:00 AM Lebanon time)."
                ) from e
            if e.code in RETRY_CODES and attempt < MAX_ATTEMPTS - 1:
                wait = 10 * 2 ** attempt
                print(f"[Google busy ({e.code}), waiting {wait}s]")
                await asyncio.sleep(wait)
            else:
                raise


def confirmed(name, args):
    """Ask the human before any tool that changes data."""
    print(f"\n[The assistant wants to run {name} with {args}]")
    return input("Allow this? (y/n): ").strip().lower() == "y"


async def run_tool(session, name, args):
    """Run one tool call. Data-changing tools need a yes from the user."""
    if name in WRITE_TOOLS:
        if not confirmed(name, args):
            return "The user declined. Nothing was changed."
        args = {**args, "confirm": True}
    return await call_tool(session, name, args)


async def answer(session, contents, config):
    """The tool-use loop: ask Gemini, run the tools it asks for, repeat."""
    for _ in range(MAX_TOOL_ROUNDS):
        response = await ask_gemini(contents, config)
        if not response.candidates or not response.candidates[0].content:
            return "Gemini returned no answer. Please rephrase."
        contents.append(response.candidates[0].content)

        calls = response.function_calls
        if not calls:
            return response.text or "Gemini returned an empty answer."

        results = []
        for call in calls:
            output = await run_tool(session, call.name, dict(call.args or {}))
            results.append(
                types.Part.from_function_response(
                    name=call.name, response={"result": output}
                )
            )
        contents.append(types.Content(role="user", parts=results))

    return "I stopped because I used too many tool steps. Please rephrase."


async def main():
    async with connect() as session:
        tools = await list_tools(session)
        print("Tools:", ", ".join(t.name for t in tools))

        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[types.Tool(function_declarations=to_declarations(tools))],
            automatic_function_calling=types.AutomaticFunctionCallingConfig(
                disable=True
            ),
        )

        contents = []
        print("HelpDesk Assistant ready. Type /summary for the summary, 'quit' to stop.")
        while True:
            text = input("\nYou: ").strip()
            if not text:
                continue
            if text.lower() in ("quit", "exit"):
                break
            if text.lower() == "/summary":
                print("\nSummary:", await read_summary(session))
                continue
            start = len(contents)
            contents.append(
                types.Content(role="user", parts=[types.Part(text=text)])
            )
            try:
                print("\nAssistant:", await answer(session, contents, config))
            except Exception as e:
                del contents[start:]  # drop the failed turn
                print(f"\n[Error: {e}]")


if __name__ == "__main__":
    asyncio.run(main())
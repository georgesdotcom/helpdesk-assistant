import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from client.helpdesk_client import (
    call_tool,
    connect,
    get_prompt,
    list_tools,
    read_summary,
)

TICKET_ID = 1  # a ticket that exists in your TICKETS test data


def run_session(steps):
    """Start a fresh server, run steps(session), return its result.
    Each call starts a new server, so data changes never leak between tests."""

    async def _go():
        async with connect() as session:
            return await steps(session)

    return asyncio.run(_go())


def test_server_has_five_or_more_tools():
    tools = run_session(list_tools)
    names = {t.name for t in tools}
    assert len(names) >= 5
    assert {"list_tickets", "get_ticket", "search_tickets",
            "close_ticket", "create_ticket"} <= names


def test_list_tickets_returns_data():
    text = run_session(lambda s: call_tool(s, "list_tickets", {}))
    assert text.strip() != ""


def test_get_ticket_unknown_id_does_not_crash():
    text = run_session(lambda s: call_tool(s, "get_ticket", {"ticket_id": 99999}))
    assert text.strip() != ""
    assert "99999" in text or "not found" in text.lower()


def test_close_ticket_without_confirm_changes_nothing():
    async def steps(s):
        await call_tool(s, "close_ticket", {"ticket_id": TICKET_ID})
        return await call_tool(s, "get_ticket", {"ticket_id": TICKET_ID})

    text = run_session(steps)
    assert "closed" not in text.lower()


def test_close_ticket_with_confirm_closes_it():
    async def steps(s):
        await call_tool(s, "close_ticket", {"ticket_id": TICKET_ID, "confirm": True})
        return await call_tool(s, "get_ticket", {"ticket_id": TICKET_ID})

    text = run_session(steps)
    assert "closed" in text.lower()


def test_create_ticket_needs_confirm_then_can_be_found():
    async def steps(s):
        args = {"title": "Zebra printer jam"}
        await call_tool(s, "create_ticket", args)  # no confirm
        before = await call_tool(s, "search_tickets", {"keyword": "Zebra"})
        await call_tool(s, "create_ticket", {**args, "confirm": True})
        after = await call_tool(s, "search_tickets", {"keyword": "Zebra"})
        return before, after

    before, after = run_session(steps)
    assert "zebra" not in before.lower()
    assert "zebra" in after.lower()


def test_summary_resource_has_content():
    text = run_session(read_summary)
    assert text.strip() != ""


def test_triage_prompt_is_available():
    async def steps(s):
        return await s.list_prompts()

    prompts = run_session(steps)
    assert "triage_ticket" in [p.name for p in prompts.prompts]
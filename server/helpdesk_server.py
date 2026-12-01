from mcp.server.mcpserver import MCPServer

mcp = MCPServer("HelpDesk")

# Test data only. No real people or real data.
TICKETS = {
    1: {"id": 1, "title": "Printer not working", "status": "open"},
    2: {"id": 2, "title": "Forgot email password", "status": "open"},
    3: {"id": 3, "title": "Laptop is slow", "status": "closed"},
}

def _all_tickets():
    return list(TICKETS.values()) if isinstance(TICKETS, dict) else list(TICKETS)


@mcp.tool()
def list_tickets() -> list[dict]:
    """List all tickets."""
    return _all_tickets()


@mcp.tool()
def get_ticket(ticket_id: int) -> dict:
    """Get one ticket by its id."""
    for t in _all_tickets():
        if t.get("id") == ticket_id:
            return t
    return {"error": f"Ticket {ticket_id} not found"}

@mcp.tool()
def search_tickets(keyword: str) -> list[dict]:
    """Search test tickets by a word in the title."""
    word = keyword.lower()
    return [t for t in TICKETS.values() if word in t["title"].lower()]


@mcp.tool()
def close_ticket(ticket_id: int, confirm: bool = False) -> dict:
    """Close a test ticket. Needs confirm=True. Ask the user first."""
    ticket = TICKETS.get(ticket_id)
    if ticket is None:
        return {"error": f"Ticket {ticket_id} not found"}
    if ticket["status"] == "closed":
        return {"message": f"Ticket {ticket_id} is already closed"}
    if not confirm:
        return {
            "needs_confirmation": True,
            "message": f"Close ticket {ticket_id} ({ticket['title']})? Ask the user to confirm.",
        }
    ticket["status"] = "closed"
    return {"message": f"Ticket {ticket_id} is now closed", "ticket": ticket}


@mcp.tool()
def create_ticket(title: str, confirm: bool = False) -> dict:
    """Create a new open test ticket. Needs confirm=True. Ask the user first."""
    title = title.strip()
    if not title:
        return {"error": "Title cannot be empty"}
    if not confirm:
        return {
            "needs_confirmation": True,
            "message": f"Create a new ticket titled '{title}'? Ask the user to confirm.",
        }
    new_id = max(TICKETS) + 1
    TICKETS[new_id] = {"id": new_id, "title": title, "status": "open"}
    return {"message": f"Ticket {new_id} created", "ticket": TICKETS[new_id]}

@mcp.resource("helpdesk://summary")
def ticket_summary() -> str:
    """Short summary of how many tickets are open and closed."""
    total = len(TICKETS)
    open_count = sum(1 for t in TICKETS.values() if t["status"] == "open")
    closed_count = total - open_count
    return f"Total: {total}. Open: {open_count}. Closed: {closed_count}."


@mcp.prompt()
def triage_ticket(ticket_id: int) -> str:
    """Ask the assistant to review one ticket and suggest next steps."""
    return (
        f"Look at ticket {ticket_id} with the get_ticket tool. "
        "Tell me what the problem is in one sentence. "
        "Suggest one next step. "
        "Do not close the ticket unless I say yes."
    )
if __name__ == "__main__":
    mcp.run()
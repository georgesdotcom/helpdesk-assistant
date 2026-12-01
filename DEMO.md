# 5-minute demo script

Before: the Gemini quota must be fresh (about 10:00 AM Lebanon time). This demo sends 6 prompts to Gemini, about 12 requests of the 20 per day, so no test runs before it.

0:00 - Intro (30 s)
HelpDesk Assistant: an MCP server (5 tools, 1 resource, 1 prompt: triage_ticket), an MCP client, and a chatbot with gemini-3.8-flash. All data is test data.

0:30 - Start (20 s)
Run `python chatbot.py`. Show the line "Tools: list_tickets, get_ticket, search_tickets, close_ticket, create_ticket".

0:50 - Read tools (50 s)
Type: list all tickets
Type: search tickets for printer
Say: the server only describes the tools. The model decides which one to call.

1:40 - Safety (80 s)
Type: close ticket 1, answer n. Say: nothing changed, the model cannot close alone.
Type: close ticket 1, answer y. Say: ticket 1 is now closed.

3:00 - Create (40 s)
Type: create ticket Monitor flickers, answer y. Say: creating also needs a confirmation.

3:40 - Resource and errors (50 s)
Type: /summary. Say: stretch goal, it reads the resource, no Gemini call. Expect Total 4, Open 2, Closed 2.
Type: get ticket 99. Say: unknown id, handled without a crash.

4:30 - Tests and close (30 s)
Type quit, run `pytest -v`: 8 passed. Mention the model change (2.5 closed to new users), the retry on 429/500/503/504, the 30 s timeout, MAX_TOOL_ROUNDS = 5.
# HelpDesk Assistant

A chatbot that manages support tickets through MCP. It uses Gemini 3.8 Flash (`gemini-3.8-flash`) and a tool-use loop. All ticket data is test data.

## Parts
- `server/helpdesk_server.py`: MCP server with 5 tools (list_tickets, get_ticket, search_tickets, close_ticket, create_ticket), 1 resource (`helpdesk://summary`), 1 prompt (`triage_ticket`)
- `client/helpdesk_client.py`: MCP client (connect, list tools, call tools, read resource, get prompt)
- `chatbot.py`: chatbot host with the Gemini tool-use loop
- `tests/test_helpdesk.py`: 8 pytest tests
- `ACCEPTANCE.md`: the 7 acceptance conversations

## Setup
1. `py -m venv .venv`
2. `.venv\Scripts\Activate.ps1`
3. `pip install "mcp[cli]" google-genai python-dotenv pytest`
4. Create a `.env` file with `GEMINI_API_KEY=your_key` (get a key from Google AI Studio). Never commit `.env`.

## Run
- Chatbot: `py chatbot.py`
- Tests: `pytest`

## Safety
- `close_ticket` and `create_ticket` need confirmation. The chatbot asks the user (y/n) before running them.
- `MAX_TOOL_ROUNDS = 5` stops endless tool loops.
- Rate limit errors (429) are retried up to 3 times, other errors are shown as text.

## Dependencies and licences
| Package | Use | Licence |
|---------|-----|---------|
| mcp | MCP server and client | MIT |
| google-genai | Gemini API client | Apache-2.0 |
| python-dotenv | Reads the key from `.env` | BSD-3-Clause |
| pytest | Tests | MIT |

The Gemini API is a hosted service, not open source. This project is under the MIT licence (see `LICENSE`).

## Model note

The course document says gemini-2.5-flash. Google no longer offers it to new users (404 NOT_FOUND), so I used gemini-3.8-flash. The code is the same, only the MODEL string in chatbot.py changed. The free tier allows 20 requests per day per model.
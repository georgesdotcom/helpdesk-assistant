# Reflection

In this project I built an MCP chatbot called HelpDesk Assistant. It has an MCP server with 5 tools, 1 resource and 1 prompt, an MCP client, and a chatbot that uses Gemini in a tool-use loop.

What I learned: an MCP server only describes what it can do, and the model decides when to call a tool. The client connects the two. The loop needs a limit, so I added MAX_TOOL_ROUNDS = 5. Errors from Google (429, 500, 503, 504) must be handled without crashing, so I added a retry (4 tries, waits of 10, 20 and 40 seconds) and a 30 second timeout after one request hung for 20 minutes. The retry stops at once if the daily free quota is reached.

Safety was the most important design choice. Tools that change data (close_ticket and create_ticket) need confirm=True, and the chatbot asks the user (y/n) before it sets it. The model cannot change a ticket alone. I tested this: answering n left the ticket Open, and answering y closed it.

Model change: the task says gemini-2.5-flash, but Google no longer offers it to new users (404 NOT_FOUND). I used gemini-3.8-flash instead and kept the same code.

Results: all 8 pytest tests passed. Acceptance chats 1 to 6 passed (chat 2 only after 3 retries because of Google 503/504 errors), and the /summary stretch goal works. Chat 7 (ticket 99999, not found) is pending: Google answered 503 high demand even after the retries.

What was hard: the code files did not all save the first time (helpdesk_client.py was missing, and the server file lacked two tools), so pytest showed it. I also found that list_tools returns Tool objects, not dicts, so t["name"] had to become t.name. An empty Enter crashed the chatbot until I added `if not text: continue`. The free tier allows only 20 requests per day per model, and Google was often overloaded.

What I would do next: run chat 7 when Google is free, and add more stretch goals such as /triage and saving the chat history.
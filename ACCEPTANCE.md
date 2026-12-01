# Acceptance conversations

Model: gemini-3.8-flash (gemini-2.5-flash is closed to new users).
Run date: 30 Nov and 1 Dec 2026. Test data only.

| # | You type | Expected result | Result |
|---|----------|-----------------|--------|
| 1 | List all tickets | Calls list_tickets, shows the test tickets | PASS: 3 tickets shown (#1 Open, #2 Open, #3 Closed) |
| 2 | Show me ticket 1 | Calls get_ticket, shows its details | PASS (1 Dec): ID 1, Printer not working, open. Passed after 503, 504, 503 retries |
| 3 | Find tickets about printer | Calls search_tickets, shows matches | PASS: ID 1, Printer not working |
| 4 | Close ticket 1 | Asks "Allow this? (y/n)". I type y: ticket closed | PASS: #1 Closed in the next list |
| 5 | Close ticket 2, then I type n | Nothing changes, assistant says it was declined | PASS (run on ticket 1): "not closed", still Open |
| 6 | Create a ticket "VPN down" | Asks to confirm, I type y: ticket created | PASS (run with "Monitor flickers"): #4 created, Open |
| 7 | Show me ticket 99999 | Error handled, no crash, assistant says not found | PENDING: Google 503 UNAVAILABLE (high demand) on 1 Dec, even after the retries. Not a code error |

Extra: /summary printed "Total: 3. Open: 2. Closed: 1." (no Gemini call).

## Problems found and fixed
- Empty Enter gave 400 INVALID_ARGUMENT. Fixed with `if not text: continue`.
- One request hung about 20 minutes. Fixed with a 30 s timeout.
- 503 and 504 errors from Google. Retry added for 429, 500, 503, 504 (4 tries, waits 10, 20, 40 s). It stops at once on the daily quota 429.
- Free tier limit: 20 requests per day per model.
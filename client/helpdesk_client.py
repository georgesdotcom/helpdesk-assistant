import sys
from contextlib import asynccontextmanager
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER_PATH = Path(__file__).resolve().parent.parent / "server" / "helpdesk_server.py"


@asynccontextmanager
async def connect():
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER_PATH)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            yield session


async def list_tools(session):
    result = await session.list_tools()
    return result.tools


async def call_tool(session, name, arguments=None):
    result = await session.call_tool(name, arguments or {})
    return "\n".join(b.text for b in result.content if getattr(b, "text", None))


async def read_summary(session):
    result = await session.read_resource("helpdesk://summary")
    return "\n".join(c.text for c in result.contents if getattr(c, "text", None))


async def get_prompt(session, name, arguments=None):
    result = await session.get_prompt(name, arguments or {})
    return result.messages
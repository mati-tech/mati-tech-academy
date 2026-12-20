---
title: MCP and connecting tools
module: 4
position: 2
minutes: 30
objectives:
  - Explain the Model Context Protocol
  - Build a small MCP server
  - Connect clients to tools and data safely
skills: [llm-application-building]
sources:
  - title: "Model Context Protocol: Introduction"
    url: https://modelcontextprotocol.io/
  - title: "MCP Python SDK"
    url: https://github.com/modelcontextprotocol/python-sdk
  - title: "MCP specification"
    url: https://modelcontextprotocol.io/specification/latest
---

## Why this matters

Every AI application used to write its own integration for each tool: one for GitHub, one for the CRM, one for the database. The **Model Context Protocol (MCP)** is an open standard that lets you write a tool integration once as an **MCP server** and use it from any MCP-capable **client**: Claude apps, Claude Code, ChatGPT, IDEs, agent frameworks and your own applications. It's become the common way to connect models to tools and data.

## How MCP works

- **Host / client**: the AI application (for example a desktop assistant or your agent) connects to one or more servers.
- **Server**: a program that exposes capabilities:
  - **Tools**: functions the model can call (with JSON Schema inputs).
  - **Resources**: data the client can read (files, records, documents) by URI.
  - **Prompts**: reusable prompt templates.
- **Transports**: **stdio** (the client starts the server as a local process) or **Streamable HTTP** (remote servers, with OAuth for authorisation).
- Messages use JSON-RPC; the SDKs hide the details.

Official SDKs exist for Python, TypeScript, Java, C#, Go, Kotlin and others, and thousands of servers already exist (GitHub, Slack, databases, browsers, file systems).

## A small server (Python SDK)

The example uses version 2 of the Python SDK (`pip install mcp`), where the high-level server class is `MCPServer`; in version 1 it was called `FastMCP`. It connects a client in memory to test the server:

```python
import asyncio
from mcp import Client
from mcp.server.mcpserver import MCPServer

server = MCPServer("velo-shop")
STOCK = {"VX-200": 3, "VX-300": 0}

@server.tool()
def check_stock(model: str) -> dict:
    """Return how many bikes of a model are in stock, e.g. model='VX-200'."""
    return {"model": model, "in_stock": STOCK.get(model, 0)}

@server.resource("policy://returns")
def returns_policy() -> str:
    """The shop's returns policy."""
    return "Unused items can be returned within 14 days of delivery."

async def main():
    async with Client(server) as client:          # in-memory connection, handy for tests
        tools = await client.list_tools()
        for t in tools.tools:
            print("tool:", t.name, "| params:", list(t.input_schema["properties"]))
        result = await client.call_tool("check_stock", {"model": "VX-200"})
        print("result:", result.content[0].text)
        res = await client.read_resource("policy://returns")
        print("resource:", res.contents[0].text)

asyncio.run(main())
```

```text
tool: check_stock | params: ['model']
result: {
  "model": "VX-200",
  "in_stock": 3
}
resource: Unused items can be returned within 14 days of delivery.
```

The type hints and docstring become the tool's schema and description automatically. To use the server from a desktop client, run it over stdio (`server.run()` in a script) and add it to the client's configuration; for remote use, serve it over Streamable HTTP behind authentication.

## Using MCP in your own application

Your agent can act as an MCP client: connect to servers, list their tools, pass them to the model as tool definitions, and forward the model's tool calls to the right server. Several model APIs can also connect to remote MCP servers directly (an "MCP connector"), so the provider handles the calls.

## Security

MCP servers can read data and take actions, so treat them like any integration with access to your systems:

- **Install only trusted servers**; a local server runs code on your machine with your permissions. Review open-source servers and pin versions.
- **Least privilege**: scoped tokens, read-only modes, access only to needed folders or tables.
- **Authenticate remote servers** (OAuth) and never pass user tokens through to unrelated services.
- **Tool poisoning and injection**: tool descriptions and results are text the model reads; a malicious server or document can contain hidden instructions. Keep humans approving sensitive actions, and limit which servers are combined in one session.
- **Log** tool calls and arguments.

## Common mistakes

- **Writing custom integrations** for every app when an MCP server would serve all.
- **Installing random community servers** with broad access.
- **Exposing write tools** without confirmation.
- **Vague tool descriptions**: the same rules as lesson 2.2 apply.

## Try it

Design an MCP server for your school's timetable: list two tools and one resource, their inputs, and which permissions each needs.

Possible answer: tools `find_lessons(group: str, date: str)` (read-only, any student) and `book_consultation(teacher: str, slot_id: str)` (write, requires the logged-in student's identity and confirmation); resource `rules://attendance` (read-only text of the attendance rules). Serve it over Streamable HTTP with OAuth so each student only acts as themselves.

## Summary

- MCP standardises how AI clients connect to tools, resources and prompts on servers.
- SDKs turn typed, documented functions into tools; servers run over stdio or Streamable HTTP.
- Trust, least privilege, authentication, human approval and logging keep MCP integrations safe.

## Key terms

- **MCP:** Model Context Protocol, an open standard for tool and data connections.
- **MCP server:** A program exposing tools, resources and prompts.
- **MCP client:** An AI application connecting to servers.
- **Resource:** Readable data exposed by URI.
- **Transport:** How client and server communicate (stdio, Streamable HTTP).

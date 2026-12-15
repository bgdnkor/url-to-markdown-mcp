"""Zero-SDK stdio MCP Server for SSRF-hardened URL-to-Markdown & LLM Metadata Extraction.

Implements Model Context Protocol JSON-RPC 2.0 over stdin/stdout so Claude Desktop,
Cursor, Windsurf, Cline, and autonomous agents can convert web pages into clean Markdown
without headless browsers or paid API keys.
"""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for cand in (ROOT, ROOT.parent.parent / "services" / "funnel"):
    if (cand / "extractor.py").exists() and str(cand) not in sys.path:
        sys.path.insert(0, str(cand))

import extractor  # noqa: E402

SERVER_INFO = {"name": "url-to-markdown-mcp", "version": "1.0.0"}
PROTOCOL_VERSION = "2024-11-05"

TOOLS = [
    {
        "name": "fetch_url_markdown",
        "description": (
            "Fetch a public URL safely (with redirect-SSRF protection) and convert it into clean, "
            "LLM-ready Markdown with title, description, headings, JSON-LD types, links, and token estimate. "
            "Zero browsers, zero API keys."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Public URL or domain to fetch (e.g. https://docs.stripe.com/api)",
                },
                "maxChars": {
                    "type": "integer",
                    "default": 24000,
                    "minimum": 500,
                    "maximum": 60000,
                    "description": "Maximum characters of Markdown to return (500-60000).",
                },
            },
            "required": ["url"],
        },
    },
    {
        "name": "fetch_urls_markdown_bulk",
        "description": (
            "Concurrently fetch up to 20 public URLs and extract clean LLM-ready Markdown and metadata "
            "with SSRF protection."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "urls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of public URLs (max 20 per call).",
                },
                "maxChars": {
                    "type": "integer",
                    "default": 12000,
                    "minimum": 500,
                    "maximum": 60000,
                },
                "maxConcurrency": {
                    "type": "integer",
                    "default": 5,
                    "minimum": 1,
                    "maximum": 10,
                },
            },
            "required": ["urls"],
        },
    },
]


async def _fetch_bulk(urls: list[str], max_chars: int, max_concurrency: int) -> list[dict]:
    sem = asyncio.Semaphore(max(1, min(max_concurrency, 10)))

    async def _one(u: str) -> dict:
        async with sem:
            return await extractor.extract_url_to_markdown(u, max_chars=max_chars)

    return list(await asyncio.gather(*(_one(u) for u in urls)))


async def handle_request(msg: dict) -> dict | None:
    method = msg.get("method")
    req_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}

    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        try:
            if name == "fetch_url_markdown":
                url = str(args.get("url", "")).strip()
                if not url:
                    raise ValueError("Missing required argument: url")
                max_chars = int(args.get("maxChars", 24000))
                payload = await extractor.extract_url_to_markdown(url, max_chars=max_chars)
            elif name == "fetch_urls_markdown_bulk":
                urls = [str(u).strip() for u in (args.get("urls") or []) if str(u).strip()][:20]
                if not urls:
                    raise ValueError("Missing required argument: urls")
                max_chars = int(args.get("maxChars", 12000))
                conc = int(args.get("maxConcurrency", 5))
                payload = await _fetch_bulk(urls, max_chars=max_chars, max_concurrency=conc)
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Unknown tool: {name}"},
                }
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload, indent=2, ensure_ascii=False)}],
                    "isError": False,
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Error: {exc}"}],
                    "isError": True,
                },
            }

    if req_id is None:
        return None
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


async def serve_stdio() -> None:
    loop = asyncio.get_running_loop()
    reader = asyncio.StreamReader()
    protocol = asyncio.StreamReaderProtocol(reader)
    await loop.connect_read_pipe(lambda: protocol, sys.stdin)

    while True:
        raw = await reader.readline()
        if not raw:
            break
        line = raw.decode("utf-8", "ignore").strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        else:
            resp = await handle_request(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    asyncio.run(serve_stdio())

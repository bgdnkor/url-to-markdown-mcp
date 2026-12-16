# URL to Clean Markdown MCP Server

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-bgdnkor-url-to-markdown-mcp-16774d98/badge.svg)](https://www.tensorblock.co/mcp/servers/github-bgdnkor-url-to-markdown-mcp-16774d98)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![MCP Server](https://img.shields.io/badge/MCP-stdio%20%7C%20OCI-purple.svg)](#mcp-server-claude-desktop--cursor--windsurf)
[![x402 v2 Base USDC](https://img.shields.io/badge/x402%20v2-Base%20USDC%20%240.005%2Fcall-0052FF.svg)](#hosted-x402-v2-micro-api-base-mainnet-usdc--zero-signup-zero-kyc)

Convert any public webpage into **clean, LLM-ready Markdown + structured metadata** (`title`, `description`, `author`, `publishedDate`, `headings`, `jsonLdTypes`, `links`, `wordCount`, `estimatedTokens`) with built-in **redirect-SSRF protection**.

Zero headless browsers. Zero paid scraper API keys (no Firecrawl / Jina / Tavily key required). MIT licensed.

- **Live Web UI, x402 API Endpoint & Docs:** https://bgdnkor.github.io/ai-readiness-seo-auditor/
- **Companion MCP Servers:**
  - [AI Readiness & `llms.txt` Quality Auditor](https://github.com/bgdnkor/ai-readiness-seo-auditor) (`io.github.bgdnkor/ai-readiness-seo-auditor`)
  - [B2B Contact, Tech Stack & Live Hiring Enricher](https://github.com/bgdnkor/b2b-contact-enricher) (`io.github.bgdnkor/b2b-contact-enricher`)

## Features
- **Main-content Markdown extraction** powered by `trafilatura` + BeautifulSoup fallback for docs & landing pages.
- **Direct Markdown / plain-text passthrough** (handles UTF-8 BOM, `.md` / `/llms.txt` cleanly).
- **Security-first SSRF protection:** blocks private/loopback/link-local/CGNAT IPs and internal hostnames on both initial URL and every HTTP redirect hop, with a strict 2 MB body cap.
- **Zero-SDK JSON-RPC 2.0 MCP server** with single-URL and concurrent bulk (up to 20 URLs) tools.

## MCP Server (Claude Desktop / Cursor / Windsurf)

Exposes 2 tools over standard `stdio`:
- `fetch_url_markdown(url, maxChars)` — fetch one public URL and return clean Markdown + structured metadata
- `fetch_urls_markdown_bulk(urls, maxChars, maxConcurrency)` — concurrently extract up to 20 URLs

### Option A: Docker / OCI (zero Python setup)
```json
{
  "mcpServers": {
    "url-to-markdown": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "ghcr.io/bgdnkor/url-to-markdown-mcp:1.0.0"]
    }
  }
}
```

### Option B: Local Python
```bash
git clone https://github.com/bgdnkor/url-to-markdown-mcp.git
cd url-to-markdown-mcp
pip install -r requirements.txt
```
```json
{
  "mcpServers": {
    "url-to-markdown": {
      "command": "python3",
      "args": ["/path/to/url-to-markdown-mcp/mcp_server.py"]
    }
  }
}
```

## Glama MCP Server Listing

You can browse this server's tools, inspect its quality checks, and test it online using [Glama MCP Inspector](https://glama.ai/mcp/inspector) on its [Glama MCP Server listing](https://glama.ai/mcp/servers/@bgdnkor/url-to-markdown-mcp):

[![url-to-markdown-mcp server](https://glama.ai/mcp/servers/@bgdnkor/url-to-markdown-mcp/badges/card.svg)](https://glama.ai/mcp/servers/@bgdnkor/url-to-markdown-mcp)

## Hosted x402 v2 Micro-API (Base Mainnet USDC — Zero Signup, Zero KYC)

Need a hosted HTTP endpoint for autonomous AI agents? Our **x402 v2** API (`exact` / EIP-3009 USDC on Base Mainnet `eip155:8453`, PayAI facilitator, gas-sponsored settlement) lets agents pay per call with **zero accounts, zero API keys, and zero KYC**:

| Endpoint | Price (Base USDC) | What it returns |
|---|---:|---|
| `POST /api/x402/markdown` | `$0.005` | Clean LLM-ready Markdown + metadata from any public URL |
| `POST /api/x402/audit` | `$0.010` | AI Readiness, `llms.txt` quality, AI bot matrix & SEO audit |
| `POST /api/x402/enrich` | `$0.020` | Ranked B2B emails, E.164 phones, MX, tech stack & live ATS jobs |
| `POST /api/x402/intel` | `$0.025` | Combined AI Readiness audit + B2B enrichment |
| `POST /api/x402/bulk-audit` | `$0.250` | Bulk audit + enrich up to 50 domains |

See the live API URL and `OpenAPI 3.1` discovery contract at **[bgdnkor.github.io/ai-readiness-seo-auditor](https://bgdnkor.github.io/ai-readiness-seo-auditor/)**.

## License
MIT

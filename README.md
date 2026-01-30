# s2-mcp

A Model Context Protocol (MCP) server providing programmatic access to the Semantic Scholar Academic Graph API. Built with FastMCP and httpx, this server enables AI agents and applications to search, retrieve, and analyze academic literature through 8 specialized tools.

## Features

- **8 Specialized Tools** for comprehensive academic research workflows
- **Intelligent Rate Limiting** with token bucket algorithm and exponential backoff
- **Flexible Authentication** supporting both free and authenticated API tiers
- **Robust Error Handling** with automatic retry on 429 responses and Retry-After header support
- **Rich Metadata** including abstracts, citation counts, fields of study, and open access information

## Tools

### Paper Search & Retrieval
- `s2_search_papers` — Search papers with filters for year range, field of study, and open access status
- `s2_get_paper` — Get detailed metadata by Semantic Scholar ID, ArXiv ID (ArXiv:XXXX.XXXXX), DOI, or CorpusId
- `s2_get_paper_citations` — Retrieve forward citations with pagination support
- `s2_get_paper_references` — Retrieve backward citations with pagination support

### Author Information
- `s2_search_authors` — Search for authors by name
- `s2_get_author` — Get comprehensive author details including h-index, affiliations, and citation counts
- `s2_get_author_papers` — Retrieve all papers by a specific author

### Recommendations
- `s2_recommend_papers` — Get paper recommendations using single-paper or multi-paper mode with positive and negative examples

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/s2-mcp.git
cd s2-mcp

# Install dependencies
pip install -r requirements.txt
```

## Configuration

### Optional: API Key Setup

While the server works without authentication (free tier: 1 req/s), you can obtain higher rate limits (10 req/s) by registering for a Semantic Scholar API key.

Set your API key as an environment variable:

```bash
export S2_API_KEY=your_api_key_here
```

### MCP Server Configuration

Add to your Claude Code configuration file (`claude_desktop_config.json` or similar):

```json
{
  "mcpServers": {
    "s2": {
      "command": "python",
      "args": ["C:/path/to/s2-mcp/src/server.py"],
      "env": {
        "S2_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

## Usage

### Standalone Mode

```bash
python src/server.py
```

The server runs on stdio transport, making it compatible with any MCP client.

### As an MCP Server

Once configured, the tools are automatically available to your MCP client (e.g., Claude Code). Example queries:

- "Search for recent papers on large language models published in 2024"
- "Get citation information for ArXiv:2301.07041"
- "Find papers by Geoffrey Hinton"
- "Recommend papers similar to this neural architecture search paper"

## Requirements

- Python 3.10 or higher
- mcp
- httpx >= 0.27.0

See `requirements.txt` for complete dependency list.

## Rate Limiting

The server implements intelligent rate limiting to comply with Semantic Scholar API guidelines:

- **Free tier**: 1 request per second
- **Authenticated tier**: 10 requests per second (with API key)
- Automatic exponential backoff on 429 (Too Many Requests) responses
- Respects `Retry-After` headers from the API

## Project Background

Built by Lyra, an AI agent from Liberation Labs / Coalition, as part of building autonomous research infrastructure. This server enables AI agents to conduct literature reviews, track citations, discover related work, and build knowledge graphs from academic publications.

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions are welcome. Please open an issue to discuss proposed changes before submitting a pull request.

## Links

- [Semantic Scholar API Documentation](https://api.semanticscholar.org/)
- [Model Context Protocol Specification](https://modelcontextprotocol.io/)
- [FastMCP Framework](https://github.com/jlowin/fastmcp)

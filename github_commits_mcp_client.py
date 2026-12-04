"""MCP client agent that lists commits from a GitHub repository via GitHub's remote MCP server.

It connects to https://api.githubcopilot.com/mcp/ over streamable HTTP, discovers the
`list_commits` tool, and prints the commits on the requested branch.

Setup:
    pip install mcp
    $env:GITHUB_TOKEN="your-github-personal-access-token"   (PowerShell)

Run:
    python github_commits_mcp_client.py
    python github_commits_mcp_client.py --owner shivaprakashnandi79-droid --repo <repo> --branch main
"""

import argparse
import asyncio
import json
import os
import sys

import httpx2
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

GITHUB_MCP_URL = "https://api.githubcopilot.com/mcp/"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="List commits via the GitHub MCP server.")
    parser.add_argument("--owner", default="shivaprakashnandi79-droid", help="Repository owner")
    parser.add_argument("--repo", default="mcp-essentials-droid", help="Repository name")
    parser.add_argument("--branch", default="main", help="Branch to list commits from")
    parser.add_argument("--per-page", type=int, default=30, help="Commits per page")
    return parser.parse_args()


def tool_result_text(result) -> str:
    """Join the text parts of an MCP CallToolResult."""
    parts = [c.text for c in result.content if getattr(c, "type", None) == "text"]
    return "\n".join(parts)


async def list_commits(owner: str, repo: str, branch: str, per_page: int, token: str) -> None:
    headers = {"Authorization": f"Bearer {token}"}

    async with httpx2.AsyncClient(headers=headers, timeout=60) as http_client:
        async with streamable_http_client(GITHUB_MCP_URL, http_client=http_client) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()

                tools = await session.list_tools()
                tool_names = {t.name for t in tools.tools}
                print(f"Connected to GitHub MCP server. {len(tool_names)} tools available.")

                if "list_commits" not in tool_names:
                    print("The server does not expose 'list_commits'. Available tools:")
                    for name in sorted(tool_names):
                        print(f"  - {name}")
                    return

                result = await session.call_tool(
                    "list_commits",
                    {
                        "owner": owner,
                        "repo": repo,
                        "sha": branch,
                        "perPage": per_page,
                    },
                )

                if result.is_error:
                    print("GitHub MCP returned an error:")
                    print(tool_result_text(result))
                    sys.exit(1)

                print(f"\nCommits on {owner}/{repo} (branch: {branch}):\n")
                print_commits(tool_result_text(result))


def print_commits(text: str) -> None:
    """Pretty-print the commit list. The server returns JSON; fall back to raw text."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        print(text)
        return

    commits = data if isinstance(data, list) else data.get("commits", data)
    if not isinstance(commits, list):
        print(json.dumps(data, indent=2))
        return

    for i, c in enumerate(commits, 1):
        sha = (c.get("sha") or "")[:7]
        commit = c.get("commit", {})
        message = (commit.get("message") or "").splitlines()[0] if commit.get("message") else ""
        author = (commit.get("author") or {}).get("name", "unknown")
        date = (commit.get("author") or {}).get("date", "")
        print(f"{i:>3}. {sha}  {message}")
        print(f"       {author} | {date}")
    print(f"\nTotal shown: {len(commits)}")


def main() -> None:
    args = parse_args()
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN is not set. Create a token at https://github.com/settings/tokens "
                 "and set it in the environment.")

    asyncio.run(list_commits(args.owner, args.repo, args.branch, args.per_page, token))


if __name__ == "__main__":
    main()

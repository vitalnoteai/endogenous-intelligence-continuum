"""Expose registered workspace skills over MCP stdio, locally scoped by default."""
import argparse
import asyncio
import json
from concurrent.futures import ThreadPoolExecutor
from functools import partial

from mcp import stdio_server, types
from mcp.server import Server

from .registry import OPEN_CALLS, SKILLS, execute


CALLS = ThreadPoolExecutor(OPEN_CALLS, "eic-call")           # most calls only wait for an answer, so many may be open without holding up the others


def create_server(*, allow_public: bool = False, allow_memory: bool = False) -> Server:
    tools = {
        skill.name: types.Tool(
            name=skill.name, title=skill.title,
            description=skill.description + (f" Sends a request to {skill.destination}." if skill.destination else ""),
            inputSchema=skill.inputs.model_json_schema(),
            annotations=types.ToolAnnotations(readOnlyHint=not skill.persistent or skill.read_only,
                                              destructiveHint=skill.persistent and not skill.read_only,
                                              openWorldHint=bool(skill.destination)),
        )
        for skill in SKILLS.values() if (allow_public or not skill.destination) and (allow_memory or not skill.persistent)
    }

    async def list_tools(context, params):
        return types.ListToolsResult(tools=list(tools.values()))

    async def call_tool(context, params):
        try:
            if params.name not in tools:
                raise ValueError("Skill unavailable. List the enabled skills first.")
            receipt = await asyncio.get_running_loop().run_in_executor(CALLS, partial(execute, params.name, params.arguments or {}, allow_public=allow_public))
            # Older clients consume just the text block. Both forms carry identical provenance.
            text = json.dumps(receipt, ensure_ascii=False, allow_nan=False)
            return types.CallToolResult(content=[types.TextContent(text=text)], structuredContent=receipt)
        except (ValueError, PermissionError) as error:
            message = str(error)
        except Exception:
            message = "The skill could not complete. Check its local dependencies or provider availability."
        return types.CallToolResult(isError=True, content=[types.TextContent(text=message)])

    return Server(
        "eic-workspace", title="Endogenous Intelligence Continuum",
        get_tool_input_schema=lambda name: tools[name].input_schema if name in tools else None,
        on_list_tools=list_tools, on_call_tool=call_tool,
    )


async def serve(allow_public: bool, allow_memory: bool):
    server = create_server(allow_public=allow_public, allow_memory=allow_memory)
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--public-data", action="store_true", help="Also enable registered public API reads.")
    parser.add_argument("--project-memory", action="store_true", help="Enable local learning, retrieval and withdrawal.")
    args = parser.parse_args()
    asyncio.run(serve(args.public_data, args.project_memory))

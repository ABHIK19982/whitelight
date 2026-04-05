import json
from tools.filesystem_tools import *
import asyncio

TOOL_REGISTRY = {}

def register_tool():
    tools = [write_to_file,read_from_file,create_directory]
    for tool in tools:
        name = tool.name
        TOOL_REGISTRY[name] = tool


async def run_tool(tool_name, tool_input):
    loop = asyncio.get_event_loop()
    func = TOOL_REGISTRY[tool_name]
    return await loop.run_in_executor(
        None,
        lambda: func.invoke(tool_input)
    )

def create_tool_descriptions():
    tool_desc = []
    for tool_name , tool in TOOL_REGISTRY.items():
        desc = tool.model_dump(include=['name', 'description', 'args_schema', 'handle_tool_error'])
        desc['args_schema'] = desc['args_schema'].model_json_schema()
        tool_desc.append(desc)
    return '```json \n '+json.dumps(tool_desc)+'\n```'
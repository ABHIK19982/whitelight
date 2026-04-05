import asyncio
from tools import run_tool

async def run_task(task, state):
    for dep in task.get("depends_on", []):
        await state.results[dep]

    try:
        print(f"Executing tool {task['tool_name']}")
        print("tool_input -> ", end=' ')
        print(task["input"])
        result = await run_tool(task["tool_name"], task["input"])
        return result

    except Exception as e:
        return {"error": str(e)}

async def executor_node(state):
    tasks = state.plan["tasks"]
    futures = {}

    for task in tasks:
        print(task)
        futures[task["tool_id"]] = asyncio.create_task(run_task(task, state))

    results = {}
    for task_id, future in futures.items():
        results[task_id] = await future

    state.results.update(results)
    return state
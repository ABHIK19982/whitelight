import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import json
import dotenv
dotenv.load_dotenv('.env')
from workflows.agent_graph import build_graph
from schemas import AgentState
#from storage import load_state, save_state

app = FastAPI()

graph = build_graph()  # Inject your LLM

def format_message(node , value):
    if node == 'router':
        return value.get('intent_thoughts') + f"My final answer is {value.get('intent')}"
    elif node == 'planner':
        return '\n'.join([f"{i['tool_name']}" for i in value['plan']['tasks']])
    elif node == 'direct_llm':
        return value['final_answer']
    elif node == 'evaluator':
        if value.state in ('done','human','failed'):
            return "Preparing output"
        elif value.state == 'running':
            return value['messages'][-2]['text'] + '. Continuing on the task..'
    else:
        return value


async def stream_agent(query):
    async for step in graph.astream({ "raw_user_query": query}, config = {'configurable': {'thread_id': 12}}):

        # step is usually {node_name: state_update}
        for node, value in step.items():

            yield {
                "node": node,
                "response": format_message(node , value)
            }

@app.websocket("/ws/agent")
async def agent_ws(websocket: WebSocket):
    await websocket.accept()

    try:
        # Receive initial request
        data = await websocket.receive_json()
        query = data.get("query")

        async for event in stream_agent(query):
            await websocket.send_text(json.dumps({
                "type": "event",
                "data": event
            }))

        await websocket.send_text(json.dumps({
            "type": "done"
        }))

    except WebSocketDisconnect:
        print("Client disconnected")

if __name__ == '__main__':
    uvicorn.run(app, host = '0.0.0.0', port = 8888)

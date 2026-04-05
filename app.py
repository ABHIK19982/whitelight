import uvicorn
from fastapi import FastAPI
from starlette.responses import JSONResponse

from workflows.agent_graph import build_graph
from schemas import AgentState

app = FastAPI()
graph = build_graph()

async def one_shot_agent(query):
    response = await graph.ainvoke({"raw_user_query": query},
                                   config = {"configurable": {"thread_id": 12}})
    return response

@app.get("/agent")
async def get_response(query):
    response = await one_shot_agent( query = query)
    return JSONResponse(status_code= 200 , content = response)

if __name__ == "__main__":
    uvicorn.run(app , host = '0.0.0.0', port = 8888)
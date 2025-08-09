# main.py
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage
from langgraph_app import compiled_graph
import asyncio

app = FastAPI()

@app.get("/")
def health():
    return {"message": "🚀 LangGraph Streaming API running"}

@app.post("/chat")
async def chat(request: Request):
    body = await request.json()
    user_input = body.get("message", "")

    input_data = {"messages": [HumanMessage(content=user_input)]}

    async def stream_response():
        try:
            async for event in compiled_graph.astream_events(input=input_data, version="v2"):
                if event.get("event") == "on_chat_model_stream":
                    chunk = event["data"]["chunk"]
                    # OpenAI returns AIMessageChunk with .content as a string delta
                    text = getattr(chunk, "content", "")
                    if text:
                        # yield the raw delta immediately
                        yield text
                        # tiny delay only for UI smoothness
                        await asyncio.sleep(0.005)
        except Exception as e:
            yield f"\n[ERROR] {str(e)}"

    return StreamingResponse(stream_response(), media_type="text/plain")

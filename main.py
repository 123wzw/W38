from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, RedirectResponse
from pydantic import BaseModel
from contextlib import asynccontextmanager
from database import db
from nl2cypher import nl2cypher
from config import settings
import os


class QuestionRequest(BaseModel):
    question: str


class CypherQueryRequest(BaseModel):
    query: str
    parameters: dict = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    db.close()


app = FastAPI(title="NL2Cypher API", lifespan=lifespan)

static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/")
async def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/health")
async def health_check():
    try:
        db.execute_query("RETURN 1")
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": f"error: {str(e)}"}


@app.post("/ask")
async def ask_question(request: QuestionRequest):
    try:
        cypher_query, method = await nl2cypher.convert(request.question)

        if not cypher_query:
            raise HTTPException(
                status_code=400,
                detail="无法将问题转换为 Cypher 查询，请检查问题或提供更多信息"
            )

        results = db.execute_query(cypher_query)

        subgraph = {"nodes": [], "edges": []}
        try:
            subgraph_query = nl2cypher.build_subgraph_cypher(cypher_query)
            if subgraph_query:
                subgraph = db.get_subgraph(subgraph_query)
        except Exception as e:
            print(f"提取子图数据失败: {e}")

        return {
            "question": request.question,
            "cypher_query": cypher_query,
            "conversion_method": method,
            "results": results,
            "result_count": len(results),
            "subgraph": subgraph
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理请求时出错: {str(e)}")


@app.post("/cypher")
async def execute_cypher(request: CypherQueryRequest):
    try:
        results = db.execute_query(request.query, request.parameters)

        subgraph = {"nodes": [], "edges": []}
        try:
            subgraph = db.get_subgraph(request.query, request.parameters)
        except Exception as e:
            print(f"提取子图数据失败: {e}")

        return {
            "query": request.query,
            "results": results,
            "result_count": len(results),
            "subgraph": subgraph
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"执行 Cypher 查询失败: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)

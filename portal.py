"""Run all labs locally with python portal.py."""
import sys
import random
from threading import Lock
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, StrictInt
from engines import ROOT, DIR
from catalog import PROJECTS, GAMES, validated
import labs
from boards import play

sys.path.insert(0,str(DIR[12]))
try:
    import app as iris
finally:
    sys.path.pop(0)

studio=ROOT/"studio"
app=FastAPI(title="Atlas · AI Studio",lifespan=lambda _:iris.prepare(iris.app))
lock=Lock()
solvers={i:getattr(labs,f"p{i}") for i in PROJECTS if i not in GAMES and i!=12}


class Experiment(BaseModel):
    inputs: dict={}
    token: str | None=None
    move: StrictInt | list[StrictInt] | None=None


@app.get("/api/projects")
def projects():
    return list(PROJECTS.values())


@app.post("/api/run/{i}")
def run(i:int, request:Experiment):
    if i not in solvers and i not in GAMES:
        raise HTTPException(404,"Unknown experiment")
    try:
        args=validated(i,request.inputs)
        # Several course solvers use the global RNG. Isolate their seeded runs.
        with lock:
            if i==31:
                chunk=labs.snake_chunk(request.token) if request.token else solvers[i](*args)
                return JSONResponse(chunk)
            if i in GAMES:
                return play(i,args,request.token,request.move)
            settings=dict(zip(PROJECTS[i]["inputs"],args))
            random.seed(settings.get("seed",42))
            return solvers[i](*args)
    except (ValueError,TypeError,OverflowError) as exc:
        raise HTTPException(422,str(exc)) from exc


@app.get("/")
def index():
    return FileResponse(studio/"index.html")


app.mount("/static",StaticFiles(directory=studio))
app.mount("/lab/12",iris.app)


@app.get("/lab/{i}/")
def lab(i:int):
    if i not in PROJECTS:
        raise HTTPException(404,"Unknown project")
    return index()


# Iris Acres uses absolute /api URLs and relative static assets.
app.mount("/",iris.app)

if __name__=="__main__":
    import uvicorn
    uvicorn.run(app,host="127.0.0.1",port=8800)

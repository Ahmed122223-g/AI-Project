"""Local web interface for the same four-feature classifier as the Python GUI."""
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from knn_engine import compute_distance, predict_flower, run_full_experiments, transform_standardizer


@asynccontextmanager
async def prepare(app: FastAPI):
    app.state.models = {name: run_full_experiments(name) for name in ("Iris", "Wine")}
    yield


app = FastAPI(title="Iris Lab", lifespan=prepare)
Measurement = Annotated[float, Field(gt=0, le=100, allow_inf_nan=False)]


class Query(BaseModel):
    flower: tuple[Measurement, Measurement, Measurement, Measurement]
    k: int = Field(default=5, ge=1, le=114)
    metric: Literal["euclidean", "manhattan"] = "euclidean"
    normalize: bool = True


@app.get("/api/lab")
def lab():
    models = app.state.models
    iris = models["Iris"]
    return {
        "points": iris["X_train"],
        "labels": iris["y_train"],
        "reports": {
            name: {key: value for key, value in model.items()
                   if key not in {"X_train", "X_train_norm", "y_train", "means", "stds"}}
            for name, model in models.items()
        },
    }


@app.post("/api/classify")
def classify(query: Query):
    iris = app.state.models["Iris"]
    result = predict_flower(iris, query.flower, query.k, query.metric, query.normalize)
    point = query.flower
    training = iris["X_train"]
    if query.normalize:
        point = transform_standardizer([point], iris["means"], iris["stds"])[0]
        training = iris["X_train_norm"]
    ids = result["neighbors"]
    votes = [0, 0, 0]
    for i in ids:
        votes[iris["y_train"][i]] += 1
    return {
        **result, "votes": votes, "transformed": point,
        "distances": [compute_distance(point, training[i], query.metric) for i in ids],
    }


app.mount("/", StaticFiles(directory=Path(__file__).parent / "web", html=True), name="web")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8120)

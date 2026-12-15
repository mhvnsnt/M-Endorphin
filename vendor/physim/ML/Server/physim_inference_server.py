#Physics Simulation Environment - A Godot 4 physics sandbox with ragdolls,
#fluid dynamics, and a Blender-like editor interface.
#Copyright (C) 2026 Tricia Almeida
#Copyright (C) 2026 Ricky Dbritto
#Copyright (C) 2026 Steve Miranda
#Copyright (C) 2026 Dhruv Dalvi
#
#This program is free software: you can redistribute it and/or modify
#it under the terms of the GNU General Public License as published by
#the Free Software Foundation, either version 3 of the License, or
#(at your option) any later version.
#
#This program is distributed in the hope that it will be useful,
#but WITHOUT ANY WARRANTY; without even the implied warranty of
#MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#GNU General Public License for more details.
#
#You should have received a copy of the GNU General Public License
#along with this program.  If not, see <https://www.gnu.org/licenses/>.

import numpy as np
import onnxruntime as ort
from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn, os

app = FastAPI()
BASE = os.path.dirname(os.path.abspath(__file__))

s2_sess = ort.InferenceSession(
    os.path.join(BASE, "../Models/sonata2.onnx"),
    providers=["CPUExecutionProvider"]
)
print("[Server] sonata2.onnx loaded.")

class S2Request(BaseModel):
    scene_static : list[float]
    obj_static   : list[float]
    context      : list[float]
    obj_mask     : list[float]

@app.post("/predict_s2")
def predict_s2(req: S2Request):
    feeds = {
        "scene_static": np.array(req.scene_static, dtype=np.float32).reshape(1, 3),
        "obj_static"  : np.array(req.obj_static,   dtype=np.float32).reshape(1, 6, 11),
        "context"     : np.array(req.context,       dtype=np.float32).reshape(1, 10, 6, 27),
        "obj_mask"    : np.array(req.obj_mask,       dtype=np.float32).reshape(1, 6),
    }
    pred = s2_sess.run(["prediction"], feeds)[0]
    return {"prediction": pred.flatten().tolist()}

@app.get("/ping")
def ping():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=7842, log_level="warning")

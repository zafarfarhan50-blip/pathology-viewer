from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os
import uuid

from backend.processor import process_file

app = FastAPI(title="Pathology Slide Viewer")

# ---- Allow viewer to request tiles ----
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- Expose viewer + ALL slide tiles (.dzi + .jpeg) ----
app.mount("/viewer", StaticFiles(directory="viewer"), name="viewer")
app.mount("/slides", StaticFiles(directory="slides"), name="slides")


@app.post("/upload")
async def upload_slide(file: UploadFile = File(...)):
    slide_id = str(uuid.uuid4())

    slide_dir = os.path.join("slides", slide_id)
    os.makedirs(slide_dir, exist_ok=True)

    upload_path = os.path.join(slide_dir, file.filename)

    with open(upload_path, "wb") as f:
        f.write(await file.read())

    try:
        dzi_path = process_file(upload_path, slide_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DeepZoom conversion failed: {e}")

    viewer_url = f"/viewer/index.html?id={slide_id}"

    return {
        "id": slide_id,
        "dzi_path": dzi_path,
        "viewer": viewer_url,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))

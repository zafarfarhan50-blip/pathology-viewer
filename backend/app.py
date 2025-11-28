from fastapi import FastAPI, UploadFile, File
import os, uuid
from processor import process_file

app = FastAPI(title="Pathology Slide Viewer")

@app.post("/upload")
async def upload_slide(file: UploadFile = File(...)):
    slide_id = str(uuid.uuid4())
    save_path = f"slides/{slide_id}/{file.filename}"
    os.makedirs(f"slides/{slide_id}", exist_ok=True)

    # Save upload
    with open(save_path, "wb") as f:
        f.write(await file.read())

    # Convert or extract+convert
    dzi_url = process_file(save_path, slide_id)

    return {
        "slide_id": slide_id,
        "view_url": f"http://localhost:8000/viewer/index.html?id={slide_id}",
        "dzi_file": dzi_url
    }

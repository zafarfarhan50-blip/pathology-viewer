from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
import os, subprocess, zipfile, uuid

app = FastAPI(title="Pathology Slide Viewer")

UPLOAD_DIR = "slides/"
VIEWER_PATH = "viewer/index.html"

os.makedirs(UPLOAD_DIR, exist_ok=True)

# Serve slide tiles + html viewer
app.mount("/slides", StaticFiles(directory="slides"), name="slides")
app.mount("/viewer", StaticFiles(directory="viewer"), name="viewer")


### Upload Slide (.vsi OR .zip)
@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    slide_id = str(uuid.uuid4()).replace("-", "")
    save_path = os.path.join(UPLOAD_DIR, slide_id)

    os.makedirs(save_path, exist_ok=True)
    filepath = save_path + "/" + file.filename

    with open(filepath, "wb") as f:
        f.write(await file.read())


    #### Case 1 → ZIP upload
    if file.filename.lower().endswith(".zip"):
        zipfile.ZipFile(filepath).extractall(save_path)


    #### Case 2 → VSI auto convert using VIPS
    if file.filename.lower().endswith(".vsi"):
        output = save_path + "/slide"
        subprocess.run(["vips", "dzsave", filepath, output, "--tile-size=512", "--suffix=.jpg"])

    return {"slide_id": slide_id, "view_url": f"http://localhost:8000/view/{slide_id}"}



### VIEW PAGE (Opens OpenSeadragon Viewer)
@app.get("/view/{slide_id}")
async def view_slide(slide_id: str):
    html_path = VIEWER_PATH
    return HTMLResponse(open(html_path).read().replace("{{ID}}", slide_id))

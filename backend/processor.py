import zipfile, os, subprocess

SLIDE_ROOT = "slides/"

def process_file(file_path, slide_id):
    slide_folder = os.path.join(SLIDE_ROOT, slide_id)
    os.makedirs(slide_folder, exist_ok=True)

    # If .zip → extract
    if file_path.endswith(".zip"):
        with zipfile.ZipFile(file_path, 'r') as z:
            z.extractall(slide_folder)
        # Find .vsi file inside ZIP
        for f in os.listdir(slide_folder):
            if f.endswith(".vsi"):
                file_path = os.path.join(slide_folder, f)
                break

    # Convert VSI → DeepZoom using VIPS
    output = os.path.join(slide_folder, 'slide')
    subprocess.run(["vips", "dzsave", file_path, output, "--suffix=.jpg", "--tile-size=512"])

    return f"/slides/{slide_id}/slide.dzi"

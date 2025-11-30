import os
import pyvips


def process_file(input_path: str, slide_id: str) -> str:
    """
    Convert a .vsi (or other WSI) into a DeepZoom image using libvips / pyvips.

    Returns a web path like: /slides/<slide_id>/slide.dzi
    """
    out_dir = os.path.join("slides", slide_id)
    os.makedirs(out_dir, exist_ok=True)

    # Load the full-resolution slide – libvips uses OpenSlide under the hood
    image = pyvips.Image.new_from_file(
        input_path,
        page=0,
        access="sequential",
    )

    # Generate DeepZoom tiles.
    # depth='one' still gives you full-res; OpenSeadragon will allow extra zoom.
    image.dzsave(
        os.path.join(out_dir, "slide"),
        suffix=".jpeg",
        tile_size=256,
        overlap=1,
        depth="one",      # full-res pyramid; 'many' would generate more levels but not more magnification
        container="fs",
    )

    # Web path used by the viewer (served via StaticFiles at /slides)
    return f"/slides/{slide_id}/slide.dzi"

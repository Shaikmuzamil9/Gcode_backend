from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import os

from app.gcode.image_to_gcode_engine import convert_image_to_gcode

router = APIRouter()


class ConvertRequest(BaseModel):
    image_path: str  # /uploads/images/xxx.jpg


@router.post("/convert")
def convert(req: ConvertRequest):

    if not req.image_path.startswith("/uploads/"):
        raise HTTPException(status_code=400, detail="Invalid image path")

    # PUBLIC → DISK PATH
    disk_image_path = os.path.join("app", req.image_path.lstrip("/"))

    if not os.path.exists(disk_image_path):
        raise HTTPException(status_code=404, detail="Image not found")

    # Generate gcode (returns DISK PATH)
    gcode_disk_path = convert_image_to_gcode(disk_image_path)
    # Example:
    # C:\xampp\htdocs\GCODE_API_PY\app\uploads\gcodes\abc.gcode

    # 🔥 EXTRACT ONLY /uploads/... PART
    normalized = gcode_disk_path.replace("\\", "/")

    uploads_index = normalized.find("/uploads/")
    if uploads_index == -1:
        raise HTTPException(status_code=500, detail="Invalid gcode path")

    gcode_public_path = normalized[uploads_index:]

    return {
        "status": "success",
        "gcode_path": gcode_public_path,
        "gcode_url": f"http://127.0.0.1:8000{gcode_public_path}"
    }

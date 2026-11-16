"""Resample calibrated images to a pinhole camera."""
import cv2
import numpy as np
from PIL import Image


def prepare_photo(photo, camera, destination):
    scale = 800 / max(camera.width, camera.height)
    width, height = round(camera.width * scale), round(camera.height * scale)
    fx = camera.focal_length_x * width / camera.width
    fy = camera.focal_length_y * height / camera.height
    cx = camera.principal_point_x * width / camera.width
    cy = camera.principal_point_y * height / camera.height
    px, py = np.meshgrid(np.arange(width), np.arange(height))
    rays = np.column_stack(((px.ravel() - cx) / fx,
                           (py.ravel() - cy) / fy,
                           np.ones(width * height)))
    coords = camera.img_from_cam(rays).reshape(height, width, 2).astype(np.float32)
    with Image.open(photo) as loaded:
        rgb = np.asarray(loaded.convert("RGB"))
    assert rgb.shape[:2] == (camera.height, camera.width), (photo, rgb.shape, camera)
    corrected = cv2.remap(rgb, coords, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    Image.fromarray(corrected).save(destination, quality=95)
    return {"w": width, "h": height, "fl_x": fx, "fl_y": fy, "cx": cx, "cy": cy}

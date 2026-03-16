import io
from PIL import Image, ImageFilter, ImageOps
from app.db import storage


class ImageTransform:

    def __init__(self, Image: Image.Image, params: dict):
        self.img = Image
        self.params = params.get("transformations", params)

    def resize(self):
        req = self.params.get("resize")
        if not req: return
        
        w = req.get("max_width")
        h = req.get("max_height")
        
        if w and h:
            self.img.thumbnail((w, h))

        
    def crop(self):
        req = self.params.get("crop")
        if not req: return
        
        l = req.get("left", 0)
        t = req.get("top", 0)
        r = req.get("right", 0)
        b = req.get("bottom", 0)
        
        if r > l and b > t:
            self.img = self.img.crop((l, t, r, b))
        else:

            print(f"Cảnh báo: Tọa độ crop không hợp lệ ({l},{t},{r},{b}). Đã bỏ qua.")

    
    def rotate(self):
        req = self.params.get("rotate")
        
        if not req: 
            return
        position = req.get("position")

        if position is not None:

            self.img = self.img.rotate(position, expand = True)
    
    def flip(self):
        req = self.params.get("flip")
        if not req:
            return
        
        if req.get("side") == "side":
            self.img = self.img.transpose(Image.FLIP_LEFT_RIGHT)
        elif req.get("side") == "up":
            self.img = self.img.transpose(Image.FLIP_TOP_BOTTOM)
    
    def filter(self):
        req = self.params.get("filter")

        if not req:
            return
        
        if req.get("grayscale") == True:
            self.img = ImageOps.grayscale(self.img)

        elif req.get("sepia") == True:
            self.img = self.img.filter(ImageFilter.BLUR)
    
    def watermark(self):
        req = self.params.get("watermark") or self.params.get("Watermark")
        if not req or not req.get("logo_key"):
            return
        
        wm_image_key = str(req.get("logo_key")).strip()
        
        if not wm_image_key:
            print("Warning: empty key")
            return

        raw_wm_bytes = storage.get_cloud_image(wm_image_key)
        
        if not raw_wm_bytes:
            print(f"Warning: can't find {wm_image_key} on cloud")
            return

        try:
            watermark_pil = Image.open(io.BytesIO(raw_wm_bytes))
            watermark = watermark_pil.convert("RGBA")

            x = self.img.width - watermark.width - 10
            y = self.img.height - watermark.height - 10
            self.img.paste(watermark, (x, y), watermark)
            
        except Exception as e:
            print(f"Warning: watermark's format failed or missing - {e}")

    
    def change_format(self): #CHANGE IMAGE FORMAT TO JPEG
        target_format = self.params.get("change_format", "JPEG").upper()

        if target_format == "JPEG" and self.img.mode in ("RGBA", "P"):
            background = Image.new("RGB", self.img.size, (255, 255, 255))

            if self.img.mode == "RGBA":
                background.paste(self.img, mask=self.img.split()[3])
            else:
                background.paste(self.img)

            self.img = background

        output_buffer = io.BytesIO()

        self.img.save(output_buffer, format=target_format, quality=85, optimize=True)

        return output_buffer.getvalue(), target_format #RETURN RAW DATA FOR CLOUD UPLOADING
    
    def process_all(self):
        self.crop()
        self.resize()
        self.rotate()
        self.flip()
        self.filter()
        self.watermark()

        return self.change_format()
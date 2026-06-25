from PIL import Image, ImageDraw, ImageFont
import io
from typing import Tuple, Optional
from app.models.event import CertificateConfig

class CertificateGenerator:
    """Generate certificates using Pillow"""
    
    FONT_FALLBACKS = [
        "arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    
    def __init__(self, template_path: str, config: CertificateConfig):
        self.template = Image.open(template_path)
        self.config = config
    
    def _get_font(self) -> ImageFont.FreeTypeFont:
        """Load font with fallback options"""
        for font_path in self.FONT_FALLBACKS:
            try:
                return ImageFont.truetype(font_path, self.config.font_size)
            except Exception:
                continue
        return ImageFont.load_default()
    
    def generate(self, name: str) -> bytes:
        """Generate certificate and return as PNG bytes"""
        img = self.template.copy()
        draw = ImageDraw.Draw(img)
        
        font = self._get_font()
        
        # Calculate text position (centered)
        try:
            bbox = draw.textbbox((0, 0), name, font=font)
            text_width = bbox[2] - bbox[0]
        except Exception:
            text_width = len(name) * (self.config.font_size // 2)
        
        x = self.config.name_x - text_width // 2
        y = self.config.name_y
        
        # Draw text with optional stroke
        if self.config.stroke_width > 0:
            draw.text(
                (x, y), name, font=font,
                fill=self.config.font_color,
                stroke_width=self.config.stroke_width,
                stroke_fill=self.config.stroke_color
            )
        else:
            draw.text((x, y), name, font=font, fill=self.config.font_color)
        
        # Convert to bytes
        buf = io.BytesIO()
        img.save(buf, format='PNG')
        buf.seek(0)
        return buf.getvalue()

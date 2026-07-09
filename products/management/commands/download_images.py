from django.core.management.base import BaseCommand
from products.models import Product, Category
from io import BytesIO
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont
import requests
import random
import re


def generate_product_image(product_name, cat_name, idx):
    size = (800, 800)
    colors = [
        ('#1a1a2e', '#16213e'), ('#0f3460', '#533483'),
        ('#e94560', '#0f3460'), ('#2d4059', '#ea5455'),
        ('#0b8457', '#0f3460'), ('#3b82f6', '#1e40af'),
        ('#7c3aed', '#4c1d95'), ('#059669', '#065f46'),
        ('#d97706', '#92400e'), ('#dc2626', '#991b1b'),
        ('#db2777', '#9d174d'), ('#2563eb', '#1e3a8a'),
    ]
    bg = random.choice(colors)
    img = Image.new('RGB', size, bg[0])
    draw = ImageDraw.Draw(img)

    for i in range(3):
        x0 = random.randint(-100, 300)
        y0 = random.randint(-100, 300)
        x1 = x0 + random.randint(300, 700)
        y1 = y0 + random.randint(300, 700)
        draw.ellipse([x0, y0, x1, y1], fill=bg[1], outline=None)

    cx, cy = 400, 350
    r = 180
    draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(255,255,255,20), outline=None)
    r2 = 100
    draw.ellipse([cx-r2, cy-r2, cx+r2, cy+r2], fill=(255,255,255,15), outline=None)

    try:
        font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 50)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
        font_tiny = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    except OSError:
        font_large = ImageFont.load_default()
        font_small = font_large
        font_tiny = font_large

    short_name = product_name[:25] if len(product_name) > 25 else product_name
    draw.text((400, 220), cat_name.upper(), fill=(255,255,255,100), anchor='mm', font=font_tiny)
    draw.text((400, 340), short_name, fill='white', anchor='mm', font=font_large)

    draw.rectangle([300, 420, 500, 426], fill=(255,255,255,60))

    parts = product_name.split()[:2]
    initials = ''.join(p[0].upper() for p in parts if p)
    draw.text((400, 520), initials, fill=(255,255,255,180), anchor='mm', font=font_small)

    buf = BytesIO()
    img.save(buf, 'JPEG', quality=90)
    return ContentFile(buf.getvalue(), f'product_{idx}.jpg')


def download_picsum(seed):
    try:
        url = f'https://picsum.photos/seed/{seed}/800/800'
        r = requests.get(url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
        if r.status_code == 200 and len(r.content) > 5000:
            return ContentFile(r.content, f'{seed}.jpg')
    except:
        pass
    return None


class Command(BaseCommand):
    help = 'Download real images (Picsum) or generate high-quality product images'

    def add_arguments(self, parser):
        parser.add_argument('--source', type=str, default='generate', choices=['generate', 'picsum'])

    def handle(self, *args, **options):
        source = options['source']

        for cat in Category.objects.all():
            seed = cat.slug.replace('-', '')
            if source == 'picsum':
                content = download_picsum(f'cat_{seed}')
            if source == 'generate' or not content:
                content = generate_product_image(cat.name, 'Category', seed)
            cat.image.save(f'{cat.slug}.jpg', content, save=True)
            self.stdout.write(f'Category: {cat.name}')

        products = Product.objects.filter(available=True)
        total = products.count()
        for i, product in enumerate(products, 1):
            seed = product.slug.replace('-', '')[:50]
            content = None
            if source == 'picsum':
                content = download_picsum(f'prod_{seed}')
            if source == 'generate' or not content:
                content = generate_product_image(product.name, product.category.name, seed)
            product.image.save(f'{product.slug}.jpg', content, save=True)
            self.stdout.write(f'[{i}/{total}] {product.name}')

        self.stdout.write(self.style.SUCCESS(f'Done! {total} product images ready'))

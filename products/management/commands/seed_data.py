from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from products.models import Category, Product
from accounts.models import Profile
from io import BytesIO
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont
import random
import re
import unicodedata


def generate_image(text, bg_color, shape='circle'):
    size = (800, 800)
    img = Image.new('RGB', size, bg_color)
    draw = ImageDraw.Draw(img)

    if shape == 'circle':
        draw.ellipse([100, 100, 700, 700], fill=(255,255,255,30), outline=None)
        draw.ellipse([200, 200, 600, 600], fill=(255,255,255,20))
    elif shape == 'diamond':
        draw.polygon([(400,50), (750,400), (400,750), (50,400)], fill=(255,255,255,25))
    elif shape == 'rect':
        draw.rectangle([150, 200, 650, 600], fill=(255,255,255,25))
    elif shape == 'triangle':
        draw.polygon([(400,80), (720,650), (80,650)], fill=(255,255,255,20))

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
    except OSError:
        font = ImageFont.load_default()
        font_small = ImageFont.load_default()

    draw.text((400, 350), text, fill='white', anchor='mm', font=font)
    draw.text((400, 450), 'NOVASTORE', fill=(255,255,255,120), anchor='mm', font=font_small)

    buf = BytesIO()
    img.save(buf, 'JPEG', quality=85)
    return ContentFile(buf.getvalue(), f'{text}.jpg')


categories_data = [
    ('Electronics', 'electronics', '#1e3a5f', 'circle'),
    ('Fashion', 'fashion', '#4a1942', 'diamond'),
    ('Home & Living', 'home-living', '#2d4a2d', 'rect'),
    ('Books', 'books', '#5c4033', 'triangle'),
    ('Sports', 'sports', '#1a4a4a', 'circle'),
    ('Beauty', 'beauty', '#5c2e4a', 'diamond'),
]

products_data = {
    'Electronics': [
        ('Sony WH-1000XM5 Wireless Headphones', 'Industry-leading noise cancellation with 30-hour battery life, LDAC support, and premium comfort', 29990, 34990),
        ('Apple AirPods Pro 2nd Gen', 'Active Noise Cancellation, Adaptive Audio, Personalized Spatial Audio, USB-C', 24900, 29900),
        ('Samsung Galaxy Buds3 Pro', 'AI-powered sound, Blade Light, Adaptive ANC, IP57 rating', 19999, 23999),
        ('JBL Flip 6 Bluetooth Speaker', 'Portable waterproof speaker with deep bass, 12hr battery, IP67', 12999, 15999),
        ('Sony SRS-XB100 Portable Speaker', 'Compact portable speaker with clear sound, 16hr battery, built-in mic', 5990, 7990),
        ('Apple MacBook Air M3', '15.3-inch Liquid Retina, M3 chip, 18GB RAM, 512GB SSD, Midnight', 164900, 179900),
        ('Dell XPS 15 Laptop', '15.6-inch OLED UHD+, Intel i7-13700H, 16GB RAM, 512GB SSD', 159990, 189990),
        ('Samsung Galaxy S24 Ultra', '256GB, Titanium Gray, 200MP Camera, S Pen, AI Features', 129999, 144999),
        ('Apple iPhone 16 Pro Max', '256GB, A18 Pro chip, 48MP camera system, Titanium design', 159900, 174900),
        ('OnePlus 12R', '16GB RAM, 256GB Storage, 5500mAh, Snapdragon 8 Gen 2', 45999, 52999),
        ('Apple iPad Air M2', '13-inch Liquid Retina, M2 chip, 128GB, WiFi + Cellular', 79900, 89900),
        ('Samsung Galaxy Tab S9+', '12.4-inch Dynamic AMOLED 2X, Snapdragon 8 Gen 2, 256GB', 89999, 109999),
        ('Logitech MX Master 3S Mouse', 'Wireless ergonomic mouse with quiet clicks, 8000 DPI, USB-C', 6995, 8495),
        ('Keychron Q1 Pro Keyboard', '75% wireless mechanical keyboard, Gateron switches, aluminum body', 15999, 19999),
        ('Samsung 34-Inch UltraWide Monitor', 'WQHD, 165Hz, 1ms, Curved VA panel, HDR10, USB-C', 54999, 64999),
        ('Apple Watch Series 9', '45mm, GPS, Always-On Retina, Blood Oxygen, S9 chip', 42900, 48900),
        ('Samsung Galaxy Watch 6 Classic', '47mm, LTE, Rotating Bezel, Body Composition, ECG', 39999, 47999),
        ('Bose QuietComfort Earbuds II', 'Customizable noise cancellation, Immersive Audio, 6hr battery', 26990, 29990),
        ('Anker 737 Power Bank', 'PowerCore 24K, 140W USB-C, Digital Display, 24000mAh', 8999, 11999),
        ('Rode NT-USB+ Microphone', 'Professional USB condenser mic, built-in DSP, zero-latency monitoring', 15990, 18990),
    ],
    'Fashion': [
        ('Levi\'s 501 Original Jeans', 'Classic straight fit, 100% cotton, button fly, authentic denim', 5999, 7499),
        ('Nike Air Force 1 \'07', 'Classic white leather sneakers with Air-Sole cushioning', 11995, 14995),
        ('Adidas Ultraboost Light', 'Responsive running shoes with adidas PRIMEKNIT+ and BOOST technology', 15999, 19999),
        ('Puma Oversized T-Shirt', 'Relaxed fit cotton tee with bold Puma logo print, streetwear style', 2499, 3999),
        ('Ray-Ban Aviator Classic', 'Gold frame, green gradient lens, 100% UV protection', 12990, 15990),
        ('Tommy Hilfiger Chinos', 'Slim fit stretch chinos with iconic flag embroidery', 4999, 6999),
        ('H&M Wool Blend Coat', 'Double-breasted overcoat with notched lapels, 70% wool blend', 9999, 12999),
        ('Zara Leather Jacket', 'Genuine leather biker jacket with asymmetric zip closure', 15999, 21999),
        ('United Colors of Benetton Sweater', 'Merino wool crew neck sweater, ribbed cuffs and hem', 4499, 5999),
        ('Skechers Go Walk 6', 'Comfortable walking shoes with Ultra Go cushioning and slip-on design', 5999, 7999),
    ],
    'Home & Living': [
        ('IKEA KALLAX Shelf Unit', 'Versatile 4-cube shelving unit, 147x147cm, engineered wood', 7999, 9999),
        ('Philips Hue White Ambiance', 'Smart LED bulb, warm to cool white, voice control, 800lm', 3999, 5499),
        ('Bombay Dyeing Bed Sheet Set', 'Premium 600TC Egyptian cotton king-size bedsheet with 2 pillowcases', 5999, 8499),
        ('Prestige Induction Cooktop', 'Auto cook, 7 preset menus, 1800W, touch control, child lock', 4995, 6495),
        ('Crystal Decanter Set', 'Hand-cut lead crystal whiskey decanter with 6 tumblers', 3999, 5999),
        ('Sleepwell Orthopedic Mattress', 'Memory foam orthopedic mattress, 6-inch queen size, 5yr warranty', 24999, 32999),
        ('Morphy Richards Toaster', '4-slice stainless steel toaster with defrost and reheat function', 4995, 6495),
        ('Home Centre Floor Lamp', 'Modern arc floor lamp with fabric shade, dimmable LED', 8999, 11999),
        ('Pepperfry Bookshelf', 'Engineered wood 5-tier open bookshelf, honey oak finish', 14999, 18999),
        ('Milton Thermosteel Flask', 'Double-wall vacuum insulated, 1L capacity, 24hr hot/cold', 1999, 2799),
    ],
    'Books': [
        ('Atomic Habits by James Clear', 'The #1 New York Times bestseller on building good habits and breaking bad ones', 699, 999),
        ('The Alchemist by Paulo Coelho', 'The magical story of Santiago, an Andalusian shepherd boy on his journey', 499, 799),
        ('Rich Dad Poor Dad by Robert Kiyosaki', 'What the rich teach their kids about money that the poor do not', 599, 899),
        ('Think and Grow Rich by Napoleon Hill', 'The landmark bestseller on success, wealth, and achievement', 399, 699),
        ('1984 by George Orwell', 'The dystopian masterpiece of totalitarianism and surveillance', 399, 599),
        ('The Psychology of Money by Morgan Housel', 'Timeless lessons on wealth, greed, and happiness', 599, 899),
        ('Sapiens by Yuval Noah Harari', 'A brief history of humankind from the Stone Age to the modern day', 799, 1099),
        ('The Great Gatsby by F. Scott Fitzgerald', 'The classic American novel of the Jazz Age and the American Dream', 299, 499),
    ],
    'Sports': [
        ('Nike Dri-FIT Training Tee', 'Moisture-wicking fabric, raglan sleeves, iconic swoosh logo', 2495, 3495),
        ('BSA Hercules MTB', '26-inch mountain bike with 21-speed Shimano gears, front suspension', 15999, 21999),
        ('Cosco Premium Badminton Set', '4-player badminton set with rackets, shuttlecocks, and net', 2999, 3999),
        ('Decathlon Quechua Tent', '2-person waterproof tent with easy setup, 4-season', 7999, 9999),
        ('Speedo Swim Trunks', 'Quick-dry water-repellent swim shorts with mesh lining', 1999, 2999),
        ('Nivia Football', 'Size 5 premium leather match football, FIFA quality pro', 2999, 3999),
        ('BSA Jump Rope', 'Speed jump rope with ball bearings and foam handles', 499, 799),
        ('Fitbit Charge 6', 'Fitness tracker with heart rate, GPS, stress management, Google integration', 14999, 17999),
        ('Wilson Tennis Racket', 'Tour-grade aluminum racket with shock dampener, pre-strung', 4999, 6999),
        ('Yonex Badminton Racket', 'Carbon graphite frame, isometric head for larger sweet spot', 8999, 11999),
    ],
    'Beauty': [
        ('Lakmé Absolute Matte Lipstick', 'Long-lasting 12hr wear, rich pigment, cream finish - 5 shades', 899, 1299),
        ('Maybelline Lash Sensational Mascara', 'Curved brush, volume and curl, washable formula', 699, 999),
        ('The Ordinary Niacinamide Serum', '10% Niacinamide + 1% Zinc, reduces blemishes and pores', 1099, 1499),
        ('Plum Green Tea Face Wash', 'Daily cleanser with green tea, glycolic acid, 150ml', 495, 699),
        ('NYX Professional Makeup Palette', '16-shade eyeshadow palette with matte and shimmer finishes', 2499, 3299),
        ('Mamaearth Vitamin C Face Mask', 'Brightening clay mask with Vitamin C and Turmeric, 100g', 499, 699),
        ('L\'Oréal Professionnel Hair Serum', 'Elvive extraordinary oil serum, 100ml, anti-frizz and shine', 1199, 1599),
        ('Biotique Bio Coconut Oil', 'Pure organic coconut hair oil, 200ml, traditional Ayurvedic formula', 399, 549),
        ('Forest Essentials Face Wash', 'Tea tree and neem facial cleanser, 150ml, anti-acne', 1095, 1495),
        ('MAC Studio Fix Foundation', 'Full coverage liquid foundation, SPF 15, 12hr wear, 30ml', 3499, 4299),
    ],
}


class Command(BaseCommand):
    help = 'Seed database with 50+ products across categories'

    def handle(self, *args, **options):
        Product.objects.all().delete()
        Category.objects.all().delete()
        self.stdout.write('Cleared existing data')

        cat_map = {}
        for name, slug, color, shape in categories_data:
            cat = Category.objects.create(name=name, slug=slug)
            cat.image.save(f'{slug}.jpg', generate_image(name[:2], color, shape))
            cat.save()
            cat_map[name] = cat
            self.stdout.write(f'Created category: {name}')

        cat_colors = {name: color for name, _, color, _ in categories_data}
        cat_shapes = {name: shape for name, _, _, shape in categories_data}

        idx = 0
        for cat_name, products in products_data.items():
            cat = cat_map[cat_name]
            cat_color = cat_colors[cat_name]
            cat_shape = cat_shapes[cat_name]
            for name, desc, price, compare in products:
                slug = name.lower().replace(' ', '-')
                slug = unicodedata.normalize('NFKD', slug).encode('ascii', 'ignore').decode('ascii')
                slug = re.sub(r'[^a-zA-Z0-9_-]', '', slug)[:190]
                product = Product.objects.create(
                    category=cat,
                    name=name,
                    slug=slug,
                    description=desc,
                    price=price,
                    compare_price=compare,
                    stock=random.randint(15, 80),
                    available=True,
                    featured=idx < 8,
                )
                shape_choices = ['circle', 'diamond', 'rect', 'triangle']
                img_color = random.choice(['#1e3a5f', '#4a1942', '#2d4a2d', '#5c4033', '#1a4a4a', '#5c2e4a'])
                product.image.save(
                    f'product_{idx}.jpg',
                    generate_image(name[:3], img_color, random.choice(shape_choices))
                )
                product.save()
                idx += 1
                self.stdout.write(f'  [{cat_name}] {name}')

        self.stdout.write(self.style.SUCCESS(f'Seeded {idx} products across {len(categories_data)} categories!'))

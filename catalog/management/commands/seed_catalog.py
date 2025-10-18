# management/commands/seed_catalog.py
from django.core.management.base import BaseCommand
from catalog.models import Category, Tag, Product, ProductImage, Review
from django.core.files.base import ContentFile
import random
from decimal import Decimal


class Command(BaseCommand):
    help = "Fill database with realistic audio equipment catalog"

    def handle(self, *args, **options):
        self.stdout.write("Creating audio equipment catalog...")

        self.stdout.write("Creating main categories...")
        main_categories_data = [
            ("Receivers and Processors", "Ресиверы и процессоры"),
            ("Amplifiers", "Усилители звука"),
            ("Players", "Проигрыватели и плееры"),
            ("Speakers", "Акустика"),
        ]

        main_categories = {}
        for eng_name, rus_name in main_categories_data:
            category, created = Category.objects.get_or_create(title=eng_name, defaults={"title": eng_name})
            main_categories[eng_name] = category
            self.stdout.write(f"  - {eng_name}")

        self.stdout.write("Creating subcategories...")

        subcategories_data = {
            "Receivers and Processors": ["AV Receivers", "AV Processors", "CD Receivers"],
            "Amplifiers": ["Integrated Stereo Amplifiers", "Stereo Receivers", "Preamplifiers", "Power Amplifiers"],
            "Players": ["Blu-ray Players", "CD Players", "DVD Players"],
            "Speakers": [
                "Floorstanding Speakers",
                "Bookshelf Speakers",
                "Wall-mounted Speakers",
                "Center Channel Speakers",
            ],
        }

        subcategories = {}
        for main_cat_name, subcat_names in subcategories_data.items():
            parent = main_categories[main_cat_name]
            for subcat_name in subcat_names:
                subcategory, created = Category.objects.get_or_create(
                    title=subcat_name, parent=parent, defaults={"title": subcat_name, "parent": parent}
                )
                subcategories[subcat_name] = subcategory
                self.stdout.write(f"  - {subcat_name}")

        self.stdout.write("Creating tags...")
        tags_data = [
            "Hi-Fi",
            "Hi-End",
            "Wireless",
            "Bluetooth",
            "Wi-Fi",
            "Dolby Atmos",
            "DTS:X",
            "4K",
            "8K",
            "HDR",
            "Multi-room",
            "Streaming",
            "Vinyl",
            "Tube",
            "Digital",
            "Analog",
            "Surround",
            "Stereo",
            "Home Theater",
            "Portable",
            "High-Resolution",
            "Network",
            "USB",
            "HDMI",
            "AirPlay",
            "CD",
            "DVD",
            "Blu-ray",
        ]

        tags = {}
        for tag_name in tags_data:
            tag, created = Tag.objects.get_or_create(
                name=tag_name, defaults={"name": tag_name, "priority": random.randint(0, 10)}
            )
            tags[tag_name] = tag
            self.stdout.write(f"  - {tag_name}")

        self.stdout.write("Creating products...")

        products_data = {
            "AV Receivers": [
                {
                    "title": "Denon AVR-X4700H 8K AV Receiver",
                    "description": "9.2-channel 8K Ultra HD AV receiver with HEOS",
                    "full_description": "Advanced 9.2-channel AV receiver with 8K/60Hz and 4K/120Hz pass-through. Supports Dolby Atmos, DTS:X, and IMAX Enhanced.",
                    "price": Decimal("1499.99"),
                    "count": 8,
                    "tags": ["8K", "Dolby Atmos", "DTS:X", "Wi-Fi", "Bluetooth"],
                },
                {
                    "title": "Yamaha RX-A6A 9.2-Channel AV Receiver",
                    "description": "High-performance 9.2-channel AV receiver with MusicCast",
                    "full_description": "Feature-rich 9.2-channel AV receiver with 8K support, Dolby Atmos, and Yamaha's proprietary surround sound technologies.",
                    "price": Decimal("1999.99"),
                    "count": 5,
                    "tags": ["8K", "Dolby Atmos", "Hi-Fi", "Network", "AirPlay"],
                },
            ],
            "AV Processors": [
                {
                    "title": "Marantz AV7706 8K Preamp/Processor",
                    "description": "13.2-channel 8K preamp/processor with HEOS",
                    "full_description": "High-end 13.2-channel 8K preamp/processor with advanced room correction and extensive connectivity options.",
                    "price": Decimal("2499.99"),
                    "count": 3,
                    "tags": ["8K", "Hi-End", "Dolby Atmos", "Multi-room"],
                }
            ],
            "Floorstanding Speakers": [
                {
                    "title": "KEF R7 Floorstanding Speaker",
                    "description": "High-performance floorstanding speaker with Uni-Q driver",
                    "full_description": "Award-winning floorstanding speaker featuring KEF's signature Uni-Q driver array for precise sound staging.",
                    "price": Decimal("2999.99"),
                    "count": 6,
                    "tags": ["Hi-Fi", "Stereo", "High-Resolution"],
                },
                {
                    "title": "Bowers & Wilkins 703 S2 Floorstanding Speaker",
                    "description": "Premium floorstanding speaker with Carbon Dome tweeter",
                    "full_description": "Exceptional floorstanding speakers featuring Continuum cone technology and Carbon Dome tweeters for detailed sound reproduction.",
                    "price": Decimal("3999.99"),
                    "count": 4,
                    "tags": ["Hi-End", "Stereo", "Home Theater"],
                },
            ],
            "Bookshelf Speakers": [
                {
                    "title": "Q Acoustics 3020i Bookshelf Speakers",
                    "description": "Award-winning compact bookshelf speakers",
                    "full_description": "Compact bookshelf speakers delivering exceptional sound quality with detailed highs and rich mids.",
                    "price": Decimal("399.99"),
                    "count": 12,
                    "tags": ["Hi-Fi", "Stereo", "Home Theater"],
                }
            ],
            "CD Players": [
                {
                    "title": "Marantz CD6007 CD Player",
                    "description": "High-quality CD player with DAC and digital inputs",
                    "full_description": "Premium CD player featuring high-resolution audio support and multiple digital inputs for versatile connectivity.",
                    "price": Decimal("799.99"),
                    "count": 7,
                    "tags": ["CD", "Hi-Fi", "Digital", "High-Resolution"],  # ← Теперь тег 'CD' существует
                }
            ],
            "Integrated Stereo Amplifiers": [
                {
                    "title": "Cambridge Audio CXA81 Integrated Amplifier",
                    "description": "High-performance integrated stereo amplifier with DAC",
                    "full_description": "Feature-rich integrated amplifier with built-in DAC, delivering 80W per channel of pure audio performance.",
                    "price": Decimal("1299.99"),
                    "count": 9,
                    "tags": ["Hi-Fi", "Stereo", "Digital", "USB"],
                }
            ],
        }

        for subcat_name, products in products_data.items():
            category = subcategories[subcat_name]
            for product_data in products:
                product, created = Product.objects.get_or_create(
                    title=product_data["title"],
                    defaults={
                        "description": product_data["description"],
                        "full_description": product_data["full_description"],
                        "price": product_data["price"],
                        "count": product_data["count"],
                        "category": category,
                        "free_delivery": random.choice([True, False]),
                        "rating": Decimal(random.uniform(3.5, 5.0)).quantize(Decimal("0.1")),
                        "reviews_count": random.randint(0, 25),
                    },
                )

                for tag_name in product_data["tags"]:
                    if tag_name in tags:
                        product.tags.add(tags[tag_name])
                    else:
                        self.stdout.write(
                            self.style.WARNING(f'  Warning: Tag "{tag_name}" not found for product {product.title}')
                        )

                self.stdout.write(f"  - {product.title}")

        self.stdout.write("Creating reviews...")
        review_authors = ["Alex Johnson", "Maria Garcia", "David Smith", "Sarah Chen", "Mike Brown"]

        for product in Product.objects.all()[:10]:
            for i in range(random.randint(2, 5)):
                Review.objects.create(
                    product=product,
                    author=random.choice(review_authors),
                    email=f"reviewer{i}@example.com",
                    text=f"This {product.title} is absolutely amazing! The sound quality exceeded my expectations.",
                    rate=random.randint(4, 5),
                )

        self.stdout.write(self.style.SUCCESS(f"Successfully created audio equipment catalog!"))

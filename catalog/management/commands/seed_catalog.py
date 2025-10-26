from django.core.management.base import BaseCommand
from catalog.models import Category, Tag, Product, Review, ProductImage, Specification
import random
from decimal import Decimal


class Command(BaseCommand):
    help = "Fill database with realistic audio equipment catalog"

    def handle(self, *args, **options):
        self.stdout.write("Creating audio equipment catalog...")

        self.stdout.write("Creating main categories...")
        main_categories_data = [
            ("Receivers and Processors", "categories/recievers_and_proc.png"),
            ("Amplifiers", "categories/amplifiers.png"),
            ("Players", "categories/players.png"),
            ("Speakers", "categories/speakers.png"),
        ]

        main_categories = {}
        for title, image in main_categories_data:
            category, created = Category.objects.get_or_create(title=title, image=image, defaults={"title": title})
            main_categories[title] = category
            self.stdout.write(f"  - {title}")

        self.stdout.write("Creating subcategories...")

        subcategories_data = {
            "Receivers and Processors": ["AV Receivers", "AV Processors", "CD Receivers"],
            "Amplifiers": ["Integrated Stereo Amplifiers", "Stereo Receivers", "Preamplifiers", "Power Amplifiers"],
            "Players": ["Blu-ray Players", "CD Players", "DVD Players", "Network Players", "Portable Players"],
            "Speakers": [
                "Floorstanding Speakers",
                "Bookshelf Speakers",
                "Wall-mounted Speakers",
                "Center Channel Speakers",
                "Subwoofers",
                "Soundbars",
            ],
        }

        subcategories = {}
        for main_cat_name, subcat_names in subcategories_data.items():
            parent = main_categories[main_cat_name]
            for subcat_name in subcat_names:
                subcategory, created = Category.objects.get_or_create(
                    title=subcat_name,
                    parent=parent,
                    image="categories/more.png",
                    defaults={"title": subcat_name, "parent": parent},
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
            "SACD",
            "Class-A",
            "Class-D",
            "Phono",
            "Wireless",
            "Smart",
            "Voice Control",
            "Alexa",
            "IMAX Enhanced",
            "Dolby Vision",
            "HDR10+",
            "Wireless Surround",
            "Built-in DAC",
            "MM/MC",
            "Balanced",
            "Discrete",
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
                    "price": Decimal("1499.00"),
                    "count": 8,
                    "tags": ["8K", "Dolby Atmos", "DTS:X", "Wi-Fi", "Bluetooth"],
                },
                {
                    "title": "Yamaha RX-A6A 9.2-Channel AV Receiver",
                    "description": "High-performance 9.2-channel AV receiver with MusicCast",
                    "full_description": "Feature-rich 9.2-channel AV receiver with 8K support, Dolby Atmos, and Yamaha's proprietary surround sound technologies.",
                    "price": Decimal("1999.00"),
                    "count": 5,
                    "tags": ["8K", "Dolby Atmos", "Hi-Fi", "Network", "AirPlay"],
                },
                {
                    "title": "Marantz SR8015 11.2 Channel 8K AV Receiver",
                    "description": "Premium 11.2-channel 8K AV receiver with IMAX Enhanced",
                    "full_description": "Flagship 11.2-channel AV receiver with 8K video, IMAX Enhanced, and advanced audio processing for the ultimate home theater experience.",
                    "price": Decimal("3499.00"),
                    "count": 3,
                    "tags": ["8K", "Dolby Atmos", "Hi-End", "IMAX Enhanced"],
                },
                {
                    "title": "Sony STR-DN1080 7.2-Channel AV Receiver",
                    "description": "7.2-channel 4K HDR AV receiver with Dolby Atmos",
                    "full_description": "High-quality 7.2-channel receiver with 4K HDR pass-through, Dolby Atmos, and DTS:X support. Perfect for mid-range home theaters.",
                    "price": Decimal("899.00"),
                    "count": 12,
                    "tags": ["4K", "Dolby Atmos", "HDR", "Bluetooth", "Wi-Fi"],
                },
                {
                    "title": "Onkyo TX-RZ50 9.2-Channel 8K AV Receiver",
                    "description": "9.2-channel 8K Network AV Receiver with Dirac Live",
                    "full_description": "Advanced 9.2-channel receiver featuring Dirac Live room correction, 8K video, and comprehensive streaming capabilities.",
                    "price": Decimal("1699.00"),
                    "count": 6,
                    "tags": ["8K", "Network", "Bluetooth", "Wi-Fi"],
                },
                {
                    "title": "Pioneer VSX-LX505 9.2-Channel 8K AV Receiver",
                    "description": "9.2-channel 8K Network AV Receiver with MCACC",
                    "full_description": "High-performance 9.2-channel receiver with 8K support, MCACC room calibration, and extensive connectivity options.",
                    "price": Decimal("1599.00"),
                    "count": 7,
                    "tags": ["8K", "Network", "Dolby Atmos", "DTS:X"],
                },
                {
                    "title": "Arcam AVR20 7.2.4 Channel AV Receiver",
                    "description": "High-end 7.2.4-channel AV receiver with Class G amplification",
                    "full_description": "Premium AV receiver with Class G amplification, Dirac Live room correction, and support for 7.2.4 channel Dolby Atmos.",
                    "price": Decimal("3999.00"),
                    "count": 2,
                    "tags": ["Hi-End", "Dolby Atmos"],
                },
                {
                    "title": "Anthem MRX 1140 11.2-Channel AV Receiver",
                    "description": "11.2-channel 8K AV Receiver with ARC Genesis",
                    "full_description": "Flagship 11.2-channel receiver with Anthem Room Correction Genesis, 8K video, and massive power output.",
                    "price": Decimal("4499.00"),
                    "count": 2,
                    "tags": ["Hi-End", "8K", "Dolby Atmos"],
                },
                {
                    "title": "Yamaha RX-V6A 7.2-Channel AV Receiver",
                    "description": "7.2-channel 8K AV receiver with MusicCast",
                    "full_description": "Versatile 7.2-channel receiver with 8K video support, MusicCast multi-room audio, and advanced surround sound processing.",
                    "price": Decimal("799.00"),
                    "count": 15,
                    "tags": ["8K", "Wi-Fi", "Bluetooth"],
                },
                {
                    "title": "Denon AVR-S960H 7.2-Channel 8K AV Receiver",
                    "description": "7.2-channel 8K Ultra HD AV Receiver with HEOS",
                    "full_description": "Affordable 7.2-channel 8K receiver with HEOS built-in, Dolby Atmos, and voice control compatibility.",
                    "price": Decimal("699.00"),
                    "count": 18,
                    "tags": ["8K", "Voice Control", "Dolby Atmos"],
                },
            ],
            "AV Processors": [
                {
                    "title": "Marantz AV7706 8K Preamp/Processor",
                    "description": "13.2-channel 8K preamp/processor with HEOS",
                    "full_description": "High-end 13.2-channel 8K preamp/processor with advanced room correction and extensive connectivity options.",
                    "price": Decimal("2499.00"),
                    "count": 3,
                    "tags": ["8K", "Hi-End", "Dolby Atmos", "Multi-room"],
                },
                {
                    "title": "Anthem AVM 70 15.2-Channel 8K Processor",
                    "description": "15.2-channel 8K Audio/Video Processor",
                    "full_description": "Professional-grade 15.2-channel processor with ARC Genesis room correction and extensive connectivity for custom installations.",
                    "price": Decimal("3999.00"),
                    "count": 2,
                    "tags": ["Hi-End", "8K"],
                },
                {
                    "title": "Trinnov Altitude16 16-Channel Processor",
                    "description": "16-channel immersive audio processor",
                    "full_description": "State-of-the-art 16-channel processor with advanced 3D audio optimization and room correction technology.",
                    "price": Decimal("14999.00"),
                    "count": 1,
                    "tags": ["Hi-End"],
                },
                {
                    "title": "Monoprice HTP-1 16-Channel Processor",
                    "description": "16-channel Home Theater Processor with Dirac Live",
                    "full_description": "High-performance 16-channel processor featuring Dirac Live room correction and extensive audio format support.",
                    "price": Decimal("3999.00"),
                    "count": 4,
                    "tags": ["Dolby Atmos", "DTS:X"],
                },
                {
                    "title": "Emotiva MC-1 16-Channel Processor",
                    "description": "16-channel surround sound processor",
                    "full_description": "Feature-packed 16-channel processor with Dirac Live compatibility and extensive connectivity options.",
                    "price": Decimal("1999.00"),
                    "count": 6,
                    "tags": ["Surround", "Network"],
                },
            ],
            "CD Receivers": [
                {
                    "title": "Yamaha CRX-N470D CD Receiver",
                    "description": "Network CD Receiver with Bluetooth and DAB/DAB+",
                    "full_description": "Compact all-in-one system with CD playback, network streaming, and wireless connectivity in one unit.",
                    "price": Decimal("499.00"),
                    "count": 10,
                    "tags": ["CD", "Network", "Bluetooth"],
                },
                {
                    "title": "Denon D-M41DAB Micro System",
                    "description": "CD Receiver with DAB/DAB+ and Bluetooth",
                    "full_description": "Premium micro system with CD playback, digital radio, and wireless streaming capabilities.",
                    "price": Decimal("399.00"),
                    "count": 12,
                    "tags": ["CD", "Bluetooth"],
                },
                {
                    "title": "Teac Reference 301 Series CD Receiver",
                    "description": "High-resolution audio CD receiver",
                    "full_description": "Compact yet powerful CD receiver with high-resolution audio support and premium build quality.",
                    "price": Decimal("599.00"),
                    "count": 8,
                    "tags": ["CD", "High-Resolution", "Hi-Fi", "Digital"],
                },
            ],
            "Integrated Stereo Amplifiers": [
                {
                    "title": "Cambridge Audio CXA81 Integrated Amplifier",
                    "description": "High-performance integrated stereo amplifier with DAC",
                    "full_description": "Feature-rich integrated amplifier with built-in DAC, delivering 80W per channel of pure audio performance.",
                    "price": Decimal("1299.00"),
                    "count": 9,
                    "tags": ["Hi-Fi", "Stereo", "Digital", "USB"],
                },
                {
                    "title": "Rega Elex-R Integrated Amplifier",
                    "description": "British-made integrated amplifier with MM phono stage",
                    "full_description": "Award-winning integrated amplifier featuring discrete circuitry and high-quality MM phono stage for vinyl enthusiasts.",
                    "price": Decimal("1499.00"),
                    "count": 6,
                    "tags": ["Hi-Fi", "Discrete", "Stereo"],
                },
                {
                    "title": "NAD C 368 Hybrid Digital DAC Amplifier",
                    "description": "Hybrid Digital DAC Amplifier with BluOS MDC",
                    "full_description": "Versatile integrated amplifier with modular design construction, allowing for future upgrades and expansions.",
                    "price": Decimal("1149.00"),
                    "count": 8,
                    "tags": [
                        "Hi-Fi",
                    ],
                },
                {
                    "title": "Rotel A14 MKII Integrated Amplifier",
                    "description": "High-current integrated amplifier with DAC",
                    "full_description": "Powerful integrated amplifier with high-current design, built-in DAC, and extensive connectivity options.",
                    "price": Decimal("1499.00"),
                    "count": 5,
                    "tags": ["Hi-Fi", "Stereo", "Network"],
                },
                {
                    "title": "Marantz PM7000N Integrated Amplifier",
                    "description": "Network stereo integrated amplifier with HEOS",
                    "full_description": "Feature-packed integrated amplifier with HEOS built-in, high-resolution audio support, and MM/MC phono stage.",
                    "price": Decimal("999.00"),
                    "count": 11,
                    "tags": ["Network", "MM/MC", "Stereo"],
                },
                {
                    "title": "Yamaha A-S801 Integrated Amplifier",
                    "description": "High-quality integrated amplifier with USB DAC",
                    "full_description": "Robust integrated amplifier with built-in high-resolution USB DAC and pure direct mode for optimal sound quality.",
                    "price": Decimal("899.00"),
                    "count": 13,
                    "tags": [
                        "Stereo",
                    ],
                },
                {
                    "title": "Arcam SA20 Integrated Amplifier",
                    "description": "Class G integrated amplifier with DAC",
                    "full_description": "Advanced integrated amplifier utilizing Class G amplification technology for efficient high-power performance.",
                    "price": Decimal("1999.00"),
                    "count": 4,
                    "tags": ["Hi-End", "Stereo"],
                },
                {
                    "title": "McIntosh MA352 Integrated Amplifier",
                    "description": "Hybrid Integrated Amplifier with tube/transistor design",
                    "full_description": "Luxury hybrid integrated amplifier combining tube preamp section with solid-state power amplification.",
                    "price": Decimal("6500.00"),
                    "count": 2,
                    "tags": ["Hi-End", "Tube"],
                },
                {
                    "title": "Peachtree Audio nova300 Integrated Amplifier",
                    "description": "High-power integrated amplifier with tube buffer",
                    "full_description": "Powerful integrated amplifier featuring tube buffer stage and extensive digital inputs including USB DAC.",
                    "price": Decimal("2199.00"),
                    "count": 3,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "Luxman L-507Z Integrated Amplifier",
                    "description": "Japanese luxury integrated amplifier",
                    "full_description": "Exquisite integrated amplifier from legendary Japanese manufacturer, featuring premium components and construction.",
                    "price": Decimal("7500.00"),
                    "count": 1,
                    "tags": ["Hi-End"],
                },
            ],
            "Stereo Receivers": [
                {
                    "title": "Yamaha R-N803D Stereo Receiver",
                    "description": "Network stereo receiver with MusicCast and YPAO",
                    "full_description": "Versatile stereo receiver with network streaming, room correction, and multi-room audio capabilities.",
                    "price": Decimal("899.00"),
                    "count": 8,
                    "tags": ["Network", "Stereo", "Streaming"],
                },
                {
                    "title": "Denon DRA-800H Stereo Receiver",
                    "description": "2.1-channel network stereo receiver with HEOS",
                    "full_description": "Modern stereo receiver with HEOS built-in, HDMI connectivity, and 2.1-channel output for subwoofer integration.",
                    "price": Decimal("599.00"),
                    "count": 12,
                    "tags": ["HDMI", "Network", "Stereo"],
                },
                {
                    "title": "Onkyo TX-8270 Stereo Receiver",
                    "description": "Network stereo receiver with built-in DAC",
                    "full_description": "High-quality stereo receiver with built-in high-resolution DAC and extensive connectivity options.",
                    "price": Decimal("499.00"),
                    "count": 15,
                    "tags": ["Network", "Stereo"],
                },
            ],
            "Preamplifiers": [
                {
                    "title": "Schiit Freya+ Preamplifier",
                    "description": "Tube/SS hybrid preamplifier with passive mode",
                    "full_description": "Versatile preamplifier offering tube, solid-state, and passive operation modes for different sonic characteristics.",
                    "price": Decimal("899.00"),
                    "count": 7,
                    "tags": ["Tube"],
                },
                {
                    "title": "Parasound P6 Preamplifier",
                    "description": "High-end preamplifier with built-in DAC",
                    "full_description": "Feature-rich preamplifier with high-quality DAC, phono stage, and home theater bypass functionality.",
                    "price": Decimal("1999.00"),
                    "count": 4,
                    "tags": ["Hi-End", "Phono"],
                },
                {
                    "title": "Emotiva XSP-1 Gen2 Preamplifier",
                    "description": "Differential reference stereo preamplifier",
                    "full_description": "High-performance fully differential preamplifier with balanced outputs and extensive input selection.",
                    "price": Decimal("1299.00"),
                    "count": 5,
                    "tags": ["Balanced"],
                },
            ],
            "Power Amplifiers": [
                {
                    "title": "Emotiva XPA-DR2 Power Amplifier",
                    "description": "Differential reference 2-channel power amplifier",
                    "full_description": "High-power 2-channel amplifier utilizing differential reference technology for exceptional sound quality.",
                    "price": Decimal("1499.00"),
                    "count": 6,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "Monoprice Monolith 7x Power Amplifier",
                    "description": "7-channel high-power amplifier",
                    "full_description": "Massive 7-channel power amplifier capable of driving demanding speaker systems with ease.",
                    "price": Decimal("1999.00"),
                    "count": 3,
                    "tags": ["Home Theater"],
                },
                {
                    "title": "Rotel RB-1582 MKII Power Amplifier",
                    "description": "2-channel 200W power amplifier",
                    "full_description": "High-current 2-channel power amplifier with massive power supply and robust construction.",
                    "price": Decimal("1499.00"),
                    "count": 5,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "ATI AT522NC Power Amplifier",
                    "description": "2-channel 200W power amplifier with ATI/NCore",
                    "full_description": "Advanced 2-channel amplifier utilizing Hypex Ncore technology for exceptional efficiency and sound quality.",
                    "price": Decimal("2199.00"),
                    "count": 4,
                    "tags": ["Hi-Fi", "Class-D"],
                },
            ],
            "Blu-ray Players": [
                {
                    "title": "Panasonic DP-UB820 4K Blu-ray Player",
                    "description": "4K Ultra HD Blu-ray player with HDR10+",
                    "full_description": "Premium 4K Blu-ray player featuring HDR10+ support, Dolby Vision, and extensive streaming capabilities.",
                    "price": Decimal("399.00"),
                    "count": 15,
                    "tags": ["4K", "Blu-ray", "HDR10+", "Dolby Vision", "Streaming"],
                },
                {
                    "title": "Sony UBP-X800M2 4K Blu-ray Player",
                    "description": "4K Ultra HD Blu-ray player with Dolby Vision",
                    "full_description": "High-quality 4K Blu-ray player with Dolby Vision support and extensive format compatibility including SACD.",
                    "price": Decimal("349.00"),
                    "count": 18,
                    "tags": ["4K", "Blu-ray", "Dolby Vision", "SACD"],
                },
                {
                    "title": "Oppo UDP-203 4K Blu-ray Player",
                    "description": "Reference 4K Ultra HD Blu-ray player",
                    "full_description": "Legendary reference-quality 4K Blu-ray player known for exceptional build quality and performance.",
                    "price": Decimal("549.00"),
                    "count": 5,
                    "tags": ["4K", "Blu-ray", "Hi-End"],
                },
                {
                    "title": "Reavon UBR-X100 4K Blu-ray Player",
                    "description": "Premium 4K Ultra HD Blu-ray player",
                    "full_description": "High-end 4K Blu-ray player designed as spiritual successor to Oppo players with premium components.",
                    "price": Decimal("899.00"),
                    "count": 3,
                    "tags": ["4K", "Blu-ray", "Hi-End"],
                },
            ],
            "CD Players": [
                {
                    "title": "Marantz CD6007 CD Player",
                    "description": "High-quality CD player with DAC and digital inputs",
                    "full_description": "Premium CD player featuring high-resolution audio support and multiple digital inputs for versatile connectivity.",
                    "price": Decimal("799.00"),
                    "count": 7,
                    "tags": ["CD", "Hi-Fi", "Digital", "High-Resolution"],
                },
                {
                    "title": "Cambridge Audio CXC V2 CD Transport",
                    "description": "Pure CD transport for audiophile systems",
                    "full_description": "Dedicated CD transport designed for use with external DACs, focusing on mechanical stability and precision.",
                    "price": Decimal("499.00"),
                    "count": 9,
                    "tags": ["Digital"],
                },
                {
                    "title": "Teac PD-505T CD Transport",
                    "description": "High-end CD transport with stable mechanism",
                    "full_description": "Premium CD transport featuring VRDS mechanism for superior disc reading accuracy and stability.",
                    "price": Decimal("1499.00"),
                    "count": 4,
                    "tags": ["Hi-End"],
                },
                {
                    "title": "Yamaha CD-S303 CD Player",
                    "description": "CD player with digital outputs",
                    "full_description": "Reliable CD player with digital outputs for connection to external DACs and amplifiers.",
                    "price": Decimal("299.00"),
                    "count": 20,
                    "tags": ["CD", "Hi-Fi"],
                },
            ],
            "DVD Players": [
                {
                    "title": "Sony DVP-SR510H DVD Player",
                    "description": "Basic DVD player with upscaling",
                    "full_description": "Simple and reliable DVD player with HDMI output and upscaling to 1080p.",
                    "price": Decimal("49.00"),
                    "count": 25,
                    "tags": ["DVD", "Hi-Fi"],
                },
                {
                    "title": "Panasonic DVD-S700EP-K DVD Player",
                    "description": "DVD player with SACD playback",
                    "full_description": "Versatile DVD player with added SACD playback capability for audiophile music listening.",
                    "price": Decimal("129.00"),
                    "count": 12,
                    "tags": ["DVD", "SACD"],
                },
            ],
            "Network Players": [
                {
                    "title": "Bluesound Node 2i Wireless Multi-Room Streamer",
                    "description": "High-resolution audio streamer with BluOS",
                    "full_description": "Award-winning network audio player supporting high-resolution streaming and multi-room audio.",
                    "price": Decimal("549.00"),
                    "count": 14,
                    "tags": ["Network", "Streaming", "Multi-room"],
                },
                {
                    "title": "Cambridge Audio CXN V2 Network Player",
                    "description": "Network music player with premium DAC",
                    "full_description": "High-quality network player featuring dual Wolfson DACs and extensive streaming service support.",
                    "price": Decimal("999.00"),
                    "count": 8,
                    "tags": ["Network", "Streaming"],
                },
                {
                    "title": "Auralic Aries G1 Streamer",
                    "description": "High-end wireless streaming transport",
                    "full_description": "Premium network streamer with advanced processing and extensive connectivity options for audiophile systems.",
                    "price": Decimal("1999.00"),
                    "count": 3,
                    "tags": ["Hi-End", "Streaming", "Wireless"],
                },
            ],
            "Portable Players": [
                {
                    "title": "Astell&Kern A&norma SR25 MKII Portable Player",
                    "description": "High-resolution portable audio player",
                    "full_description": "Premium portable music player supporting high-resolution audio formats with long battery life.",
                    "price": Decimal("699.00"),
                    "count": 9,
                    "tags": ["Portable"],
                },
                {
                    "title": "FiiO M11 Plus LTD Portable Player",
                    "description": "High-performance portable music player",
                    "full_description": "Advanced portable audio player with dual AKM DACs and Android-based operating system.",
                    "price": Decimal("799.00"),
                    "count": 7,
                    "tags": ["Portable"],
                },
            ],
            "Floorstanding Speakers": [
                {
                    "title": "KEF R7 Floorstanding Speaker",
                    "description": "High-performance floorstanding speaker with Uni-Q driver",
                    "full_description": "Award-winning floorstanding speaker featuring KEF's signature Uni-Q driver array for precise sound staging.",
                    "price": Decimal("2999.00"),
                    "count": 6,
                    "tags": ["Hi-Fi", "Stereo", "High-Resolution"],
                },
                {
                    "title": "Bowers & Wilkins 703 S2 Floorstanding Speaker",
                    "description": "Premium floorstanding speaker with Carbon Dome tweeter",
                    "full_description": "Exceptional floorstanding speakers featuring Continuum cone technology and Carbon Dome tweeters for detailed sound reproduction.",
                    "price": Decimal("3999.00"),
                    "count": 4,
                    "tags": ["Hi-End", "Stereo", "Home Theater"],
                },
                {
                    "title": "Klipsch RP-8000F II Floorstanding Speaker",
                    "description": "Reference Premiere floorstanding speaker",
                    "full_description": "High-efficiency floorstanding speaker featuring Tractrix horn technology and ceramic aluminum woofers.",
                    "price": Decimal("1299.00"),
                    "count": 12,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "MartinLogan Motion 40i Floorstanding Speaker",
                    "description": "Floorstanding speaker with Folded Motion tweeter",
                    "full_description": "Advanced floorstanding speaker featuring Folded Motion tweeter technology for exceptional high-frequency performance.",
                    "price": Decimal("1999.00"),
                    "count": 7,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "Dynaudio Evoke 50 Floorstanding Speaker",
                    "description": "Premium floorstanding speaker with Cerotar tweeter",
                    "full_description": "Sophisticated floorstanding speaker featuring Dynaudio's proprietary driver technologies and elegant design.",
                    "price": Decimal("3499.00"),
                    "count": 5,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "ELAC Debut Reference DFR52 Floorstanding Speaker",
                    "description": "Floorstanding speaker with JET tweeter",
                    "full_description": "High-performance floorstanding speaker featuring Andrew Jones design and advanced JET tweeter technology.",
                    "price": Decimal("1499.00"),
                    "count": 10,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "Revel Performa3 F206 Floorstanding Speaker",
                    "description": "High-end floorstanding speaker with acoustic lens",
                    "full_description": "Reference-quality floorstanding speaker featuring acoustic lens waveguide for precise sound dispersion.",
                    "price": Decimal("2999.00"),
                    "count": 4,
                    "tags": ["Hi-End"],
                },
                {
                    "title": "Monitor Audio Silver 500 7G Floorstanding Speaker",
                    "description": "Floorstanding speaker with C-CAM dome tweeter",
                    "full_description": "Award-winning floorstanding speaker featuring Monitor Audio's proprietary driver technologies and premium finish options.",
                    "price": Decimal("2199.00"),
                    "count": 8,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "Focal Chora 826 Floorstanding Speaker",
                    "description": "Floorstanding speaker with Slatefiber cone",
                    "full_description": "Innovative floorstanding speaker utilizing Slatefiber cone technology for natural and detailed sound reproduction.",
                    "price": Decimal("1799.00"),
                    "count": 9,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "Sonus Faber Lumina III Floorstanding Speaker",
                    "description": "Italian-designed floorstanding speaker",
                    "full_description": "Elegant floorstanding speaker combining Italian craftsmanship with advanced audio technology.",
                    "price": Decimal("1999.00"),
                    "count": 6,
                    "tags": ["Hi-Fi"],
                },
            ],
            "Bookshelf Speakers": [
                {
                    "title": "Q Acoustics 3020i Bookshelf Speakers",
                    "description": "Award-winning compact bookshelf speakers",
                    "full_description": "Compact bookshelf speakers delivering exceptional sound quality with detailed highs and rich mids.",
                    "price": Decimal("399.00"),
                    "count": 12,
                    "tags": ["Hi-Fi", "Stereo", "Home Theater"],
                },
                {
                    "title": "KEF LS50 Meta Bookshelf Speakers",
                    "description": "Revolutionary bookshelf speakers with Metamaterial",
                    "full_description": "Groundbreaking bookshelf speakers featuring Metamaterial Absorption Technology for ultra-low distortion.",
                    "price": Decimal("1499.00"),
                    "count": 8,
                    "tags": ["Hi-End"],
                },
                {
                    "title": "ELAC Debut 2.0 B6.2 Bookshelf Speakers",
                    "description": "Budget-friendly bookshelf speakers by Andrew Jones",
                    "full_description": "Exceptional value bookshelf speakers designed by renowned engineer Andrew Jones.",
                    "price": Decimal("349.00"),
                    "count": 20,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "Wharfedale Diamond 12.2 Bookshelf Speakers",
                    "description": "Classic bookshelf speakers with updated technology",
                    "full_description": "Latest generation of the legendary Diamond series, featuring improved drivers and crossover design.",
                    "price": Decimal("499.00"),
                    "count": 15,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "Revel Concerta2 M16 Bookshelf Speakers",
                    "description": "High-performance bookshelf speakers",
                    "full_description": "Premium bookshelf speakers offering exceptional performance and build quality from Revel's Concerta2 series.",
                    "price": Decimal("999.00"),
                    "count": 10,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "Bowers & Wilkins 606 S2 Anniversary Edition",
                    "description": "Premium bookshelf speakers with Decoupled Double Dome",
                    "full_description": "Special anniversary edition bookshelf speakers featuring improved Decoupled Double Dome tweeter technology.",
                    "price": Decimal("799.00"),
                    "count": 11,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "Focal Chora 806 Bookshelf Speakers",
                    "description": "Bookshelf speakers with Slatefiber technology",
                    "full_description": "Compact bookshelf speakers utilizing Focal's innovative Slatefiber cone material for natural sound reproduction.",
                    "price": Decimal("999.00"),
                    "count": 9,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "Monitor Audio Bronze 100 Bookshelf Speakers",
                    "description": "Bookshelf speakers with C-CAM gold dome tweeter",
                    "full_description": "Versatile bookshelf speakers featuring Monitor Audio's signature gold dome tweeter and advanced driver technology.",
                    "price": Decimal("699.00"),
                    "count": 13,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "Dali Oberon 3 Bookshelf Speakers",
                    "description": "Bookshelf speakers with hybrid tweeter module",
                    "full_description": "Innovative bookshelf speakers featuring Dali's unique hybrid tweeter module for wide dispersion.",
                    "price": Decimal("599.00"),
                    "count": 14,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "Polk Audio Reserve R200 Bookshelf Speakers",
                    "description": "Bookshelf speakers with Pinnacle ring radiator",
                    "full_description": "High-performance bookshelf speakers featuring Polk's Pinnacle ring radiator tweeter for detailed highs.",
                    "price": Decimal("799.00"),
                    "count": 8,
                    "tags": ["Hi-Fi"],
                },
            ],
            "Wall-mounted Speakers": [
                {
                    "title": "KEF T101 Satellite Speakers",
                    "description": "Ultra-thin satellite speakers for wall mounting",
                    "full_description": "Extremely thin satellite speakers designed for discrete wall mounting without compromising sound quality.",
                    "price": Decimal("299.00"),
                    "count": 16,
                    "tags": ["Discrete"],
                },
                {
                    "title": "Monitor Audio SoundFrame 2 On-wall Speakers",
                    "description": "Picture-frame style on-wall speakers",
                    "full_description": "Elegant on-wall speakers designed to look like picture frames, available with custom artwork inserts.",
                    "price": Decimal("899.00"),
                    "count": 7,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "Sonance MAG6R In-wall Speakers",
                    "description": "High-performance in-wall speakers",
                    "full_description": "Professional-grade in-wall speakers featuring pivoting tweeters for optimal sound direction.",
                    "price": Decimal("399.00"),
                    "count": 12,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "Bowers & Wilkins CWM663 In-wall Speakers",
                    "description": "In-wall speakers with Carbon Dome tweeter",
                    "full_description": "Premium in-wall speakers featuring B&W's signature Carbon Dome tweeter technology.",
                    "price": Decimal("699.00"),
                    "count": 8,
                    "tags": ["Hi-Fi"],
                },
                {
                    "title": "Revel W263 In-wall Speakers",
                    "description": "In-wall speakers with acoustic lens waveguide",
                    "full_description": "High-performance in-wall speakers featuring Revel's acoustic lens technology for precise sound dispersion.",
                    "price": Decimal("599.00"),
                    "count": 9,
                    "tags": ["Hi-Fi"],
                },
            ],
            "Center Channel Speakers": [
                {
                    "title": "KEF R2c Center Channel Speaker",
                    "description": "Center channel speaker with Uni-Q driver array",
                    "full_description": "High-performance center channel speaker featuring KEF's Uni-Q driver array for precise dialogue reproduction.",
                    "price": Decimal("1499.00"),
                    "count": 8,
                    "tags": ["Home Theater", "Hi-Fi"],
                },
                {
                    "title": "SVS Prime Center Speaker",
                    "description": "High-performance center channel speaker",
                    "full_description": "Exceptional center channel speaker delivering clear dialogue and dynamic movie soundtracks.",
                    "price": Decimal("399.00"),
                    "count": 15,
                    "tags": ["Home Theater"],
                },
                {
                    "title": "Monitor Audio Silver C250 7G Center Speaker",
                    "description": "Center channel speaker with C-CAM drivers",
                    "full_description": "Premium center channel speaker featuring Monitor Audio's C-CAM driver technology for clear vocal reproduction.",
                    "price": Decimal("899.00"),
                    "count": 10,
                    "tags": ["Home Theater"],
                },
                {
                    "title": "Klipsch RP-504C II Center Channel Speaker",
                    "description": "Center channel with Tractrix horn technology",
                    "full_description": "High-efficiency center channel speaker featuring Klipsch's signature Tractrix horn technology.",
                    "price": Decimal("799.00"),
                    "count": 11,
                    "tags": ["Home Theater"],
                },
                {
                    "title": "ELAC Uni-Fi 2.0 UC52 Center Channel Speaker",
                    "description": "Center channel with concentric driver design",
                    "full_description": "Advanced center channel speaker featuring concentric driver design for coherent sound dispersion.",
                    "price": Decimal("599.00"),
                    "count": 9,
                    "tags": ["Home Theater"],
                },
            ],
            "Subwoofers": [
                {
                    "title": "SVS SB-1000 Pro Subwoofer",
                    "description": "12-inch sealed subwoofer with DSP control",
                    "full_description": "Compact yet powerful sealed subwoofer featuring advanced DSP control and smartphone app integration.",
                    "price": Decimal("599.00"),
                    "count": 14,
                    "tags": ["Home Theater", "Hi-Fi"],
                },
                {
                    "title": "REL Acoustics T/9x Subwoofer",
                    "description": "10-inch wireless subwoofer with High-Level input",
                    "full_description": "Musical subwoofer featuring REL's signature High-Level input for seamless integration with any system.",
                    "price": Decimal("999.00"),
                    "count": 8,
                    "tags": ["Home Theater", "Hi-Fi"],
                },
                {
                    "title": "Klipsch RP-1200SW Subwoofer",
                    "description": "12-inch ported subwoofer with ceramic aluminum",
                    "full_description": "High-performance ported subwoofer featuring Klipsch's ceramic aluminum woofer and massive amplification.",
                    "price": Decimal("799.00"),
                    "count": 9,
                    "tags": ["Home Theater", "Hi-Fi"],
                },
                {
                    "title": "Rythmik Audio F12SE Subwoofer",
                    "description": "12-inch servo-controlled subwoofer",
                    "full_description": "Advanced subwoofer utilizing direct servo technology for ultra-low distortion and precise bass reproduction.",
                    "price": Decimal("1299.00"),
                    "count": 5,
                    "tags": ["Home Theater", "Hi-Fi"],
                },
                {
                    "title": "HSU Research VTF-3 MK5 HP Subwoofer",
                    "description": "15-inch hybrid subwoofer with tunable ports",
                    "full_description": "Massive 15-inch subwoofer with tunable port configuration for customized bass response.",
                    "price": Decimal("999.00"),
                    "count": 6,
                    "tags": ["Home Theater", "Hi-Fi"],
                },
            ],
            "Soundbars": [
                {
                    "title": "Sonos Arc Soundbar",
                    "description": "Premium smart soundbar with Dolby Atmos",
                    "full_description": "High-end soundbar featuring Dolby Atmos support and Sonos multi-room ecosystem integration.",
                    "price": Decimal("899.00"),
                    "count": 18,
                    "tags": ["Dolby Atmos", "Smart", "Multi-room"],
                },
                {
                    "title": "Samsung HW-Q950A Soundbar",
                    "description": "11.1.4-channel soundbar with wireless subwoofer",
                    "full_description": "Flagship soundbar system with 11.1.4 channel configuration and true Dolby Atmos/DTS:X support.",
                    "price": Decimal("1799.00"),
                    "count": 7,
                    "tags": ["Dolby Atmos", "Wireless"],
                },
                {
                    "title": "Bose Smart Soundbar 900",
                    "description": "Smart soundbar with Dolby Atmos and voice control",
                    "full_description": "Premium soundbar featuring Bose's PhaseGuide technology and built-in voice assistants.",
                    "price": Decimal("849.00"),
                    "count": 12,
                    "tags": ["Dolby Atmos", "Voice Control", "Smart"],
                },
                {
                    "title": "JBL Bar 9.1 Soundbar",
                    "description": "Soundbar with detachable wireless speakers",
                    "full_description": "Innovative soundbar system featuring detachable battery-powered surround speakers for true wireless surround sound.",
                    "price": Decimal("999.00"),
                    "count": 9,
                    "tags": ["Wireless"],
                },
                {
                    "title": "Yamaha YAS-209 Soundbar",
                    "description": "Soundbar with built-in subwoofer and Alexa",
                    "full_description": "Compact soundbar with built-in subwoofer and Alexa voice control built-in.",
                    "price": Decimal("399.00"),
                    "count": 20,
                    "tags": ["Alexa"],
                },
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

        self.stdout.write("Creating product specifications...")

        specifications_data = {
            "AV Receivers": [
                {
                    "product_title": "Denon AVR-X4700H 8K AV Receiver",
                    "specs": [
                        {"name": "Channels", "value": "9.2"},
                        {"name": "Power Output", "value": "125W per channel"},
                        {"name": "HDMI Inputs", "value": "8"},
                        {"name": "HDMI Outputs", "value": "3"},
                        {"name": "Wi-Fi", "value": "Yes"},
                        {"name": "Bluetooth", "value": "Yes"},
                        {"name": "Dolby Atmos", "value": "Yes"},
                        {"name": "DTS:X", "value": "Yes"},
                    ],
                },
                {
                    "product_title": "Yamaha RX-A6A 9.2-Channel AV Receiver",
                    "specs": [
                        {"name": "Channels", "value": "9.2"},
                        {"name": "Power Output", "value": "150W per channel"},
                        {"name": "HDMI Inputs", "value": "7"},
                        {"name": "HDMI Outputs", "value": "3"},
                        {"name": "Wi-Fi", "value": "Yes"},
                        {"name": "Bluetooth", "value": "Yes"},
                        {"name": "MusicCast", "value": "Yes"},
                    ],
                },
            ],
            "Integrated Stereo Amplifiers": [
                {
                    "product_title": "Cambridge Audio CXA81 Integrated Amplifier",
                    "specs": [
                        {"name": "Power Output", "value": "80W per channel"},
                        {"name": "Inputs", "value": "5 analog, 3 digital"},
                        {"name": "DAC", "value": "32-bit/384kHz"},
                        {"name": "Bluetooth", "value": "Optional"},
                        {"name": "Weight", "value": "10.8 kg"},
                    ],
                }
            ],
            "Floorstanding Speakers": [
                {
                    "product_title": "KEF R7 Floorstanding Speaker",
                    "specs": [
                        {"name": "Type", "value": "3-way bass reflex"},
                        {"name": "Driver", "value": "Uni-Q array with MAT"},
                        {"name": "Frequency Response", "value": "35Hz - 50kHz"},
                        {"name": "Sensitivity", "value": "88dB"},
                        {"name": "Impedance", "value": "8Ω"},
                        {"name": "Weight", "value": "31.2 kg each"},
                    ],
                }
            ],
            "Bookshelf Speakers": [
                {
                    "product_title": "KEF LS50 Meta Bookshelf Speakers",
                    "specs": [
                        {"name": "Type", "value": "2-way bass reflex"},
                        {"name": "Driver", "value": "Uni-Q with MAT"},
                        {"name": "Frequency Response", "value": "47Hz - 45kHz"},
                        {"name": "Sensitivity", "value": "85dB"},
                        {"name": "Impedance", "value": "8Ω"},
                        {"name": "Weight", "value": "7.9 kg each"},
                    ],
                }
            ],
        }

        total_specs = 0
        for category_name, products_specs in specifications_data.items():
            for product_spec in products_specs:
                try:
                    product = Product.objects.get(title=product_spec["product_title"])
                    for spec in product_spec["specs"]:
                        Specification.objects.create(product=product, name=spec["name"], value=spec["value"])
                        total_specs += 1
                except Product.DoesNotExist:
                    self.stdout.write(self.style.WARNING(f"  Product not found: {product_spec['product_title']}"))

        self.stdout.write(f"Created {total_specs} product specifications")

        self.stdout.write("Creating product images...")

        product_id_mapping = {}
        for product in Product.objects.all():
            product_id_mapping[product.id] = product.title

        product_images_data = [
            # AV Receivers
            {
                "product_id": 1,
                "images": [
                    "products/denon-avr-x2700-8k-ultra-hd-4.jpg",
                    "products/denon-avr-x2700-8k-ultra-hd-5.jpg",
                    "products/denon-avr-x2700-8k-ultra-hd-6.jpg",
                ],
            },
            {
                "product_id": 2,
                "images": [
                    "products/Yamaha_RX-A6A_9.2-Channel_AV_Receiver-1.jpg",
                    "products/Yamaha_RX-A6A_9.2-Channel_AV_Receiver-2.jpg",
                    "products/Yamaha_RX-A6A_9.2-Channel_AV_Receiver-3.jpg",
                ],
            },
            {
                "product_id": 3,
                "images": [
                    "products/Marantz_SR8015_11.2_Channel_8K_AV_Receiver-1.webp",
                    "products/Marantz_SR8015_11.2_Channel_8K_AV_Receiver-2.webp",
                ],
            },
            {
                "product_id": 4,
                "images": [
                    "products/Sony_STR-DN1080_7.2-Channel_AV_Receiver-1.jpg",
                    "products/Sony_STR-DN1080_7.2-Channel_AV_Receiver-2.jpg",
                ],
            },
            {
                "product_id": 5,
                "images": [
                    "products/Onkyo_TX-RZ50_9.2-Channel_8K_AV_Receiver-1.jpg",
                    "products/Onkyo_TX-RZ50_9.2-Channel_8K_AV_Receiver-2.jpg",
                    "products/Onkyo_TX-RZ50_9.2-Channel_8K_AV_Receiver-3.jpg",
                ],
            },
            {
                "product_id": 6,
                "images": [
                    "products/Pioneer_VSX-LX505_9.2-Channel_8K_AV_Receiver-1.jpg",
                    "products/Pioneer_VSX-LX505_9.2-Channel_8K_AV_Receiver-2.jpg",
                    "products/Pioneer_VSX-LX505_9.2-Channel_8K_AV_Receiver-3.jpg",
                ],
            },
            {
                "product_id": 7,
                "images": [
                    "products/Arcam_AVR20_7.2.4_Channel_AV_Receiver-1.webp",
                    "products/Arcam_AVR20_7.2.4_Channel_AV_Receiver-2.webp",
                    "products/Arcam_AVR20_7.2.4_Channel_AV_Receiver-3.webp",
                ],
            },
            {
                "product_id": 8,
                "images": [
                    "products/Anthem_MRX_1140_11.2-Channel_AV_Receiver-1.jpg",
                    "products/Anthem_MRX_1140_11.2-Channel_AV_Receiver-2.jpg",
                ],
            },
            {
                "product_id": 9,
                "images": [
                    "products/Yamaha_RX-V6A_7.2-Channel_AV_Receiver-1.jpg",
                    "products/Yamaha_RX-V6A_7.2-Channel_AV_Receiver-2.jpg",
                    "products/Yamaha_RX-V6A_7.2-Channel_AV_Receiver-3.jpg",
                ],
            },
            {
                "product_id": 10,
                "images": [
                    "products/Denon_AVR-S960H_7.2-Channel_8K_AV_Receiver-1.webp",
                    "products/Denon_AVR-S960H_7.2-Channel_8K_AV_Receiver-2.webp",
                    "products/Denon_AVR-S960H_7.2-Channel_8K_AV_Receiver-3.jpg",
                ],
            },
            # AV Processors
            {
                "product_id": 11,
                "images": [
                    "products/Marantz_AV7706_8K_PreampProcessor-1.jpg",
                    "products/Marantz_AV7706_8K_PreampProcessor-2.jpg",
                ],
            },
            {
                "product_id": 12,
                "images": [
                    "products/Anthem_AVM_70_15.2-Channel_8K_Processor-1.jpg",
                    "products/Anthem_AVM_70_15.2-Channel_8K_Processor-2.jpg",
                    "products/Anthem_AVM_70_15.2-Channel_8K_Processor-3.jpg",
                ],
            },
            {
                "product_id": 13,
                "images": [
                    "products/Trinnov_Altitude16_16-Channel_Processor-1.jpg",
                    "products/Trinnov_Altitude16_16-Channel_Processor-2.jpg",
                    "products/Trinnov_Altitude16_16-Channel_Processor-3.png",
                ],
            },
            {
                "product_id": 14,
                "images": [
                    "products/Monoprice_HTP-1_16-Channel_Processor-1.jpg",
                    "products/Monoprice_HTP-1_16-Channel_Processor-2.jpg",
                ],
            },
            {
                "product_id": 15,
                "images": [
                    "products/Emotiva_MC-1_16-Channel_Processor-1.jpg",
                    "products/Emotiva_MC-1_16-Channel_Processor-2.jpg",
                ],
            },
            # CD Receivers
            {
                "product_id": 16,
                "images": [
                    "products/Yamaha_CRX-N470D_CD_Receiver-1.jpg",
                    "products/Yamaha_CRX-N470D_CD_Receiver-2.jpg",
                ],
            },
            {
                "product_id": 17,
                "images": [
                    "products/Denon_D-M41DAB_Micro_System-1.webp",
                    "products/Denon_D-M41DAB_Micro_System-2.webp",
                    "products/Denon_D-M41DAB_Micro_System-3.webp",
                ],
            },
            {
                "product_id": 18,
                "images": [
                    "products/Teac_Reference_301_Series_CD_Receiver-1.jpg",
                    "products/Teac_Reference_301_Series_CD_Receiver-2.jpg",
                ],
            },
            # Integrated Amplifiers
            {
                "product_id": 19,
                "images": [
                    "products/Cambridge_Audio_CXA81_Integrated_Amplifier-1.jpg",
                    "products/Cambridge_Audio_CXA81_Integrated_Amplifier-2.jpg",
                ],
            },
            {
                "product_id": 20,
                "images": [
                    "products/Rega_Elex-R_Integrated_Amplifier-1.jpg",
                    "products/Rega_Elex-R_Integrated_Amplifier-2.jpg",
                ],
            },
            {
                "product_id": 21,
                "images": [
                    "products/NAD_C_368_Hybrid_Digital_DAC_Amplifier-1.jpg",
                    "products/NAD_C_368_Hybrid_Digital_DAC_Amplifier-2.jpg",
                ],
            },
            {
                "product_id": 22,
                "images": [
                    "products/Rotel_A14_MKII_Integrated_Amplifier-1.jpg",
                    "products/Rotel_A14_MKII_Integrated_Amplifier-2.jpg",
                    "products/Rotel_A14_MKII_Integrated_Amplifier-3.jpg",
                ],
            },
            {
                "product_id": 23,
                "images": [
                    "products/Marantz_PM7000N_Integrated_Amplifier-1.jpg",
                    "products/Marantz_PM7000N_Integrated_Amplifier-2.jpg",
                ],
            },
            {
                "product_id": 24,
                "images": [
                    "products/Yamaha_A-S801_Integrated_Amplifier-1.webp",
                    "products/Yamaha_A-S801_Integrated_Amplifier-2.webp",
                ],
            },
            {
                "product_id": 25,
                "images": [
                    "products/Arcam_SA20_Integrated_Amplifier-1.jpg",
                    "products/Arcam_SA20_Integrated_Amplifier-2.jpg",
                ],
            },
            {
                "product_id": 26,
                "images": [
                    "products/McIntosh_MA352_Integrated_Amplifier-1.jpg",
                    "products/McIntosh_MA352_Integrated_Amplifier-2.jpg",
                    "products/McIntosh_MA352_Integrated_Amplifier-3.jpg",
                    "products/McIntosh_MA352_Integrated_Amplifier-4.jpg",
                    "products/McIntosh_MA352_Integrated_Amplifier-5.jpg",
                ],
            },
            {
                "product_id": 27,
                "images": [
                    "products/Peachtree_Audio_nova300_Integrated_Amplifier-1.jpg",
                    "products/Peachtree_Audio_nova300_Integrated_Amplifier-2.webp",
                ],
            },
            {
                "product_id": 28,
                "images": [
                    "products/Luxman_L-507Z_Integrated_Amplifier-1.png",
                    "products/Luxman_L-507Z_Integrated_Amplifier-2.jpg",
                    "products/Luxman_L-507Z_Integrated_Amplifier-3.jpg",
                    "products/Luxman_L-507Z_Integrated_Amplifier-4.png",
                    "products/Luxman_L-507Z_Integrated_Amplifier-5.jpg",
                    "products/Luxman_L-507Z_Integrated_Amplifier-6.jpg",
                    "products/Luxman_L-507Z_Integrated_Amplifier-7.jpg",
                ],
            },
            # Stereo Receivers
            {
                "product_id": 29,
                "images": [
                    "products/Yamaha_R-N803D_Stereo_Receiver-1.webp",
                    "products/Yamaha_R-N803D_Stereo_Receiver-2.webp",
                ],
            },
            {
                "product_id": 30,
                "images": [
                    "products/Denon_DRA-800H_Stereo_Receiver-1.webp",
                    "products/Denon_DRA-800H_Stereo_Receiver-2.webp",
                ],
            },
            {"product_id": 31, "images": ["products/Onkyo_TX-8270_Stereo_Receiver-1.jpg"]},
            # Preamplifiers
            {"product_id": 32, "images": ["products/Schiit_Freya_Preamplifier-1.jpg"]},
            {
                "product_id": 33,
                "images": ["products/Parasound_P6_Preamplifier-1.jpg", "products/Parasound_P6_Preamplifier-2.jpg"],
            },
            {
                "product_id": 34,
                "images": [
                    "products/Emotiva_XSP-1_Gen2_Preamplifier.jpg",
                    "products/Emotiva_XSP-1_Gen2_Preamplifier-2.jpeg",
                ],
            },
            # Power Amplifiers
            {
                "product_id": 35,
                "images": [
                    "products/Emotiva_XPA-DR2_Power_Amplifier-1.jpg",
                    "products/Emotiva_XPA-DR2_Power_Amplifier-2.jpg",
                ],
            },
            {
                "product_id": 36,
                "images": [
                    "products/Monoprice_Monolith_7x_Power_Amplifier-1.jpg",
                    "products/Monoprice_Monolith_7x_Power_Amplifier-2.jpg",
                    "products/Monoprice_Monolith_7x_Power_Amplifier-3.jpg",
                ],
            },
            {
                "product_id": 37,
                "images": [
                    "products/Rotel_RB-1582_MKII_Power_Amplifier-1.jpg",
                    "products/Rotel_RB-1582_MKII_Power_Amplifier-2.jpg",
                    "products/Rotel_RB-1582_MKII_Power_Amplifier-3.jpg",
                ],
            },
            {
                "product_id": 38,
                "images": ["products/ATI_AT522NC_Power_Amplifier-1.jpg", "products/ATI_AT522NC_Power_Amplifier-2.jpg"],
            },
            # Blu-ray Players
            {
                "product_id": 39,
                "images": [
                    "products/Panasonic_DP-UB820_4K_Blu-ray_Player-1.jpg",
                    "products/Panasonic_DP-UB820_4K_Blu-ray_Player-2.jpg",
                    "products/Panasonic_DP-UB820_4K_Blu-ray_Player-3.jpg",
                ],
            },
            {
                "product_id": 40,
                "images": [
                    "products/Sony_UBP-X800M2_4K_Blu-ray_Player-1.webp",
                    "products/Sony_UBP-X800M2_4K_Blu-ray_Player-2.webp",
                    "products/Sony_UBP-X800M2_4K_Blu-ray_Player-3.webp",
                ],
            },
            {
                "product_id": 41,
                "images": [
                    "products/Oppo_UDP-203_4K_Blu-ray_Player-1.webp",
                    "products/Oppo_UDP-203_4K_Blu-ray_Player-2.webp",
                    "products/Oppo_UDP-203_4K_Blu-ray_Player-3.webp",
                    "products/Oppo_UDP-203_4K_Blu-ray_Player-4.webp",
                ],
            },
            {
                "product_id": 42,
                "images": [
                    "products/Reavon_UBR-X100_4K_Blu-ray_Player-1.webp",
                    "products/Reavon_UBR-X100_4K_Blu-ray_Player-2.webp",
                ],
            },
            # CD Players
            {
                "product_id": 43,
                "images": ["products/Marantz_CD6007_CD_Player-1.jpg", "products/Marantz_CD6007_CD_Player-2.jpg"],
            },
            {
                "product_id": 44,
                "images": [
                    "products/Cambridge_Audio_CXC_V2_CD_Transport-1.jpg",
                    "products/Cambridge_Audio_CXC_V2_CD_Transport-2.jpg",
                ],
            },
            {
                "product_id": 45,
                "images": [
                    "products/Teac_PD-505T_CD_Transport-1.jpg",
                    "products/Teac_PD-505T_CD_Transport-2.jpg",
                    "products/Teac_PD-505T_CD_Transport-3.jpg",
                ],
            },
            {
                "product_id": 46,
                "images": ["products/Yamaha_CD-S303_CD_Player-1.jpg", "products/Yamaha_CD-S303_CD_Player-2.jpg"],
            },
            # DVD Players
            {
                "product_id": 47,
                "images": ["products/Sony_DVP-SR510H_DVD_Player-1.webp", "products/Sony_DVP-SR510H_DVD_Player-2.webp"],
            },
            {
                "product_id": 48,
                "images": [
                    "products/Panasonic_DVD-S700EP-K_DVD_Player-1.jpg",
                    "products/Panasonic_DVD-S700EP-K_DVD_Player-2.jpg",
                ],
            },
            # Network Players
            {
                "product_id": 49,
                "images": [
                    "products/Bluesound_Node_2i_Wireless_Multi-Room_Streamer-1.webp",
                    "products/Bluesound_Node_2i_Wireless_Multi-Room_Streamer-2.webp",
                ],
            },
            {
                "product_id": 50,
                "images": [
                    "products/Cambridge_Audio_CXN_V2_Network_Player-1.jpg",
                    "products/Cambridge_Audio_CXN_V2_Network_Player-2.jpg",
                ],
            },
            {
                "product_id": 51,
                "images": [
                    "products/Auralic_Aries_G1_Streamer-1.jpg",
                    "products/Auralic_Aries_G1_Streamer-2.jpg",
                    "products/Auralic_Aries_G1_Streamer-3.jpg",
                ],
            },
            # Portable Players
            {"product_id": 52, "images": ["products/AstellKern_Anorma_SR25_MKII_Portable_Player.jpg"]},
            {
                "product_id": 53,
                "images": [
                    "products/FiiO_M11_Plus_LTD_Portable_Player-1.jpg",
                    "products/FiiO_M11_Plus_LTD_Portable_Player-2.jpg",
                ],
            },
            # Floorstanding Speakers
            {
                "product_id": 54,
                "images": [
                    "products/KEF_R7_Floorstanding_Speaker-1.jpg",
                    "products/KEF_R7_Floorstanding_Speaker-2.jpg",
                    "products/KEF_R7_Floorstanding_Speaker-3.jpg",
                    "products/KEF_R7_Floorstanding_Speaker-4.jpg",
                    "products/KEF_R7_Floorstanding_Speaker-5.jpg",
                    "products/KEF_R7_Floorstanding_Speaker-6.jpg",
                    "products/KEF_R7_Floorstanding_Speaker-7.jpg",
                ],
            },
            {"product_id": 55, "images": ["products/Bowers__Wilkins_703_S2_Floorstanding_Speaker-1.jpg"]},
            {
                "product_id": 56,
                "images": [
                    "products/Klipsch_RP-8000F_II_Floorstanding_Speaker-1.jpg",
                    "products/Klipsch_RP-8000F_II_Floorstanding_Speaker-2.jpg",
                    "products/Klipsch_RP-8000F_II_Floorstanding_Speaker-3.jpg",
                ],
            },
            {
                "product_id": 57,
                "images": [
                    "products/MartinLogan_Motion_40i_Floorstanding_Speaker-1.jpg",
                    "products/MartinLogan_Motion_40i_Floorstanding_Speaker-2.jpg",
                    "products/MartinLogan_Motion_40i_Floorstanding_Speaker-3.jpg",
                    "products/MartinLogan_Motion_40i_Floorstanding_Speaker-4.jpg",
                ],
            },
            {
                "product_id": 58,
                "images": [
                    "products/Dynaudio_Evoke_50_Floorstanding_Speaker-1.jpg",
                    "products/Dynaudio_Evoke_50_Floorstanding_Speaker-2.jpg",
                    "products/Dynaudio_Evoke_50_Floorstanding_Speaker-3.jpg",
                    "products/Dynaudio_Evoke_50_Floorstanding_Speaker-4.jpg",
                ],
            },
            {
                "product_id": 59,
                "images": [
                    "products/ELAC_Debut_Reference_DFR52_Floorstanding_Speaker-1.jpg",
                    "products/ELAC_Debut_Reference_DFR52_Floorstanding_Speaker-2.jpg",
                    "products/ELAC_Debut_Reference_DFR52_Floorstanding_Speaker-3.jpg",
                    "products/ELAC_Debut_Reference_DFR52_Floorstanding_Speaker-4.jpg",
                ],
            },
            {
                "product_id": 60,
                "images": [
                    "products/Revel_Performa3_F206_Floorstanding_Speaker-1.jpg",
                    "products/Revel_Performa3_F206_Floorstanding_Speaker-2.jpg",
                    "products/Revel_Performa3_F206_Floorstanding_Speaker-3.jpg",
                ],
            },
            {
                "product_id": 61,
                "images": [
                    "products/Monitor_Audio_Silver_500_7G_Floorstanding_Speaker-1.jpg",
                    "products/Monitor_Audio_Silver_500_7G_Floorstanding_Speaker-2.jpg",
                    "products/Monitor_Audio_Silver_500_7G_Floorstanding_Speaker-3.jpg",
                ],
            },
            {
                "product_id": 62,
                "images": [
                    "products/Focal_Chora_826_Floorstanding_Speaker-1.jpg",
                    "products/Focal_Chora_826_Floorstanding_Speaker-2.jpg",
                    "products/Focal_Chora_826_Floorstanding_Speaker-3.jpg",
                ],
            },
            {
                "product_id": 63,
                "images": [
                    "products/Sonus_Faber_Lumina_III_Floorstanding_Speaker-1.jpg",
                    "products/Sonus_Faber_Lumina_III_Floorstanding_Speaker-2.jpg",
                    "products/Sonus_Faber_Lumina_III_Floorstanding_Speaker-3.jpg",
                ],
            },
            # Bookshelf Speakers
            {"product_id": 64, "images": ["products/Q_Acoustics_3020i_Bookshelf_Speakers-1.jpg"]},
            {
                "product_id": 65,
                "images": [
                    "products/KEF_LS50_Meta_Bookshelf_Speakers-1.jpg",
                    "products/KEF_LS50_Meta_Bookshelf_Speakers-2.jpg",
                ],
            },
            {
                "product_id": 66,
                "images": [
                    "products/ELAC_Debut_2.0_B6.2_Bookshelf_Speakers-1.jpg",
                    "products/ELAC_Debut_2.0_B6.2_Bookshelf_Speakers-2.jpg",
                    "products/ELAC_Debut_2.0_B6.2_Bookshelf_Speakers-3.jpg",
                    "products/ELAC_Debut_2.0_B6.2_Bookshelf_Speakers-4.jpg",
                ],
            },
            {
                "product_id": 67,
                "images": [
                    "products/Wharfedale_Diamond_12.2_Bookshelf_Speakers-1.jpg",
                    "products/Wharfedale_Diamond_12.2_Bookshelf_Speakers-2.jpg",
                    "products/Wharfedale_Diamond_12.2_Bookshelf_Speakers-3.jpg",
                    "products/Wharfedale_Diamond_12.2_Bookshelf_Speakers-4.jpg",
                    "products/Wharfedale_Diamond_12.2_Bookshelf_Speakers-5.jpg",
                ],
            },
            {
                "product_id": 68,
                "images": [
                    "products/Revel_Concerta2_M16_Bookshelf_Speakers-1.jpg",
                    "products/Revel_Concerta2_M16_Bookshelf_Speakers-2.jpg",
                ],
            },
            {
                "product_id": 69,
                "images": [
                    "products/Bowers__Wilkins_606_S2_Anniversary_Edition-1.jpg",
                    "products/Bowers__Wilkins_606_S2_Anniversary_Edition-2.jpg",
                    "products/Bowers__Wilkins_606_S2_Anniversary_Edition-3.jpg",
                    "products/Bowers__Wilkins_606_S2_Anniversary_Edition-4.jpg",
                    "products/Bowers__Wilkins_606_S2_Anniversary_Edition-5.jpg",
                    "products/Bowers__Wilkins_606_S2_Anniversary_Edition-6.jpg",
                ],
            },
            {
                "product_id": 70,
                "images": [
                    "products/Focal_Chora_806_Bookshelf_Speakers-0.jpg",
                    "products/Focal_Chora_806_Bookshelf_Speakers-1.jpg",
                    "products/Focal_Chora_806_Bookshelf_Speakers-2.jpg",
                    "products/Focal_Chora_806_Bookshelf_Speakers-3.jpg",
                ],
            },
            {"product_id": 71, "images": ["products/Monitor_Audio_Bronze_100_Bookshelf_Speakers-1.jpg"]},
            {"product_id": 72, "images": ["products/Dali_Oberon_3_Bookshelf_Speakers-1.jpg"]},
            {"product_id": 73, "images": ["products/Polk_Audio_Reserve_R200_Bookshelf_Speakers-1.jpg"]},
            # Wall-mounted Speakers
            {
                "product_id": 74,
                "images": [
                    "products/KEF_T101_Satellite_Speakers-1.jpg",
                    "products/KEF_T101_Satellite_Speakers-2.jpg",
                    "products/KEF_T101_Satellite_Speakers-3.jpg",
                    "products/KEF_T101_Satellite_Speakers-4.jpg",
                ],
            },
            {
                "product_id": 75,
                "images": [
                    "products/Monitor_Audio_SoundFrame_2_On-wall_Speakers-1.jpg",
                    "products/Monitor_Audio_SoundFrame_2_On-wall_Speakers-2.jpg",
                ],
            },
            {
                "product_id": 76,
                "images": [
                    "products/Sonance_MAG6R_In-wall_Speakers-1.jpg",
                    "products/Sonance_MAG6R_In-wall_Speakers-2.jpg",
                ],
            },
            {
                "product_id": 77,
                "images": [
                    "products/Bowers__Wilkins_CWM663_In-wall_Speakers-1.jpg",
                    "products/Bowers__Wilkins_CWM663_In-wall_Speakers-2.jpg",
                ],
            },
            {
                "product_id": 78,
                "images": [
                    "products/Revel_W263_In-wall_Speakers-1.jpg",
                    "products/Revel_W263_In-wall_Speakers-2.jpg",
                    "products/Revel_W263_In-wall_Speakers-3.jpg",
                ],
            },
            # Center Channel Speakers
            {
                "product_id": 79,
                "images": [
                    "products/KEF_R2c_Center_Channel_Speaker-1.jpg",
                    "products/KEF_R2c_Center_Channel_Speaker-2.jpg",
                ],
            },
            {"product_id": 80, "images": ["products/SVS_Prime_Center_Speaker.jpg"]},
            {"product_id": 81, "images": ["products/Monitor_Audio_Silver_C250_7G_Center_Speaker.jpg"]},
            {
                "product_id": 82,
                "images": [
                    "products/Klipsch_RP-504C_II_Center_Channel_Speaker-1.jpg",
                    "products/Klipsch_RP-504C_II_Center_Channel_Speaker-2.jpg",
                ],
            },
            {
                "product_id": 83,
                "images": [
                    "products/ELAC_Uni-Fi_2.0_UC52_Center_Channel_Speaker-1.jpg",
                    "products/ELAC_Uni-Fi_2.0_UC52_Center_Channel_Speaker-2.jpg",
                    "products/ELAC_Uni-Fi_2.0_UC52_Center_Channel_Speaker-3.jpg",
                ],
            },
            # Subwoofers
            {
                "product_id": 84,
                "images": ["products/SVS_SB-1000_Pro_Subwoofer-1.jpg", "products/SVS_SB-1000_Pro_Subwoofer-2.jpg"],
            },
            {
                "product_id": 85,
                "images": ["products/REL_Acoustics_T9x_Subwoofer-1.jpg", "products/REL_Acoustics_T9x_Subwoofer-2.jpg"],
            },
            {
                "product_id": 86,
                "images": ["products/Klipsch_RP-1200SW_Subwoofer-1.jpg", "products/Klipsch_RP-1200SW_Subwoofer-2.jpg"],
            },
            {"product_id": 87, "images": ["products/Rythmik_Audio_F12SE_Subwoofer.jpg"]},
            {"product_id": 88, "images": ["products/HSU_Research_VTF-3_MK5_HP_Subwoofer.jpeg"]},
            # Soundbars
            {"product_id": 89, "images": ["products/Sonos_Arc_Soundbar.jpg"]},
            {"product_id": 90, "images": ["products/Samsung_HW-Q950A_Soundbar.jpg"]},
            {
                "product_id": 91,
                "images": ["products/Bose_Smart_Soundbar_900-1.jpeg", "products/Bose_Smart_Soundbar_900-2.jpeg"],
            },
            {"product_id": 92, "images": ["products/JBL_Bar_9.1_Soundbar.png"]},
            {"product_id": 93, "images": ["products/Yamaha_YAS-209_Soundbar.jpg"]},
        ]

        total_images = 0
        for image_data in product_images_data:
            product_id = image_data["product_id"]
            if product_id in product_id_mapping:
                product = Product.objects.get(id=product_id)
                for image_path in image_data["images"]:
                    ProductImage.objects.create(product=product, image=image_path, alt=f"Image of {product.title}")
                    total_images += 1
                self.stdout.write(f"  - Added {len(image_data['images'])} images to {product.title}")
            else:
                self.stdout.write(self.style.WARNING(f"  Warning: Product ID {product_id} not found"))

        self.stdout.write(f"Created {total_images} product images")

        self.stdout.write("Creating reviews...")
        review_authors = [
            "Alex Johnson",
            "Maria Garcia",
            "David Smith",
            "Sarah Chen",
            "Mike Brown",
            "Jennifer Wilson",
            "Chris Lee",
            "Amanda Taylor",
            "James Martinez",
            "Lisa Anderson",
        ]

        for product in Product.objects.all():
            for i in range(random.randint(2, 8)):
                Review.objects.create(
                    product=product,
                    author=random.choice(review_authors),
                    email=f"reviewer{random.randint(1, 1000)}@example.com",
                    text=f"This {product.title} is absolutely amazing! The sound quality exceeded my expectations. "
                    + random.choice(
                        [
                            "The build quality is exceptional and it looks beautiful in my setup.",
                            "Setup was straightforward and the performance is outstanding.",
                            "Worth every penny for the audio quality you get.",
                            "Perfect for both music and home theater applications.",
                            "The attention to detail in both design and sound is impressive.",
                        ]
                    ),
                    rate=random.randint(4, 5),
                )

        self.stdout.write(self.style.SUCCESS(f"Successfully created comprehensive audio equipment catalog!"))
        self.stdout.write(self.style.SUCCESS(f"Total products created: {Product.objects.count()}"))
        self.stdout.write(self.style.SUCCESS(f"Total categories: {Category.objects.count()}"))
        self.stdout.write(self.style.SUCCESS(f"Total tags: {Tag.objects.count()}"))
        self.stdout.write(self.style.SUCCESS(f"Total reviews: {Review.objects.count()}"))
        self.stdout.write(self.style.SUCCESS(f"Total specifications: {Specification.objects.count()}"))

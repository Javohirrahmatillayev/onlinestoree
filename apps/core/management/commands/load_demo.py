"""
python manage.py load_demo
Demo kategoriyalar, brendlar va mahsulotlar yaratadi.
"""
import io
import urllib.request
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from apps.products.models import Brand, Category, Product, ProductImage, ProductVariant


PRODUCTS = [
    {
        'brand': 'Gucci',
        'category': 'Sumkalar',
        'name': 'Gucci Marmont Shoulder Bag',
        'slug': 'gucci-marmont-shoulder-bag',
        'description': (
            'GG Marmont kichik yelka sumkasi — yumshoq matelassé charm va '
            'Double G buckle bilan. Klassik dizayn, zamonaviy ruh. '
            'Qo\'l bilan tikib chiqilgan, Italiyada ishlab chiqarilgan.'
        ),
        'price': '1980.00',
        'discount_price': '1590.00',
        'stock': 12,
        'is_featured': True,
        'image_url': 'https://picsum.photos/seed/bag1/800/1000',
        'thumb_url': 'https://picsum.photos/seed/bag1b/800/1000',
        'sizes': [],
        'colors': ['Black', 'White', 'Red'],
    },
    {
        'brand': 'Prada',
        'category': 'Kiyimlar',
        'name': 'Prada Re-Nylon Blouson Jacket',
        'slug': 'prada-re-nylon-blouson-jacket',
        'description': (
            'Re-Nylon blouson — qayta ishlangan neylon materialdan. '
            'Prada\'ning ikonik uchburchak logotipi bilan. '
            'Engil va chidamli, har kuni kiyish uchun ideal.'
        ),
        'price': '2450.00',
        'discount_price': None,
        'stock': 8,
        'is_featured': True,
        'image_url': 'https://picsum.photos/seed/jacket1/800/1000',
        'thumb_url': 'https://picsum.photos/seed/jacket1b/800/1000',
        'sizes': ['XS', 'S', 'M', 'L', 'XL'],
        'colors': ['Black', 'Navy'],
    },
    {
        'brand': 'Bottega Veneta',
        'category': 'Poyabzallar',
        'name': 'Bottega Veneta Stretch Sandals',
        'slug': 'bottega-veneta-stretch-sandals',
        'description': (
            'Bottega Veneta\'ning mashhur Stretch sandaliyasi — '
            'to\'qilgan charm va blok poshnasi bilan. '
            'Zamonaviy va qulay, yozgi collection uchun asosiy element.'
        ),
        'price': '890.00',
        'discount_price': '720.00',
        'stock': 20,
        'is_featured': False,
        'image_url': 'https://picsum.photos/seed/shoe1/800/1000',
        'thumb_url': 'https://picsum.photos/seed/shoe1b/800/1000',
        'sizes': ['36', '37', '38', '39', '40', '41'],
        'colors': ['Camel', 'Black'],
    },
    {
        'brand': 'Balenciaga',
        'category': 'Kiyimlar',
        'name': 'Balenciaga Oversized T-Shirt',
        'slug': 'balenciaga-oversized-tshirt',
        'description': (
            'Balenciaga\'ning ikonik oversized futbolkasi — '
            '100% organik paxta, logotip print bilan. '
            'Street-style va haute couture uyg\'unlikda.'
        ),
        'price': '650.00',
        'discount_price': None,
        'stock': 35,
        'is_featured': True,
        'image_url': 'https://picsum.photos/seed/tshirt1/800/1000',
        'thumb_url': 'https://picsum.photos/seed/tshirt1b/800/1000',
        'sizes': ['XS', 'S', 'M', 'L', 'XL', 'XXL'],
        'colors': ['White', 'Black', 'Grey'],
    },
]


def fetch_image(url, filename):
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            return ContentFile(resp.read(), name=filename)
    except Exception:
        return None


class Command(BaseCommand):
    help = 'Demo mahsulotlar yuklaydi'

    def handle(self, *args, **kwargs):
        self.stdout.write('Demo data yuklanmoqda...')

        # Kategoriyalar
        cat_names = ['Sumkalar', 'Kiyimlar', 'Poyabzallar', 'Aksessuarlar']
        cats = {}
        for name in cat_names:
            obj, created = Category.objects.get_or_create(
                slug=name.lower().replace(' ', '-'),
                defaults={'name': name, 'is_active': True}
            )
            cats[name] = obj
            if created:
                self.stdout.write(f'  + Kategoriya: {name}')

        # Brendlar
        brand_names = ['Gucci', 'Prada', 'Bottega Veneta', 'Balenciaga', 'Saint Laurent']
        brands = {}
        for name in brand_names:
            obj, created = Brand.objects.get_or_create(
                slug=name.lower().replace(' ', '-'),
                defaults={'name': name, 'is_active': True}
            )
            brands[name] = obj
            if created:
                self.stdout.write(f'  + Brend: {name}')

        # Mahsulotlar
        for data in PRODUCTS:
            if Product.objects.filter(slug=data['slug']).exists():
                self.stdout.write(f'  ~ Mavjud: {data["name"]}')
                continue

            product = Product.objects.create(
                brand=brands[data['brand']],
                category=cats[data['category']],
                name=data['name'],
                slug=data['slug'],
                description=data['description'],
                price=data['price'],
                discount_price=data['discount_price'],
                stock=data['stock'],
                is_active=True,
                is_featured=data['is_featured'],
            )

            # Rasmlar
            self.stdout.write(f'  Rasm yuklanmoqda: {data["name"]}...')
            for i, img_url in enumerate([data['image_url'], data['thumb_url']]):
                fname = f'{data["slug"]}-{i+1}.jpg'
                content = fetch_image(img_url, fname)
                if content:
                    img = ProductImage(product=product, is_primary=(i == 0), order=i)
                    img.image.save(fname, content, save=True)

            # Variantlar
            for size in data['sizes']:
                for color in data['colors']:
                    ProductVariant.objects.create(
                        product=product, size=size, color=color, stock=5
                    )
            if not data['sizes'] and data['colors']:
                for color in data['colors']:
                    ProductVariant.objects.create(
                        product=product, color=color, stock=8
                    )

            self.stdout.write(self.style.SUCCESS(f'  OK: {data["name"]}'))

        self.stdout.write(self.style.SUCCESS('\nBarcha demo data muvaffaqiyatli yuklandi!'))
        self.stdout.write('  Admin: python manage.py createsuperuser')
        self.stdout.write('  Server: python manage.py runserver')

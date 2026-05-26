from django.views.generic import TemplateView
from apps.products.models import Product, Category


class HomeView(TemplateView):
    template_name = 'pages/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['featured_products'] = Product.objects.filter(is_active=True, is_featured=True)[:8]
        context['new_arrivals'] = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
        context['categories'] = Category.objects.filter(is_active=True, parent=None)[:6]
        return context


class AboutView(TemplateView):
    template_name = 'pages/about.html'


class ContactView(TemplateView):
    template_name = 'pages/contact.html'


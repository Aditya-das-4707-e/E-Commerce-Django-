from django.shortcuts import render, get_object_or_404
from .models import Category, Product


def home(request):
    featured_products = Product.objects.filter(available=True, featured=True)[:8]
    categories = Category.objects.all()
    new_products = Product.objects.filter(available=True)[:8]
    return render(request, 'products/home.html', {
        'featured_products': featured_products,
        'categories': categories,
        'new_products': new_products,
    })


def product_list(request, category_slug=None):
    category = None
    categories = Category.objects.all()
    products = Product.objects.filter(available=True)
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
    q = request.GET.get('q')
    if q:
        products = products.filter(name__icontains=q) | products.filter(description__icontains=q)
    return render(request, 'products/list.html', {
        'category': category,
        'categories': categories,
        'products': products,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, available=True)
    related_products = Product.objects.filter(category=product.category, available=True).exclude(id=product.id)[:4]
    return render(request, 'products/detail.html', {
        'product': product,
        'related_products': related_products,
    })

from .models import Category

def categories(request):
    """
    Rendre les catégories disponibles dans tous les templates
    """
    return {
        'categories': Category.objects.filter(is_active=True).order_by('order')
    }
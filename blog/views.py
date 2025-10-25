from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from .models import (
    Post, Category, PodcastSeries, PodcastEpisode,
    PodcastChapter, Comment, Reaction, Favorite,
    ReadingHistory, PodcastPlay, NewsletterSubscriber
)
from .points_system import (
    add_points, award_daily_login_points, 
    check_article_read_completion, check_podcast_listen_completion,
    get_user_rank, get_points_progress
)
from users.models import CustomUser

def home(request):
    """Page d'accueil FahamNEWS"""
    
    # Derniers articles publiés (6)
    latest_posts = Post.objects.filter(
        status='published'
    ).select_related('author', 'category').order_by('-published_at')[:6]
    
    # Podcasts populaires (4)
    popular_podcasts = PodcastSeries.objects.filter(
        is_active=True
    ).select_related('podcaster').order_by('-total_plays')[:4]
    
    # Toutes les catégories actives
    categories = Category.objects.filter(is_active=True).order_by('order')
    
    context = {
        'latest_posts': latest_posts,
        'popular_podcasts': popular_podcasts,
        'categories': categories,
    }
    
    return render(request, 'home.html', context)


def article_list(request):
    """Liste de tous les articles"""
    
    posts = Post.objects.filter(
        status='published'
    ).select_related('author', 'category').order_by('-published_at')
    
    # Pagination (12 articles par page)
    paginator = Paginator(posts, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    
    return render(request, 'blog/article_list.html', context)

def articles_list_view(request):
    """Page listant tous les articles"""
    
    # Récupérer le filtre de catégorie depuis l'URL
    category_slug = request.GET.get('category')
    
    # Articles publiés uniquement
    articles = Post.objects.filter(status='published').select_related('author', 'category').order_by('-published_at')
    
    # Filtrer par catégorie si spécifiée
    selected_category = None
    if category_slug:
        try:
            selected_category = Category.objects.get(slug=category_slug, is_active=True)
            articles = articles.filter(category=selected_category)
        except Category.DoesNotExist:
            pass
    
    # Catégories pour le filtre
    categories = Category.objects.filter(is_active=True).order_by('order')
    
    context = {
        'articles': articles,
        'categories': categories,
        'selected_category': selected_category,
    }
    
    return render(request, 'articles_list.html', context)

def article_detail(request, slug):
    """Détail d'un article"""
    
    post = get_object_or_404(
        Post.objects.select_related('author', 'category'),
        slug=slug,
        status='published'
    )
    
    # Incrémenter les vues
    post.increment_views()
    
    # NOUVEAU : Tracker la lecture pour les utilisateurs connectés
    if request.user.is_authenticated:
        reading_history, created = ReadingHistory.objects.get_or_create(
            user=request.user,
            post=post
        )
        
        # On considère que si l'utilisateur arrive sur la page, il commence à lire
        # Le JavaScript mettra à jour la progression
    
    # Articles similaires (même catégorie)
    related_posts = Post.objects.filter(
        category=post.category,
        status='published'
    ).exclude(id=post.id)[:3]
    
    context = {
        'post': post,
        'related_posts': related_posts,
    }
    
    return render(request, 'blog/article_detail.html', context)

def podcast_list(request):
    """Liste des séries podcast"""
    
    series = PodcastSeries.objects.filter(
        is_active=True
    ).select_related('podcaster', 'category').order_by('-created_at')
    
    context = {
        'series_list': series,
    }
    
    return render(request, 'podcasts/podcast_list.html', context)


def podcast_series_detail(request, slug):
    """Détail d'une série podcast"""
    
    series = get_object_or_404(
        PodcastSeries.objects.select_related('podcaster', 'category'),
        slug=slug,
        is_active=True
    )
    
    # Tous les épisodes publiés de cette série
    episodes = PodcastEpisode.objects.filter(
        series=series,
        status='published'
    ).order_by('-episode_number')
    
    context = {
        'series': series,
        'episodes': episodes,
    }
    
    return render(request, 'podcasts/series_detail.html', context)


def podcast_episode_detail(request, slug):
    """Détail d'un épisode podcast"""
    
    episode = get_object_or_404(
        PodcastEpisode.objects.select_related('series', 'series__podcaster'),
        slug=slug,
        status='published'
    )
    
    # Chapitres de l'épisode
    chapters = episode.chapters.all().order_by('order')
    
    context = {
        'episode': episode,
        'chapters': chapters,
    }
    
    return render(request, 'podcasts/episode_detail.html', context)



def search(request):
    """Recherche globale : articles + podcasts"""
    
    query = request.GET.get('q', '').strip()
    
    if query:
        # Recherche dans les articles
        articles = Post.objects.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |
            Q(excerpt__icontains=query) |
            Q(author__username__icontains=query),
            status='published'
        ).select_related('author', 'category').distinct()[:20]
        
        # Recherche dans les séries podcast
        podcast_series = PodcastSeries.objects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(podcaster__username__icontains=query),
            is_active=True
        ).select_related('podcaster').distinct()[:20]
    else:
        articles = Post.objects.none()
        podcast_series = PodcastSeries.objects.none()
    
    context = {
        'query': query,
        'articles': articles,
        'podcast_series': podcast_series,
    }
    
    return render(request, 'search_results.html', context)

@login_required
def toggle_favorite(request, post_id):
    """Ajouter/retirer un article des favoris"""
    
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id, status='published')
        favorite, created = Favorite.objects.get_or_create(
            user=request.user,
            post=post
        )
        
        if not created:
            # Si existe déjà, le supprimer
            favorite.delete()
            return JsonResponse({
                'status': 'removed',
                'message': 'Article retiré des favoris'
            })
        else:
            # NOUVEAU : Attribuer des points
            add_points(
                user=request.user,
                action='favorite',
                description=f'Favori : {post.title}',
                related_obj=post,
                request=request
            )
            return JsonResponse({
                'status': 'added',
                'message': 'Article ajouté aux favoris (+1 point !)'
            })
    
    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

@login_required
def my_favorites(request):
    """Page des favoris de l'utilisateur"""
    
    favorites = Favorite.objects.filter(
        user=request.user
    ).select_related('post', 'post__author', 'post__category').order_by('-created_at')
    
    context = {
        'favorites': favorites,
    }
    
    return render(request, 'favorites.html', context)

def newsletter_subscribe(request):
    """Inscription à la newsletter"""
    
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        
        if email:
            subscriber, created = NewsletterSubscriber.objects.get_or_create(
                email=email
            )
            
            if created:
                messages.success(request, '✅ Merci ! Vous êtes inscrit à notre newsletter.')
            else:
                if subscriber.is_active:
                    messages.info(request, 'ℹ️ Vous êtes déjà inscrit à notre newsletter.')
                else:
                    subscriber.is_active = True
                    subscriber.save()
                    messages.success(request, '✅ Votre abonnement a été réactivé !')
        else:
            messages.error(request, '❌ Veuillez entrer une adresse email valide.')
    
    return redirect(request.META.get('HTTP_REFERER', 'home'))

# ========================================
# PAGES STATIQUES
# ========================================

def about(request):
    """Page À propos"""
    return render(request, 'about.html')

def team(request):
    """Page Équipe"""
    return render(request, 'team.html')

def contact(request):
    """Page Contact"""
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        
        # TODO: Envoyer l'email
        messages.success(request, '✅ Message envoyé ! Nous vous répondrons bientôt.')
        return redirect('contact')
    
    return render(request, 'contact.html')

def become_writer(request):
    """Page candidature rédacteur"""
    return render(request, 'become_writer.html')

def become_podcaster(request):
    """Page candidature podcaster"""
    return render(request, 'become_podcaster.html')

def legal(request):
    """Mentions légales"""
    return render(request, 'legal.html')

def privacy(request):
    """Politique de confidentialité"""
    return render(request, 'privacy.html')

def terms(request):
    """CGU"""
    return render(request, 'terms.html')


# ========================================
# AUTHENTIFICATION
# ========================================

def register_view(request):
    """Inscription d'un nouvel utilisateur"""
    
    if request.user.is_authenticated:
        return redirect('profile')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        # Validation
        errors = []
        
        if CustomUser.objects.filter(username=username).exists():
            errors.append('Ce nom d\'utilisateur existe déjà.')
        
        if CustomUser.objects.filter(email=email).exists():
            errors.append('Cet email est déjà utilisé.')
        
        if password1 != password2:
            errors.append('Les mots de passe ne correspondent pas.')
        
        if len(password1) < 8:
            errors.append('Le mot de passe doit contenir au moins 8 caractères.')
        
        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'registration/register.html')
        
        # Créer l'utilisateur
        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            password=password1
        )
        
        # Bonus de bienvenue : 50 points
        user.points = 50
        user.save()
        
        # Connexion automatique
        login(request, user)
        
        messages.success(request, f'🎉 Bienvenue {username} ! Vous avez reçu 50 points de bienvenue !')
        return redirect('profile')
    
    return render(request, 'registration/register.html')


def login_view(request):
    """Connexion utilisateur"""
    
    if request.user.is_authenticated:
        return redirect('profile')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        remember_me = request.POST.get('remember_me')
        
        # Authentifier
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            
            # Gérer "Se souvenir de moi"
            if not remember_me:
                request.session.set_expiry(0)
            
            # NOUVEAU : Points de connexion quotidienne
            award_daily_login_points(user, request)
            
            messages.success(request, f'Bon retour, {user.username} ! 👋')
            
            # Rediriger vers la page d'origine ou profil
            next_url = request.GET.get('next', 'profile')
            return redirect(next_url)
        else:
            messages.error(request, '❌ Identifiant ou mot de passe incorrect.')
    
    return render(request, 'registration/login.html')


@login_required
def logout_view(request):
    """Déconnexion"""
    logout(request)
    messages.success(request, '👋 Vous êtes déconnecté. À bientôt !')
    return redirect('home')

@login_required
def profile_view(request):
    """Page profil utilisateur"""
    
    # Statistiques
    articles_read = ReadingHistory.objects.filter(user=request.user, completed=True).count()
    podcasts_listened = PodcastPlay.objects.filter(user=request.user, completion_rate__gte=0.8).count()
    comments_count = Comment.objects.filter(author=request.user, is_approved=True).count()
    favorites_count = Favorite.objects.filter(user=request.user).count()
    
    context = {
        'articles_read': articles_read,
        'podcasts_listened': podcasts_listened,
        'comments_count': comments_count,
        'favorites_count': favorites_count,
    }
    
    return render(request, 'registration/profile.html', context)


@login_required
def profile_edit_view(request):
    """Modifier le profil"""
    
    if request.method == 'POST':
        # Récupérer les données
        email = request.POST.get('email')
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        bio = request.POST.get('bio', '')
        website = request.POST.get('website', '')
        twitter = request.POST.get('twitter', '')
        linkedin = request.POST.get('linkedin', '')
        github = request.POST.get('github', '')
        instagram = request.POST.get('instagram', '')
        avatar = request.FILES.get('avatar')
        
        # Mot de passe
        current_password = request.POST.get('current_password', '')
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')
        
        # Validation email
        if not email:
            messages.error(request, '❌ L\'email est obligatoire.')
            return redirect('profile_edit')
        
        # Mettre à jour les informations
        user = request.user
        user.email = email
        user.first_name = first_name
        user.last_name = last_name
        user.bio = bio
        user.website = website
        user.twitter = twitter
        user.linkedin = linkedin
        user.github = github
        user.instagram = instagram
        
        if avatar:
            user.avatar = avatar
        
        # Changer le mot de passe si demandé
        if current_password or new_password or confirm_password:
            # Vérifier que tous les champs sont remplis
            if not all([current_password, new_password, confirm_password]):
                messages.error(request, '❌ Pour changer le mot de passe, remplissez tous les champs.')
                return redirect('profile_edit')
            
            # Vérifier le mot de passe actuel
            if not user.check_password(current_password):
                messages.error(request, '❌ Mot de passe actuel incorrect.')
                return redirect('profile_edit')
            
            # Vérifier que les nouveaux mots de passe correspondent
            if new_password != confirm_password:
                messages.error(request, '❌ Les nouveaux mots de passe ne correspondent pas.')
                return redirect('profile_edit')
            
            # Vérifier la longueur
            if len(new_password) < 8:
                messages.error(request, '❌ Le mot de passe doit contenir au moins 8 caractères.')
                return redirect('profile_edit')
            
            # Changer le mot de passe
            user.set_password(new_password)
            user.save()
            
            # Re-connecter l'utilisateur
            from django.contrib.auth import update_session_auth_hash
            update_session_auth_hash(request, user)
            
            messages.success(request, '✅ Profil et mot de passe mis à jour avec succès !')
        else:
            user.save()
            messages.success(request, '✅ Profil mis à jour avec succès !')
        
        return redirect('profile')
    
    return render(request, 'profile_edit.html')


@login_required
def reading_history_view(request):
    """Historique des points"""
    from .models import PointsHistory
    
    history = PointsHistory.objects.filter(user=request.user)[:50]
    rank = get_user_rank(request.user)
    progress = get_points_progress(request.user)
    
    context = {
        'history': history,
        'rank': rank,
        'progress': progress,
    }
    
    return render(request, 'points_history.html', context)

@login_required
def newsletter_manage_view(request):
    """Gérer la newsletter (Admin uniquement)"""
    
    # Vérifier que l'utilisateur est admin
    if not request.user.is_admin:
        messages.error(request, '❌ Seuls les administrateurs peuvent accéder à cette page.')
        return redirect('profile')
    
    from django.utils import timezone
    from datetime import timedelta
    
    # Statistiques
    subscribers = NewsletterSubscriber.objects.all().order_by('-subscribed_at')
    total_subscribers = subscribers.count()
    active_subscribers = subscribers.filter(is_active=True).count()
    
    # Nouveaux ce mois
    month_ago = timezone.now() - timedelta(days=30)
    new_this_month = subscribers.filter(subscribed_at__gte=month_ago).count()
    
    context = {
        'subscribers': subscribers,
        'total_subscribers': total_subscribers,
        'active_subscribers': active_subscribers,
        'new_this_month': new_this_month,
    }
    
    return render(request, 'newsletter_manage.html', context)

@login_required
def newsletter_toggle(request, subscriber_id):
    """Activer/Désactiver un abonné"""
    
    if not request.user.is_admin:
        messages.error(request, '❌ Accès refusé.')
        return redirect('profile')
    
    subscriber = get_object_or_404(NewsletterSubscriber, id=subscriber_id)
    subscriber.is_active = not subscriber.is_active
    subscriber.save()
    
    status = "activé" if subscriber.is_active else "désactivé"
    messages.success(request, f'✅ Abonné {status}.')
    
    return redirect('newsletter_manage')


@login_required
def newsletter_delete(request, subscriber_id):
    """Supprimer un abonné"""
    
    if not request.user.is_admin:
        messages.error(request, '❌ Accès refusé.')
        return redirect('profile')
    
    if request.method == 'POST':
        subscriber = get_object_or_404(NewsletterSubscriber, id=subscriber_id)
        email = subscriber.email
        subscriber.delete()
        messages.success(request, f'🗑️ Abonné {email} supprimé.')
    
    return redirect('newsletter_manage')


@login_required
def newsletter_send(request):
    """Envoyer un email à tous les abonnés actifs"""
    
    if not request.user.is_admin:
        messages.error(request, '❌ Accès refusé.')
        return redirect('profile')
    
    if request.method == 'POST':
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        if not subject or not message:
            messages.error(request, '❌ Veuillez remplir tous les champs.')
            return redirect('newsletter_manage')
        
        # Récupérer tous les abonnés actifs
        subscribers = NewsletterSubscriber.objects.filter(is_active=True)
        
        # Envoyer l'email (en développement, ça s'affiche dans la console)
        from django.core.mail import send_mail
        from django.conf import settings
        
        emails = [sub.email for sub in subscribers]
        
        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@fahamnews.com',
                recipient_list=emails,
                fail_silently=False,
            )
            messages.success(request, f'✅ Email envoyé à {len(emails)} abonnés !')
        except Exception as e:
            messages.error(request, f'❌ Erreur lors de l\'envoi : {str(e)}')
    
    return redirect('newsletter_manage')


@login_required
def newsletter_export(request):
    """Exporter la liste des abonnés en CSV"""
    
    if not request.user.is_admin:
        messages.error(request, '❌ Accès refusé.')
        return redirect('profile')
    
    import csv
    from django.http import HttpResponse
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="newsletter_subscribers.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Email', 'Date inscription', 'Actif'])
    
    subscribers = NewsletterSubscriber.objects.all()
    for sub in subscribers:
        writer.writerow([
            sub.email,
            sub.subscribed_at.strftime('%Y-%m-%d %H:%M'),
            'Oui' if sub.is_active else 'Non'
        ])
    
    return response

def category_articles(request, slug):
    """Articles d'une catégorie spécifique"""
    
    category = get_object_or_404(Category, slug=slug, is_active=True)
    
    posts = Post.objects.filter(
        category=category,
        status='published'
    ).select_related('author').order_by('-published_at')
    
    # Pagination
    paginator = Paginator(posts, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'category': category,
        'page_obj': page_obj,
    }
    
    return render(request, 'blog/category_articles.html', context)
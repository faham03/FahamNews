from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count, Sum
from django.utils import timezone
from datetime import timedelta

from blog.models import Post, Category, PodcastSeries, PodcastEpisode, Comment
from users.models import CustomUser
from blog.points_system import add_points


# ========================================
# DÉCORATEURS PERSONNALISÉS
# ========================================

def staff_required(view_func):
    """Nécessite que l'utilisateur soit staff (rédacteur, podcaster ou admin)"""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not (request.user.is_redacteur or request.user.is_podcaster or request.user.is_admin):
            messages.error(request, "Vous n'avez pas accès à cette page.")
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_required(view_func):
    """Nécessite que l'utilisateur soit admin"""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_admin:
            messages.error(request, "Seuls les administrateurs peuvent accéder à cette page.")
            return redirect('dashboard:overview')
        return view_func(request, *args, **kwargs)
    return wrapper


# ========================================
# VUE D'ENSEMBLE
# ========================================

@login_required
@staff_required
def dashboard_overview(request):
    """Page d'accueil du dashboard"""
    
    user = request.user
    now = timezone.now()
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)
    
    # Statistiques selon le rôle
    stats = {}
    
    if user.is_admin:
        # Admin voit tout
        stats['articles_count'] = Post.objects.filter(status='published').count()
        stats['articles_published_this_month'] = Post.objects.filter(
            status='published',
            published_at__gte=month_ago
        ).count()
        stats['podcasts_count'] = PodcastEpisode.objects.filter(status='published').count()
        stats['podcasts_this_month'] = PodcastEpisode.objects.filter(
            status='published',
            published_at__gte=month_ago
        ).count()
        stats['total_views'] = Post.objects.aggregate(total=Sum('views'))['total'] or 0
        stats['views_this_week'] = Post.objects.filter(
            created_at__gte=week_ago
        ).aggregate(total=Sum('views'))['total'] or 0
        
        # Articles récents
        recent_articles = Post.objects.select_related('author', 'category').order_by('-created_at')[:10]
        
    elif user.is_redacteur:
        # Rédacteur voit ses propres stats
        stats['articles_count'] = Post.objects.filter(author=user, status='published').count()
        stats['articles_published_this_month'] = Post.objects.filter(
            author=user,
            status='published',
            published_at__gte=month_ago
        ).count()
        stats['total_views'] = Post.objects.filter(author=user).aggregate(total=Sum('views'))['total'] or 0
        stats['views_this_week'] = Post.objects.filter(
            author=user,
            created_at__gte=week_ago
        ).aggregate(total=Sum('views'))['total'] or 0
        
        # Ses articles récents
        recent_articles = Post.objects.filter(author=user).select_related('category').order_by('-created_at')[:10]
        
    elif user.is_podcaster:
        # Podcaster voit ses propres stats
        user_series = PodcastSeries.objects.filter(host=user)
        stats['podcasts_count'] = PodcastEpisode.objects.filter(
            series__in=user_series,
            status='published'
        ).count()
        stats['podcasts_this_month'] = PodcastEpisode.objects.filter(
            series__in=user_series,
            status='published',
            published_at__gte=month_ago
        ).count()
        stats['total_views'] = PodcastEpisode.objects.filter(
            series__in=user_series
        ).aggregate(total=Sum('plays'))['total'] or 0
        stats['views_this_week'] = 0
        
        recent_articles = []
    else:
        # Membre normal (ne devrait pas arriver ici)
        stats = {
            'articles_count': 0,
            'articles_published_this_month': 0,
            'total_views': 0,
            'views_this_week': 0
        }
        recent_articles = []
    
    # Points gagnés cette semaine
    from blog.models import PointsHistory
    stats['points_this_week'] = PointsHistory.objects.filter(
        user=user,
        created_at__gte=week_ago
    ).aggregate(total=Sum('points'))['total'] or 0
    
    context = {
        'stats': stats,
        'recent_articles': recent_articles,
    }
    
    return render(request, 'dashboard/overview.html', context)


# ========================================
# GESTION DES ARTICLES
# ========================================

@login_required
@staff_required
def articles_list(request):
    """Liste des articles de l'utilisateur"""
    
    user = request.user
    
    # Filtres
    status_filter = request.GET.get('status', '')
    category_filter = request.GET.get('category', '')
    search = request.GET.get('search', '')
    
    # Base query
    if user.is_admin:
        articles = Post.objects.all()
    else:
        articles = Post.objects.filter(author=user)
    
    # Appliquer les filtres
    if status_filter:
        articles = articles.filter(status=status_filter)
    if category_filter:
        articles = articles.filter(category__slug=category_filter)
    if search:
        articles = articles.filter(
            Q(title__icontains=search) | Q(content__icontains=search)
        )
    
    articles = articles.select_related('author', 'category').order_by('-created_at')
    
    # Statistiques
    stats = {
        'total': articles.count(),
        'published': articles.filter(status='published').count(),
        'draft': articles.filter(status='draft').count(),
        'pending': articles.filter(status='pending').count(),
    }
    
    # Catégories pour le filtre
    categories = Category.objects.filter(is_active=True)
    
    context = {
        'articles': articles,
        'stats': stats,
        'categories': categories,
        'current_status': status_filter,
        'current_category': category_filter,
        'search_query': search,
    }
    
    return render(request, 'dashboard/articles/list.html', context)


@login_required
@staff_required
def article_create(request):
    """Créer un nouvel article"""
    
    if request.method == 'POST':
        # Récupérer les données du formulaire
        title = request.POST.get('title')
        category_id = request.POST.get('category')
        content = request.POST.get('content')
        excerpt = request.POST.get('excerpt')
        featured_image = request.FILES.get('featured_image')
        status = request.POST.get('status', 'draft')
        is_featured = request.POST.get('is_featured') == 'on'
        
        # Validation
        if not title or not category_id or not content:
            messages.error(request, "❌ Veuillez remplir tous les champs obligatoires.")
            return redirect('dashboard:article_create')
        
        try:
            category = Category.objects.get(id=category_id)
            
            # Créer l'article (SANS tags)
            article = Post.objects.create(
                title=title,
                author=request.user,
                category=category,
                content=content,
                excerpt=excerpt or content[:200],
                featured_image=featured_image,
                status=status,
                is_featured=is_featured
            )
            
            # Si publié, définir la date de publication
            if status == 'published':
                article.published_at = timezone.now()
                article.save()
            
            messages.success(request, f"✅ Article '{title}' créé avec succès !")
            return redirect('dashboard:article_edit', article_id=article.id)
            
        except Category.DoesNotExist:
            messages.error(request, "❌ Catégorie invalide.")
            return redirect('dashboard:article_create')
        except Exception as e:
            messages.error(request, f"❌ Erreur lors de la création : {str(e)}")
            return redirect('dashboard:article_create')
    
    # GET request
    categories = Category.objects.filter(is_active=True).order_by('order')
    
    context = {
        'categories': categories,
    }
    
    return render(request, 'dashboard/articles/create.html', context)

@login_required
@staff_required
def article_edit(request, article_id):
    """Modifier un article"""
    
    # Récupérer l'article
    if request.user.is_admin:
        article = get_object_or_404(Post, id=article_id)
    else:
        article = get_object_or_404(Post, id=article_id, author=request.user)
    
    if request.method == 'POST':
        # Récupérer les données
        title = request.POST.get('title')
        category_id = request.POST.get('category')
        content = request.POST.get('content')
        excerpt = request.POST.get('excerpt')
        featured_image = request.FILES.get('featured_image')
        status = request.POST.get('status')
        is_featured = request.POST.get('is_featured') == 'on'
        
        # Validation
        if not title or not category_id or not content:
            messages.error(request, "❌ Veuillez remplir tous les champs obligatoires.")
            return redirect('dashboard:article_edit', article_id=article_id)
        
        try:
            category = Category.objects.get(id=category_id)
            
            # Mettre à jour (SANS tags)
            article.title = title
            article.category = category
            article.content = content
            article.excerpt = excerpt or content[:200]
            article.status = status
            article.is_featured = is_featured
            
            if featured_image:
                article.featured_image = featured_image
            
            # Si passage en publié
            if status == 'published' and not article.published_at:
                article.published_at = timezone.now()
            
            article.save()
            
            messages.success(request, f"✅ Article '{title}' mis à jour avec succès !")
            return redirect('dashboard:article_edit', article_id=article_id)
            
        except Category.DoesNotExist:
            messages.error(request, "❌ Catégorie invalide.")
            return redirect('dashboard:article_edit', article_id=article_id)
        except Exception as e:
            messages.error(request, f"❌ Erreur : {str(e)}")
            return redirect('dashboard:article_edit', article_id=article_id)
    
    # GET request
    categories = Category.objects.filter(is_active=True).order_by('order')
    
    context = {
        'article': article,
        'categories': categories,
    }
    
    return render(request, 'dashboard/articles/edit.html', context)@login_required
@staff_required
def article_edit(request, article_id):
    """Modifier un article"""
    
    # Récupérer l'article
    if request.user.is_admin:
        article = get_object_or_404(Post, id=article_id)
    else:
        article = get_object_or_404(Post, id=article_id, author=request.user)
    
    if request.method == 'POST':
        # Récupérer les données
        title = request.POST.get('title')
        category_id = request.POST.get('category')
        content = request.POST.get('content')
        excerpt = request.POST.get('excerpt')
        featured_image = request.FILES.get('featured_image')
        status = request.POST.get('status')
        is_featured = request.POST.get('is_featured') == 'on'
        
        # Validation
        if not title or not category_id or not content:
            messages.error(request, "❌ Veuillez remplir tous les champs obligatoires.")
            return redirect('dashboard:article_edit', article_id=article_id)
        
        try:
            category = Category.objects.get(id=category_id)
            
            # Mettre à jour (SANS tags)
            article.title = title
            article.category = category
            article.content = content
            article.excerpt = excerpt or content[:200]
            article.status = status
            article.is_featured = is_featured
            
            if featured_image:
                article.featured_image = featured_image
            
            # Si passage en publié
            if status == 'published' and not article.published_at:
                article.published_at = timezone.now()
            
            article.save()
            
            messages.success(request, f"✅ Article '{title}' mis à jour avec succès !")
            return redirect('dashboard:article_edit', article_id=article_id)
            
        except Category.DoesNotExist:
            messages.error(request, "❌ Catégorie invalide.")
            return redirect('dashboard:article_edit', article_id=article_id)
        except Exception as e:
            messages.error(request, f"❌ Erreur : {str(e)}")
            return redirect('dashboard:article_edit', article_id=article_id)
    
    # GET request
    categories = Category.objects.filter(is_active=True).order_by('order')
    
    context = {
        'article': article,
        'categories': categories,
    }
    
    return render(request, 'dashboard/articles/edit.html', context)@login_required
@staff_required
def article_edit(request, article_id):
    """Modifier un article"""
    
    # Récupérer l'article
    if request.user.is_admin:
        article = get_object_or_404(Post, id=article_id)
    else:
        article = get_object_or_404(Post, id=article_id, author=request.user)
    
    if request.method == 'POST':
        # Récupérer les données
        title = request.POST.get('title')
        category_id = request.POST.get('category')
        content = request.POST.get('content')
        excerpt = request.POST.get('excerpt')
        featured_image = request.FILES.get('featured_image')
        status = request.POST.get('status')
        is_featured = request.POST.get('is_featured') == 'on'
        
        # Validation
        if not title or not category_id or not content:
            messages.error(request, "❌ Veuillez remplir tous les champs obligatoires.")
            return redirect('dashboard:article_edit', article_id=article_id)
        
        try:
            category = Category.objects.get(id=category_id)
            
            # Mettre à jour (SANS tags)
            article.title = title
            article.category = category
            article.content = content
            article.excerpt = excerpt or content[:200]
            article.status = status
            article.is_featured = is_featured
            
            if featured_image:
                article.featured_image = featured_image
            
            # Si passage en publié
            if status == 'published' and not article.published_at:
                article.published_at = timezone.now()
            
            article.save()
            
            messages.success(request, f"✅ Article '{title}' mis à jour avec succès !")
            return redirect('dashboard:article_edit', article_id=article_id)
            
        except Category.DoesNotExist:
            messages.error(request, "❌ Catégorie invalide.")
            return redirect('dashboard:article_edit', article_id=article_id)
        except Exception as e:
            messages.error(request, f"❌ Erreur : {str(e)}")
            return redirect('dashboard:article_edit', article_id=article_id)
    
    # GET request
    categories = Category.objects.filter(is_active=True).order_by('order')
    
    context = {
        'article': article,
        'categories': categories,
    }
    
    return render(request, 'dashboard/articles/edit.html', context)


@login_required
@staff_required
def article_delete(request, article_id):
    """Supprimer un article"""
    
    if request.user.is_admin:
        article = get_object_or_404(Post, id=article_id)
    else:
        article = get_object_or_404(Post, id=article_id, author=request.user)
    
    if request.method == 'POST':
        title = article.title
        article.delete()
        messages.success(request, f"🗑️ Article '{title}' supprimé.")
        return redirect('dashboard:articles_list')
    
    return redirect('dashboard:articles_list')


# ========================================
# GESTION DES PODCASTS
# ========================================

@login_required
@staff_required
def podcasts_list(request):
    """Liste des podcasts"""
    
    user = request.user
    
    if user.is_admin:
        episodes = PodcastEpisode.objects.all()
    else:
        # Séries de l'utilisateur
        user_series = PodcastSeries.objects.filter(host=user)
        episodes = PodcastEpisode.objects.filter(series__in=user_series)
    
    episodes = episodes.select_related('series').order_by('-published_at')
    
    context = {
        'episodes': episodes,
    }
    
    return render(request, 'dashboard/podcasts/list.html', context)


@login_required
@staff_required
def podcast_create(request):
    """Créer un nouvel épisode de podcast"""
    
    # Séries de l'utilisateur
    if request.user.is_admin:
        series = PodcastSeries.objects.all()
    else:
        series = PodcastSeries.objects.filter(host=request.user)
    
    if request.method == 'POST':
        # Récupérer les données
        series_id = request.POST.get('series')
        title = request.POST.get('title')
        episode_number = request.POST.get('episode_number')
        season_number = request.POST.get('season_number', 1)
        status = request.POST.get('status', 'draft')
        description = request.POST.get('description')
        show_notes = request.POST.get('show_notes', '')
        keywords = request.POST.get('keywords', '')
        meta_title = request.POST.get('meta_title', '')
        meta_description = request.POST.get('meta_description', '')
        video_external_url = request.POST.get('video_external_url', '')
        
        # Fichiers
        audio_file = request.FILES.get('audio_file')
        video_file = request.FILES.get('video_file')
        thumbnail = request.FILES.get('thumbnail')
        
        # Validation
        if not series_id or not title or not episode_number or not description or not audio_file:
            messages.error(request, "❌ Veuillez remplir tous les champs obligatoires et uploader un fichier audio.")
            return redirect('dashboard:podcast_create')
        
        try:
            podcast_series = PodcastSeries.objects.get(id=series_id)
            
            # Vérifier que l'utilisateur a le droit de créer dans cette série
            if not request.user.is_admin and podcast_series.host != request.user:
                messages.error(request, "❌ Vous n'avez pas les droits sur cette série.")
                return redirect('dashboard:podcast_create')
            
            # Créer l'épisode
            episode = PodcastEpisode.objects.create(
                series=podcast_series,
                title=title,
                episode_number=int(episode_number),
                season_number=int(season_number),
                status=status,
                description=description,
                show_notes=show_notes,
                keywords=keywords,
                meta_title=meta_title or title,
                meta_description=meta_description or description[:160],
                audio_file=audio_file,
                video_file=video_file,
                video_external_url=video_external_url,
                thumbnail=thumbnail
            )
            
            # Si publié, définir la date
            if status == 'published':
                episode.published_at = timezone.now()
                episode.save()
            
            messages.success(request, f"✅ Épisode '{title}' créé avec succès !")
            return redirect('dashboard:podcast_edit', podcast_id=episode.id)
            
        except PodcastSeries.DoesNotExist:
            messages.error(request, "❌ Série invalide.")
            return redirect('dashboard:podcast_create')
        except Exception as e:
            messages.error(request, f"❌ Erreur lors de la création : {str(e)}")
            return redirect('dashboard:podcast_create')
    
    # GET request
    context = {
        'series': series,
    }
    
    return render(request, 'dashboard/podcasts/create.html', context)

@login_required
@staff_required
def podcast_series_create(request):
    """Créer une nouvelle série de podcast"""
    
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        category = request.POST.get('category', '')
        language = request.POST.get('language', 'fr')
        is_active = request.POST.get('is_active') == 'on'
        cover_image = request.FILES.get('cover_image')
        
        if not name or not description:
            messages.error(request, "❌ Veuillez remplir tous les champs obligatoires.")
            return redirect('dashboard:podcast_series_create')
        
        try:
            series = PodcastSeries.objects.create(
                name=name,
                description=description,
                host=request.user,
                category=category,
                language=language,
                is_active=is_active,
                cover_image=cover_image
            )
            
            messages.success(request, f"✅ Série '{name}' créée avec succès !")
            return redirect('dashboard:podcast_create')
            
        except Exception as e:
            messages.error(request, f"❌ Erreur lors de la création : {str(e)}")
            return redirect('dashboard:podcast_series_create')
    
    return render(request, 'dashboard/podcasts/series_create.html')

@login_required
@staff_required
def podcast_edit(request, podcast_id):
    """Modifier un podcast"""
    
    # Récupérer l'épisode
    if request.user.is_admin:
        episode = get_object_or_404(PodcastEpisode, id=podcast_id)
    else:
        episode = get_object_or_404(
            PodcastEpisode, 
            id=podcast_id, 
            series__host=request.user
        )
    
    if request.method == 'POST':
        title = request.POST.get('title')
        episode_number = request.POST.get('episode_number')
        season_number = request.POST.get('season_number')
        status = request.POST.get('status')
        description = request.POST.get('description')
        show_notes = request.POST.get('show_notes', '')
        keywords = request.POST.get('keywords', '')
        
        audio_file = request.FILES.get('audio_file')
        thumbnail = request.FILES.get('thumbnail')
        
        if not title or not episode_number or not description:
            messages.error(request, "❌ Veuillez remplir tous les champs obligatoires.")
            return redirect('dashboard:podcast_edit', podcast_id=podcast_id)
        
        try:
            episode.title = title
            episode.episode_number = int(episode_number)
            episode.season_number = int(season_number) if season_number else 1
            episode.status = status
            episode.description = description
            episode.show_notes = show_notes
            episode.keywords = keywords
            
            if audio_file:
                episode.audio_file = audio_file
            
            if thumbnail:
                episode.thumbnail = thumbnail
            
            if status == 'published' and not episode.published_at:
                episode.published_at = timezone.now()
            
            episode.save()
            
            messages.success(request, f"✅ Épisode '{title}' mis à jour !")
            return redirect('dashboard:podcast_edit', podcast_id=podcast_id)
            
        except Exception as e:
            messages.error(request, f"❌ Erreur : {str(e)}")
    
    context = {
        'episode': episode,
    }
    
    return render(request, 'dashboard/podcasts/edit.html', context)

@login_required
@staff_required
def podcast_delete(request, podcast_id):
    """Supprimer un podcast"""
    
    # Récupérer l'épisode
    if request.user.is_admin:
        episode = get_object_or_404(PodcastEpisode, id=podcast_id)
    else:
        episode = get_object_or_404(
            PodcastEpisode, 
            id=podcast_id, 
            series__host=request.user
        )
    
    if request.method == 'POST':
        title = episode.title
        series_name = episode.series.name
        
        # Supprimer les fichiers associés si nécessaire
        try:
            if episode.audio_file:
                episode.audio_file.delete(save=False)
            if episode.video_file:
                episode.video_file.delete(save=False)
            if episode.thumbnail:
                episode.thumbnail.delete(save=False)
        except Exception as e:
            # Si erreur lors de la suppression des fichiers, on continue quand même
            print(f"Erreur lors de la suppression des fichiers: {e}")
        
        # Supprimer l'épisode
        episode.delete()
        
        messages.success(request, f"🗑️ Épisode '{title}' de la série '{series_name}' supprimé avec succès.")
        return redirect('dashboard:podcasts_list')
    
    # Si pas POST, rediriger vers la liste
    messages.warning(request, "⚠️ Utilisez le bouton de suppression pour confirmer.")
    return redirect('dashboard:podcasts_list')

# ========================================
# GESTION DES UTILISATEURS (ADMIN ONLY)
# ========================================

@login_required
@admin_required
def users_list(request):
    """Liste de tous les utilisateurs"""
    
    # Filtres
    role_filter = request.GET.get('role', '')
    search = request.GET.get('search', '')
    
    users = CustomUser.objects.all()
    
    if role_filter:
        users = users.filter(role=role_filter)
    if search:
        users = users.filter(
            Q(username__icontains=search) | 
            Q(email__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search)
        )
    
    users = users.order_by('-date_joined')
    
    context = {
        'users': users,
        'current_role': role_filter,
        'search_query': search,
    }
    
    return render(request, 'dashboard/users/list.html', context)


@login_required
@admin_required
def user_edit(request, user_id):
    """Modifier un utilisateur"""
    
    user = get_object_or_404(CustomUser, id=user_id)
    
    if request.method == 'POST':
        role = request.POST.get('role')
        points = request.POST.get('points')
        is_active = request.POST.get('is_active') == 'on'
        
        user.role = role
        user.points = int(points) if points else user.points
        user.is_active = is_active
        user.save()
        
        messages.success(request, f"✅ Utilisateur {user.username} mis à jour.")
        return redirect('dashboard:users_list')
    
    context = {
        'user_obj': user,
    }
    
    return render(request, 'dashboard/users/edit.html', context)


# ========================================
# MODÉRATION
# ========================================

@login_required
@admin_required
def moderation(request):
    """Page de modération des commentaires"""
    
    pending_comments = Comment.objects.filter(
        is_approved=False,
        is_flagged=False
    ).select_related('author', 'post').order_by('-created_at')
    
    context = {
        'pending_comments': pending_comments,
    }
    return render(request, 'dashboard/moderation.html', context)


@login_required
@admin_required
def approve_comment(request, comment_id):
    """Approuver un commentaire"""
    
    comment = get_object_or_404(Comment, id=comment_id)
    comment.is_approved = True
    comment.save()
    
    # Donner des points à l'auteur
    add_points(
        user=comment.author,
        action='comment',
        description=f"Commentaire approuvé sur '{comment.post.title}'",
        related_obj=comment.post
    )
    
    messages.success(request, "✅ Commentaire approuvé.")
    return redirect('dashboard:moderation')


@login_required
@admin_required
def reject_comment(request, comment_id):
    """Rejeter un commentaire"""
    
    comment = get_object_or_404(Comment, id=comment_id)
    comment.is_flagged = True
    comment.save()
    
    messages.success(request, "❌ Commentaire rejeté.")
    return redirect('dashboard:moderation')

# ========================================
# STATISTIQUES
# ========================================

@login_required
@admin_required
def statistics(request):
    """Page de statistiques avancées"""
    
    # Statistiques globales
    stats = {
        'total_users': CustomUser.objects.count(),
        'total_articles': Post.objects.count(),
        'total_podcasts': PodcastEpisode.objects.count(),
        'total_views': Post.objects.aggregate(total=Sum('views'))['total'] or 0,
    }
    
    context = {
        'stats': stats,
    }
    
    return render(request, 'dashboard/statistics.html', context)
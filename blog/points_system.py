"""
Système d'attribution automatique de points FahamNEWS
"""
from django.contrib import messages
from .models import PointsHistory, UserBadge


# Configuration des points
POINTS_CONFIG = {
    'signup': 50,
    'article_read': 5,
    'podcast_listen': 10,
    'comment': 3,
    'share': 2,
    'favorite': 1,
    'daily_login': 1,
    'referral': 25,
}

# Configuration des badges
BADGES_CONFIG = {
    'newcomer': {'points': 0, 'name': '🆕 Nouveau venu'},
    'reader': {'points': 100, 'name': '📖 Lecteur'},
    'active_reader': {'points': 500, 'name': '📚 Lecteur assidu'},
    'super_reader': {'points': 1000, 'name': '⭐ Super lecteur'},
    'veteran': {'points': 2500, 'name': '🏆 Vétéran'},
    'legend': {'points': 5000, 'name': '👑 Légende'},
}


def add_points(user, action, description='', related_obj=None, request=None):
    """
    Ajouter des points à un utilisateur
    
    Args:
        user: L'utilisateur
        action: Type d'action (voir POINTS_CONFIG)
        description: Description détaillée
        related_obj: Objet lié (Post, PodcastEpisode, etc.)
        request: Request Django pour les messages
    
    Returns:
        PointsHistory object
    """
    if not user or not user.is_authenticated:
        return None
    
    points = POINTS_CONFIG.get(action, 0)
    
    if points == 0:
        return None
    
    # Créer l'historique
    history = PointsHistory.objects.create(
        user=user,
        action=action,
        points=points,
        description=description,
        related_object_type=related_obj.__class__.__name__ if related_obj else '',
        related_object_id=related_obj.id if related_obj else None
    )
    
    # Ajouter les points à l'utilisateur
    user.add_points(points)
    
    # Message de notification
    if request:
        messages.success(
            request, 
            f'🎉 +{points} points ! {history.get_action_display()}'
        )
    
    # Vérifier les badges
    check_and_award_badges(user, request)
    
    return history


def check_and_award_badges(user, request=None):
    """
    Vérifier et attribuer les badges selon les points
    """
    total_points = user.points
    
    for badge_type, config in BADGES_CONFIG.items():
        required_points = config['points']
        
        if total_points >= required_points:
            # Vérifier si le badge n'existe pas déjà
            badge, created = UserBadge.objects.get_or_create(
                user=user,
                badge_type=badge_type
            )
            
            if created and request:
                messages.success(
                    request,
                    f'🏅 Nouveau badge débloqué : {config["name"]} !'
                )


def can_earn_daily_login_points(user):
    """
    Vérifier si l'utilisateur peut gagner des points de connexion quotidienne
    """
    from django.utils import timezone
    from datetime import timedelta
    
    # Chercher le dernier point de connexion quotidienne
    last_login_point = PointsHistory.objects.filter(
        user=user,
        action='daily_login'
    ).first()
    
    if not last_login_point:
        return True
    
    # Vérifier si c'était il y a plus de 24h
    yesterday = timezone.now() - timedelta(hours=24)
    return last_login_point.created_at < yesterday


def award_daily_login_points(user, request=None):
    """
    Attribuer les points de connexion quotidienne
    """
    if can_earn_daily_login_points(user):
        return add_points(
            user=user,
            action='daily_login',
            description='Connexion quotidienne',
            request=request
        )
    return None


def check_article_read_completion(user, post, reading_history):
    """
    Vérifier si l'utilisateur a terminé de lire l'article
    """
    # Vérifier si déjà récompensé
    already_rewarded = PointsHistory.objects.filter(
        user=user,
        action='article_read',
        related_object_type='Post',
        related_object_id=post.id
    ).exists()
    
    if already_rewarded:
        return None
    
    # Vérifier si lecture complète (progression >= 90%)
    if reading_history.completed or reading_history.progress >= 0.9:
        return add_points(
            user=user,
            action='article_read',
            description=f'Lecture complète : {post.title}',
            related_obj=post
        )
    
    return None


def check_podcast_listen_completion(user, episode, podcast_play):
    """
    Vérifier si l'utilisateur a écouté le podcast en entier
    """
    # Vérifier si déjà récompensé
    already_rewarded = PointsHistory.objects.filter(
        user=user,
        action='podcast_listen',
        related_object_type='PodcastEpisode',
        related_object_id=episode.id
    ).exists()
    
    if already_rewarded:
        return None
    
    # Vérifier si écoute complète (>=80%)
    if podcast_play.completion_rate >= 0.8:
        return add_points(
            user=user,
            action='podcast_listen',
            description=f'Écoute complète : {episode.title}',
            related_obj=episode
        )
    
    return None


def get_user_rank(user):
    """
    Obtenir le rang de l'utilisateur selon ses points
    """
    points = user.points
    
    if points >= 5000:
        return {'rank': '👑 Légende', 'color': '#fbbf24', 'next': None}
    elif points >= 2500:
        return {'rank': '🏆 Vétéran', 'color': '#a855f7', 'next': 5000}
    elif points >= 1000:
        return {'rank': '⭐ Super lecteur', 'color': '#3b82f6', 'next': 2500}
    elif points >= 500:
        return {'rank': '📚 Lecteur assidu', 'color': '#10b981', 'next': 1000}
    elif points >= 100:
        return {'rank': '📖 Lecteur', 'color': '#6366f1', 'next': 500}
    else:
        return {'rank': '🆕 Nouveau venu', 'color': '#94a3b8', 'next': 100}


def get_points_progress(user):
    """
    Calculer la progression vers le prochain niveau
    """
    rank_info = get_user_rank(user)
    
    if rank_info['next'] is None:
        return 100  # Niveau max atteint
    
    current = user.points
    next_level = rank_info['next']
    
    # Trouver le seuil précédent
    if next_level == 5000:
        previous = 2500
    elif next_level == 2500:
        previous = 1000
    elif next_level == 1000:
        previous = 500
    elif next_level == 500:
        previous = 100
    else:
        previous = 0
    
    progress = ((current - previous) / (next_level - previous)) * 100
    return min(100, max(0, progress))
from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    # Vue d'ensemble
    path('', views.dashboard_overview, name='overview'),
    
    # Articles
    path('articles/', views.articles_list, name='articles_list'),
    path('articles/create/', views.article_create, name='article_create'),
    path('articles/<int:article_id>/edit/', views.article_edit, name='article_edit'),
    path('articles/<int:article_id>/delete/', views.article_delete, name='article_delete'),
    
    # Podcasts
    path('podcasts/', views.podcasts_list, name='podcasts_list'),
    path('podcasts/series/create/', views.podcast_series_create, name='podcast_series_create'),
    path('podcasts/create/', views.podcast_create, name='podcast_create'),
    path('podcasts/<int:podcast_id>/edit/', views.podcast_edit, name='podcast_edit'),
    path('podcasts/<int:podcast_id>/delete/', views.podcast_delete, name='podcast_delete'),
    
    # Utilisateurs (Admin only)
    path('users/', views.users_list, name='users_list'),
    path('users/<int:user_id>/edit/', views.user_edit, name='user_edit'),
    
    # Modération
    path('moderation/', views.moderation, name='moderation'),
    path('moderation/approve/<int:comment_id>/', views.approve_comment, name='approve_comment'),
    path('moderation/reject/<int:comment_id>/', views.reject_comment, name='reject_comment'),
    
    # Statistiques
    path('stats/', views.statistics, name='stats'),
]
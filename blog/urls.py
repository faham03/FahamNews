from django.urls import path
from . import views

app_name = 'blog'

urlpatterns = [
    # Articles
    path('articles/', views.article_list, name='article_list'),
    path('article/<slug:slug>/', views.article_detail, name='article_detail'),
    path('category/<slug:slug>/', views.category_articles, name='category_articles'),
    
    # Podcasts
    path('podcasts/', views.podcast_list, name='podcast_list'),
    path('podcast/<slug:slug>/', views.podcast_series_detail, name='podcast_series_detail'),
    path('episode/<slug:slug>/', views.podcast_episode_detail, name='podcast_episode_detail'),

    path('favorites/', views.my_favorites, name='favorites'),
    path('favorite/toggle/<int:post_id>/', views.toggle_favorite, name='toggle_favorite'),  

]
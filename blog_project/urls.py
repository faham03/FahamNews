from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from blog import views
from blog.views import (
    home, search, newsletter_subscribe,
    about, team, contact, become_writer, become_podcaster,
    legal, privacy, terms,
    register_view, login_view, logout_view, profile_view,
    profile_edit_view, reading_history_view, newsletter_manage_view
)
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('search/', search, name='search'),
    path('newsletter/subscribe/', newsletter_subscribe, name='newsletter_subscribe'),
    
     # Newsletter (admin)
    path('newsletter/manage/', views.newsletter_manage_view, name='newsletter_manage'),
    path('newsletter/toggle/<int:subscriber_id>/', views.newsletter_toggle, name='newsletter_toggle'),
    path('newsletter/delete/<int:subscriber_id>/', views.newsletter_delete, name='newsletter_delete'),
    path('newsletter/send/', views.newsletter_send, name='newsletter_send'),
    path('newsletter/export/', views.newsletter_export, name='newsletter_export'),
    
    # Pages statiques
    path('about/', about, name='about'),
    path('team/', team, name='team'),
    path('contact/', contact, name='contact'),
    path('become-writer/', become_writer, name='become_writer'),
    path('become-podcaster/', become_podcaster, name='become_podcaster'),
    path('legal/', legal, name='legal'),
    path('privacy/', privacy, name='privacy'),
    path('terms/', terms, name='terms'),
    path('dashboard/', include('dashboard.urls')),
    
    # Authentification
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('profile/', profile_view, name='profile'),
    path('profile/edit/', profile_edit_view, name='profile_edit'),
    path('reading-history/', reading_history_view, name='reading_history'),
    path('newsletter/manage/', newsletter_manage_view, name='newsletter_manage'),
    
    # Reset password (Django intégré)
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='registration/password_reset.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='registration/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='registration/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='registration/password_reset_complete.html'), name='password_reset_complete'),
    
    # Blog URLs
    path('', include('blog.urls')),
]

# Servir les fichiers média en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
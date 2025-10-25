from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Interface d'administration pour les utilisateurs FahamNEWS"""
    
    # Colonnes affichées dans la liste
    list_display = [
        'username', 
        'email', 
        'role', 
        'points',
        'is_active',
        'date_joined'
    ]
    
    # Filtres dans la barre latérale
    list_filter = [
        'role',
        'is_active',
        'is_staff',
        'date_joined'
    ]
    
    # Champs de recherche
    search_fields = [
        'username',
        'email',
        'first_name',
        'last_name'
    ]
    
    # Organisation des champs dans le formulaire
    fieldsets = (
        ('🔐 Authentification', {
            'fields': ('username', 'password')
        }),
        ('📧 Informations personnelles', {
            'fields': ('first_name', 'last_name', 'email')
        }),
        ('👤 Profil', {
            'fields': ('role', 'bio', 'avatar', 'points')
        }),
        ('🌐 Réseaux sociaux', {
            'fields': (
                'website',
                'facebook_url',
                'twitter_url',
                'instagram_url',
                'youtube_url',
                'tiktok_url',
                'linkedin_url'
            ),
            'classes': ('collapse',)  # Section repliable
        }),
        ('🎁 Parrainage', {
            'fields': ('referral_code', 'referred_by')
        }),
        ('🔒 Permissions', {
            'fields': (
                'is_active',
                'is_staff',
                'is_superuser',
                'groups',
                'user_permissions'
            ),
            'classes': ('collapse',)
        }),
        ('📅 Dates importantes', {
            'fields': ('last_login', 'date_joined')
        }),
    )
    
    # Champs non modifiables
    readonly_fields = ['date_joined', 'last_login', 'referral_code']
    
    # Ordre de tri
    ordering = ['-date_joined']
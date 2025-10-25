from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

class CustomUser(AbstractUser):
    """
    Modèle utilisateur personnalisé pour FahamNEWS
    Gère : Admin, Rédacteurs, Podcasters, Membres
    """
    
    # Choix des rôles
    ROLE_CHOICES = [
        ('admin', 'Administrateur'),
        ('redacteur', 'Rédacteur'),
        ('podcaster', 'Podcaster'),
        ('membre', 'Membre'),
    ]
    
    # INFORMATIONS DE BASE
    email = models.EmailField(
        _('adresse email'), 
        unique=True,
        help_text='Email utilisé pour la connexion'
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='membre',
        verbose_name='Rôle'
    )
    
    # PROFIL
    bio = models.TextField(
        max_length=500,
        blank=True,
        verbose_name='Biographie',
        help_text='Présentez-vous en quelques mots'
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        verbose_name='Photo de profil'
    )
    
    # RÉSEAUX SOCIAUX
    website = models.URLField(
        blank=True,
        verbose_name='Site web personnel'
    )
    facebook_url = models.URLField(blank=True, verbose_name='Facebook')
    twitter_url = models.URLField(blank=True, verbose_name='Twitter/X')
    instagram_url = models.URLField(blank=True, verbose_name='Instagram')
    youtube_url = models.URLField(blank=True, verbose_name='YouTube')
    tiktok_url = models.URLField(blank=True, verbose_name='TikTok')
    linkedin_url = models.URLField(blank=True, verbose_name='LinkedIn')
    
    # GAMIFICATION
    points = models.IntegerField(
        default=0,
        verbose_name='Points',
        help_text='Points gagnés via lectures, commentaires, etc.'
    )
    referral_code = models.CharField(
        max_length=20,
        unique=True,
        blank=True,
        verbose_name='Code de parrainage',
        help_text='Code unique pour parrainer des amis'
    )
    referred_by = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='referrals',
        verbose_name='Parrainé par'
    )
    
    # DATES
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date d\'inscription'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Dernière modification'
    )
    
    # SÉCURITÉ
    failed_login_attempts = models.IntegerField(
        default=0,
        verbose_name='Tentatives de connexion échouées'
    )
    account_locked_until = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Compte bloqué jusqu\'à'
    )
    
    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'
        ordering = ['-date_joined']
    
    def __str__(self):
        """Affichage dans l'admin"""
        return f"{self.username} ({self.get_role_display()})"
    
    def save(self, *args, **kwargs):
        """Générer automatiquement le code de parrainage si absent"""
        if not self.referral_code:
            import uuid
            self.referral_code = str(uuid.uuid4())[:8].upper()
        super().save(*args, **kwargs)
    
    # MÉTHODES UTILES
    def is_admin(self):
        """Vérifie si l'utilisateur est admin"""
        return self.role == 'admin' or self.is_superuser
    
    def is_redacteur(self):
        """Vérifie si l'utilisateur peut écrire des articles"""
        return self.role in ['admin', 'redacteur']
    
    def is_podcaster(self):
        """Vérifie si l'utilisateur peut créer des podcasts"""
        return self.role in ['admin', 'podcaster']
    
    def can_publish(self):
        """Vérifie si l'utilisateur peut publier directement"""
        return self.role == 'admin' or self.is_superuser
    
    def add_points(self, amount):
        """Ajouter des points"""
        self.points += amount
        self.save(update_fields=['points'])
    
    def get_full_profile_url(self):
        """URL du profil public"""
        return f"/profil/{self.username}/"
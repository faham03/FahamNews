from django.db import models
from django.conf import settings
from django.utils.text import slugify
from django.urls import reverse
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


# ========================================
# CATÉGORIES
# ========================================

class Category(models.Model):
    """
    Catégories des articles : Histoires, Conseils, Découvertes, Événements, Actualités
    """
    name = models.CharField(
        max_length=100, 
        unique=True,
        verbose_name='Nom'
    )
    slug = models.SlugField(
        max_length=100, 
        unique=True,
        verbose_name='URL'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Description'
    )
    icon = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Icône',
        help_text='Emoji ou classe CSS (ex: 📖 ou fa-book)'
    )
    color = models.CharField(
        max_length=7,
        default='#2563eb',
        verbose_name='Couleur',
        help_text='Code hexadécimal (ex: #2563eb)'
    )
    order = models.IntegerField(
        default=0,
        verbose_name='Ordre d\'affichage'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Active'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Catégorie'
        verbose_name_plural = 'Catégories'
        ordering = ['order', 'name']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        """Générer automatiquement le slug"""
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('blog:category', kwargs={'slug': self.slug})


# ========================================
# ARTICLES (POSTS)
# ========================================

class Post(models.Model):
    """
    Modèle principal pour les articles FahamNEWS
    """
    
    # Statuts de publication
    STATUS_CHOICES = [
        ('draft', 'Brouillon'),
        ('submitted', 'Soumis'),
        ('in_review', 'En révision'),
        ('to_modify', 'À modifier'),
        ('approved', 'Approuvé'),
        ('published', 'Publié'),
        ('archived', 'Archivé'),
        ('rejected', 'Rejeté'),
    ]
    
    # Types d'articles
    TYPE_CHOICES = [
        ('story', 'Histoire'),
        ('advice', 'Conseil'),
        ('event', 'Événement'),
        ('discovery', 'Découverte'),
        ('news', 'Actualité'),
    ]
    
    # Sous-catégories pour Découvertes
    DISCOVERY_CHOICES = [
        ('artistic', 'Artistique'),
        ('scientific', 'Scientifique'),
        ('cultural', 'Culturel'),
        ('entrepreneurial', 'Entrepreneurial'),
    ]
    
    # INFORMATIONS DE BASE
    title = models.CharField(
        max_length=200, 
        verbose_name='Titre'
    )
    slug = models.SlugField(
        max_length=200, 
        unique=True,
        verbose_name='URL'
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='posts',
        verbose_name='Auteur'
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        related_name='posts',
        verbose_name='Catégorie'
    )
    post_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default='story',
        verbose_name='Type d\'article'
    )
    discovery_subcategory = models.CharField(
        max_length=20,
        choices=DISCOVERY_CHOICES,
        blank=True,
        verbose_name='Sous-catégorie Découverte',
        help_text='Seulement si Type = Découverte'
    )
    
    # CONTENU
    content = models.TextField(verbose_name='Contenu')
    excerpt = models.TextField(
        max_length=300,
        blank=True,
        verbose_name='Extrait',
        help_text='300 premiers mots affichés gratuitement'
    )
    
    # IMAGE
    featured_image = models.ImageField(
        upload_to='post_images/',
        blank=True,
        null=True,
        verbose_name='Image à la une'
    )
    
    # STATUT & WORKFLOW
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name='Statut'
    )
    admin_notes = models.TextField(
        blank=True,
        verbose_name='Notes admin',
        help_text='Commentaires pour le rédacteur (modifications demandées)'
    )
    rejection_reason = models.TextField(
        blank=True,
        verbose_name='Raison du refus'
    )
    moderated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='moderated_posts',
        verbose_name='Modéré par'
    )
    moderated_at = models.DateTimeField(
        null=True, 
        blank=True,
        verbose_name='Date de modération'
    )
    
    # DATES
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date de création'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Dernière modification'
    )
    published_at = models.DateTimeField(
        null=True, 
        blank=True,
        verbose_name='Date de publication'
    )
    
    # SEO
    meta_title = models.CharField(
        max_length=60,
        blank=True,
        verbose_name='Titre SEO',
        help_text='Optimal : 50-60 caractères'
    )
    meta_description = models.CharField(
        max_length=160,
        blank=True,
        verbose_name='Description SEO',
        help_text='Optimal : 150-160 caractères'
    )
    meta_keywords = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Mots-clés SEO',
        help_text='Séparés par des virgules'
    )
    
    # STATISTIQUES
    views = models.PositiveIntegerField(
        default=0,
        verbose_name='Vues'
    )
    unique_views = models.PositiveIntegerField(
        default=0,
        verbose_name='Vues uniques'
    )
    read_completions = models.PositiveIntegerField(
        default=0,
        verbose_name='Lectures complètes',
        help_text='Nombre de personnes ayant lu jusqu\'au bout'
    )
    shares_count = models.PositiveIntegerField(
        default=0,
        verbose_name='Partages'
    )
    
    # OPTIONS
    is_featured = models.BooleanField(
        default=False,
        verbose_name='Article épinglé',
        help_text='Affiché en priorité sur la page d\'accueil'
    )
    is_long = models.BooleanField(
        default=False,
        verbose_name='Article long',
        help_text='Nécessite publicité 30s pour lire la suite'
    )
    
    class Meta:
        verbose_name = 'Article'
        verbose_name_plural = 'Articles'
        ordering = ['-published_at', '-created_at']
        indexes = [
            models.Index(fields=['-published_at']),
            models.Index(fields=['status']),
            models.Index(fields=['slug']),
            models.Index(fields=['author']),
        ]
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        # Génération automatique du slug
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Post.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        
        # Génération automatique de l'extrait (300 premiers caractères)
        if not self.excerpt and self.content:
            self.excerpt = self.content[:297] + '...'
        
        # Date de publication
        if self.status == 'published' and not self.published_at:
            self.published_at = timezone.now()
        
        # Déterminer si article long (> 1500 mots)
        word_count = len(self.content.split())
        self.is_long = word_count > 1500
        
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('blog:post_detail', kwargs={'slug': self.slug})
    
    def increment_views(self):
        """Incrémenter le compteur de vues"""
        self.views += 1
        self.save(update_fields=['views'])
    
    def get_reading_time(self):
        """Calculer le temps de lecture estimé (250 mots/min)"""
        word_count = len(self.content.split())
        minutes = max(1, round(word_count / 250))
        return f"{minutes} min"
    
    def get_word_count(self):
        """Nombre de mots dans l'article"""
        return len(self.content.split())


# ========================================
# MÉDIAS (Vidéos, Liens Sociaux)
# ========================================

class Media(models.Model):
    """
    Médias associés aux articles : vidéos YouTube, TikTok, Facebook, etc.
    """
    
    MEDIA_TYPE_CHOICES = [
        ('youtube', 'YouTube'),
        ('tiktok', 'TikTok'),
        ('facebook', 'Facebook'),
        ('instagram', 'Instagram'),
        ('twitter', 'Twitter/X'),
        ('external', 'Lien externe'),
    ]
    
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='media',
        verbose_name='Article'
    )
    media_type = models.CharField(
        max_length=20, 
        choices=MEDIA_TYPE_CHOICES,
        verbose_name='Type de média'
    )
    url = models.URLField(verbose_name='URL')
    title = models.CharField(
        max_length=200, 
        blank=True,
        verbose_name='Titre'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Description'
    )
    thumbnail = models.ImageField(
        upload_to='thumbnails/',
        blank=True,
        null=True,
        verbose_name='Miniature'
    )
    embed_code = models.TextField(
        blank=True,
        verbose_name='Code d\'intégration',
        help_text='Code iframe si disponible'
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name='Ordre d\'affichage'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Média'
        verbose_name_plural = 'Médias'
        ordering = ['order', '-created_at']
    
    def __str__(self):
        return f"{self.get_media_type_display()} - {self.post.title}"


# ========================================
# COMMENTAIRES
# ========================================

class Comment(models.Model):
    """
    Commentaires sur les articles
    """
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Article'
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='Auteur'
    )
    content = models.TextField(verbose_name='Commentaire')
    
    # Réponses imbriquées
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies',
        verbose_name='Réponse à'
    )
    
    # Modération
    is_approved = models.BooleanField(
        default=False,
        verbose_name='Approuvé'
    )
    is_flagged = models.BooleanField(
        default=False,
        verbose_name='Signalé'
    )
    flag_reason = models.TextField(
        blank=True,
        verbose_name='Raison du signalement'
    )
    
    # Engagement
    upvotes = models.PositiveIntegerField(
        default=0,
        verbose_name='Votes positifs'
    )
    downvotes = models.PositiveIntegerField(
        default=0,
        verbose_name='Votes négatifs'
    )
    
    # Dates
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date de création'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Dernière modification'
    )
    
    class Meta:
        verbose_name = 'Commentaire'
        verbose_name_plural = 'Commentaires'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['post', '-created_at']),
            models.Index(fields=['author']),
        ]
    
    def __str__(self):
        return f"Commentaire de {self.author.username} sur {self.post.title}"


# ========================================
# RÉACTIONS EMOJI
# ========================================

class Reaction(models.Model):
    """
    Réactions emoji sur les articles (❤️😮😂😢😡)
    """
    
    REACTION_CHOICES = [
        ('love', '❤️ Love'),
        ('wow', '😮 Wow'),
        ('haha', '😂 Haha'),
        ('sad', '😢 Sad'),
        ('angry', '😡 Angry'),
    ]
    
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='reactions',
        verbose_name='Article'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='Utilisateur'
    )
    reaction_type = models.CharField(
        max_length=10,
        choices=REACTION_CHOICES,
        verbose_name='Type de réaction'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Réaction'
        verbose_name_plural = 'Réactions'
        # Un utilisateur ne peut avoir qu'une seule réaction par article
        unique_together = ['post', 'user']
        indexes = [
            models.Index(fields=['post', 'reaction_type']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.get_reaction_type_display()} - {self.post.title}"


# ========================================
# FAVORIS
# ========================================

class Favorite(models.Model):
    """
    Articles sauvegardés en favoris par les utilisateurs
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favorites',
        verbose_name='Utilisateur'
    )
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='favorited_by',
        verbose_name='Article'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date d\'ajout'
    )
    
    class Meta:
        verbose_name = 'Favori'
        verbose_name_plural = 'Favoris'
        unique_together = ['user', 'post']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} ❤️ {self.post.title}"


# ========================================
# HISTORIQUE DE LECTURE
# ========================================

class ReadingHistory(models.Model):
    """
    Historique de lecture des utilisateurs
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reading_history',
        verbose_name='Utilisateur'
    )
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='read_by',
        verbose_name='Article'
    )
    progress = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        verbose_name='Progression',
        help_text='De 0.0 (début) à 1.0 (fin)'
    )
    completed = models.BooleanField(
        default=False,
        verbose_name='Lecture terminée'
    )
    time_spent = models.PositiveIntegerField(
        default=0,
        verbose_name='Temps passé (secondes)'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Historique de lecture'
        verbose_name_plural = 'Historiques de lecture'
        unique_together = ['user', 'post']
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.post.title} ({self.progress*100:.0f}%)"


# ========================================
# PUBLICITÉ - TRACKING VIDÉO 30s
# ========================================

class AdView(models.Model):
    """
    Tracking des vues de publicité vidéo 30 secondes
    """
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='ad_views',
        verbose_name='Article',
        null=True,
        blank=True
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Utilisateur'
    )
    session_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Session anonyme',
        help_text='Pour les visiteurs non connectés'
    )
    completed = models.BooleanField(
        default=False,
        verbose_name='Vue complète (30s)'
    )
    duration_watched = models.PositiveIntegerField(
        default=0,
        verbose_name='Durée visionnée (secondes)'
    )
    clicked = models.BooleanField(
        default=False,
        verbose_name='Publicité cliquée'
    )
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name='Adresse IP'
    )
    user_agent = models.CharField(
        max_length=500,
        blank=True,
        verbose_name='User Agent'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Vue publicité'
        verbose_name_plural = 'Vues publicité'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['user']),
            models.Index(fields=['session_id']),
        ]
    
    def __str__(self):
        user_str = self.user.username if self.user else f"Anonyme ({self.session_id[:8]})"
        return f"Pub vue par {user_str} - {self.duration_watched}s"


# ========================================
# ESPACES PUBLICITAIRES
# ========================================

class AdSpace(models.Model):
    """
    Espaces publicitaires (bannières, etc.)
    """
    
    POSITION_CHOICES = [
        ('header', 'En-tête'),
        ('sidebar', 'Barre latérale'),
        ('content_top', 'Haut du contenu'),
        ('content_middle', 'Milieu du contenu'),
        ('content_bottom', 'Bas du contenu'),
        ('footer', 'Pied de page'),
    ]
    
    name = models.CharField(
        max_length=100,
        verbose_name='Nom'
    )
    position = models.CharField(
        max_length=20,
        choices=POSITION_CHOICES,
        verbose_name='Position'
    )
    ad_code = models.TextField(
        verbose_name='Code HTML',
        help_text='Code AdSense ou HTML personnalisé'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Actif'
    )
    priority = models.PositiveIntegerField(
        default=1,
        verbose_name='Priorité',
        help_text='Plus le nombre est élevé, plus prioritaire'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Espace publicitaire'
        verbose_name_plural = 'Espaces publicitaires'
        ordering = ['-priority', 'position']
    
    def __str__(self):
        return f"{self.name} - {self.get_position_display()}"


# ========================================
# LIENS D'AFFILIATION
# ========================================

class AffiliateLink(models.Model):
    """
    Liens d'affiliation (Amazon, partenaires)
    """
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='affiliate_links',
        verbose_name='Article'
    )
    title = models.CharField(
        max_length=200,
        verbose_name='Titre'
    )
    url = models.URLField(
        verbose_name='URL affilié'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Description'
    )
    image = models.ImageField(
        upload_to='affiliate/',
        blank=True,
        null=True,
        verbose_name='Image produit'
    )
    button_text = models.CharField(
        max_length=50,
        default='Voir sur Amazon',
        verbose_name='Texte du bouton'
    )
    click_count = models.PositiveIntegerField(
        default=0,
        verbose_name='Nombre de clics'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Actif'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Lien d\'affiliation'
        verbose_name_plural = 'Liens d\'affiliation'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.post.title}"
    
    def increment_clicks(self):
        """Incrémenter le compteur de clics"""
        self.click_count += 1
        self.save(update_fields=['click_count'])
        
        
# ========================================
# PODCASTS - CANDIDATURES
# ========================================

class PodcasterApplication(models.Model):
    """
    Candidatures pour devenir podcaster sur FahamNEWS
    """
    
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('under_review', 'En cours d\'examen'),
        ('accepted', 'Acceptée'),
        ('rejected', 'Rejetée'),
        ('needs_info', 'Informations supplémentaires requises'),
    ]
    
    PODCAST_TYPE_CHOICES = [
        ('audio', 'Audio uniquement'),
        ('video', 'Vidéo uniquement'),
        ('both', 'Audio et Vidéo'),
    ]
    
    EXPERIENCE_CHOICES = [
        ('beginner', 'Débutant'),
        ('amateur', 'Amateur'),
        ('experienced', 'Expérimenté'),
        ('professional', 'Professionnel'),
    ]
    
    # UTILISATEUR
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='podcaster_applications',
        verbose_name='Utilisateur'
    )
    
    # INFORMATIONS PERSONNELLES
    full_name = models.CharField(
        max_length=200,
        verbose_name='Nom complet'
    )
    display_name = models.CharField(
        max_length=100,
        verbose_name='Nom d\'artiste/Pseudo',
        help_text='Nom qui apparaîtra publiquement'
    )
    phone = models.CharField(
        max_length=20,
        verbose_name='Téléphone'
    )
    bio = models.TextField(
        verbose_name='Biographie',
        help_text='Présentez-vous (500 mots max)'
    )
    
    # PROJET PODCAST
    podcast_type = models.CharField(
        max_length=10,
        choices=PODCAST_TYPE_CHOICES,
        verbose_name='Type de podcast'
    )
    themes = models.JSONField(
        default=list,
        verbose_name='Thématiques',
        help_text='Liste des thématiques abordées'
    )
    frequency = models.CharField(
        max_length=20,
        verbose_name='Fréquence de publication',
        help_text='Ex: Hebdomadaire, Bi-mensuelle, Mensuelle'
    )
    experience_level = models.CharField(
        max_length=20,
        choices=EXPERIENCE_CHOICES,
        verbose_name='Niveau d\'expérience'
    )
    
    # MOTIVATION
    motivation = models.TextField(
        verbose_name='Motivation',
        help_text='Pourquoi voulez-vous rejoindre FahamNEWS ?'
    )
    
    # PORTFOLIO
    portfolio_links = models.JSONField(
        default=dict,
        verbose_name='Liens portfolio',
        help_text='URLs YouTube, Spotify, SoundCloud, etc.'
    )
    demo_file = models.FileField(
        upload_to='podcaster_demos/',
        blank=True,
        null=True,
        verbose_name='Fichier démo',
        help_text='Extrait audio/vidéo (2-5 min, max 100MB)'
    )
    demo_external_link = models.URLField(
        blank=True,
        verbose_name='Lien démo externe'
    )
    
    # ÉQUIPEMENT
    equipment_checklist = models.JSONField(
        default=dict,
        verbose_name='Équipement disponible'
    )
    
    # STATUT
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='Statut'
    )
    admin_notes = models.TextField(
        blank=True,
        verbose_name='Notes admin',
        help_text='Notes privées pour l\'équipe'
    )
    rejection_reason = models.TextField(
        blank=True,
        verbose_name='Raison du refus'
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_applications',
        verbose_name='Examiné par'
    )
    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Date d\'examen'
    )
    
    # DATES
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date de candidature'
    )
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Candidature Podcaster'
        verbose_name_plural = 'Candidatures Podcaster'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.display_name} - {self.get_status_display()}"


# ========================================
# PODCASTS - SÉRIES
# ========================================

class PodcastSeries(models.Model):
    """
    Séries de podcasts (ex: "Tech Afrique Weekly")
    """
    
    PODCAST_TYPE_CHOICES = [
        ('audio', 'Audio'),
        ('video', 'Vidéo'),
    ]
    
    # INFORMATIONS DE BASE
    title = models.CharField(
        max_length=200,
        verbose_name='Titre'
    )
    slug = models.SlugField(
        max_length=200,
        unique=True,
        verbose_name='URL'
    )
    description = models.TextField(verbose_name='Description')
    
    # CRÉATEUR
    podcaster = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='podcast_series',
        verbose_name='Podcaster'
    )
    
    # CATÉGORIE
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        related_name='podcast_series',
        verbose_name='Catégorie'
    )
    
    # TYPE & FORMAT
    podcast_type = models.CharField(
        max_length=10,
        choices=PODCAST_TYPE_CHOICES,
        default='audio',
        verbose_name='Type'
    )
    language = models.CharField(
        max_length=10,
        default='fr',
        verbose_name='Langue'
    )
    is_explicit = models.BooleanField(
        default=False,
        verbose_name='Contenu explicite',
        help_text='Langage ou thèmes pour adultes'
    )
    
    # MÉDIAS
    cover_image = models.ImageField(
        upload_to='podcast_covers/',
        verbose_name='Artwork/Couverture',
        help_text='Recommandé : 1400x1400px carré'
    )
    
    # STATISTIQUES
    episode_count = models.PositiveIntegerField(
        default=0,
        verbose_name='Nombre d\'épisodes'
    )
    total_plays = models.PositiveIntegerField(
        default=0,
        verbose_name='Total écoutes'
    )
    average_rating = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(5.0)],
        verbose_name='Note moyenne'
    )
    
    # RSS FEED
    rss_feed_url = models.URLField(
        blank=True,
        verbose_name='URL RSS Feed',
        help_text='Généré automatiquement'
    )
    
    # LIENS EXTERNES (Plateformes)
    itunes_url = models.URLField(
        blank=True,
        verbose_name='Apple Podcasts URL'
    )
    spotify_url = models.URLField(
        blank=True,
        verbose_name='Spotify URL'
    )
    
    # STATUT
    is_active = models.BooleanField(
        default=True,
        verbose_name='Active'
    )
    
    # DATES
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Série Podcast'
        verbose_name_plural = 'Séries Podcast'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.podcaster.username}"
    
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while PodcastSeries.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('blog:podcast_series', kwargs={'slug': self.slug})


# ========================================
# PODCASTS - ÉPISODES
# ========================================

class PodcastEpisode(models.Model):
    """
    Épisodes de podcast
    """
    
    STATUS_CHOICES = [
        ('draft', 'Brouillon'),
        ('submitted', 'Soumis'),
        ('in_review', 'En révision'),
        ('approved', 'Approuvé'),
        ('published', 'Publié'),
        ('archived', 'Archivé'),
        ('rejected', 'Rejeté'),
    ]
    
    # SÉRIE
    series = models.ForeignKey(
        PodcastSeries,
        on_delete=models.CASCADE,
        related_name='episodes',
        verbose_name='Série'
    )
    
    # INFORMATIONS
    episode_number = models.PositiveIntegerField(verbose_name='Numéro d\'épisode')
    season_number = models.PositiveIntegerField(
        default=1,
        verbose_name='Saison'
    )
    title = models.CharField(
        max_length=200,
        verbose_name='Titre'
    )
    slug = models.SlugField(
        max_length=200,
        unique=True,
        verbose_name='URL'
    )
    description = models.TextField(verbose_name='Description')
    show_notes = models.TextField(
        blank=True,
        verbose_name='Notes de l\'épisode',
        help_text='Détails, liens, timestamps, ressources'
    )
    
    # FICHIERS MÉDIA
    audio_file = models.FileField(
        upload_to='podcasts/audio/',
        blank=True,
        null=True,
        verbose_name='Fichier audio',
        help_text='MP3, WAV, M4A (max 500MB)'
    )
    video_file = models.FileField(
        upload_to='podcasts/video/',
        blank=True,
        null=True,
        verbose_name='Fichier vidéo',
        help_text='MP4, MOV (max 2GB)'
    )
    video_external_url = models.URLField(
        blank=True,
        verbose_name='URL vidéo externe',
        help_text='YouTube, Vimeo...'
    )
    thumbnail = models.ImageField(
        upload_to='podcasts/thumbnails/',
        blank=True,
        null=True,
        verbose_name='Miniature'
    )
    
    # MÉTADONNÉES
    duration = models.PositiveIntegerField(
        default=0,
        verbose_name='Durée (secondes)'
    )
    file_size = models.PositiveBigIntegerField(
        default=0,
        verbose_name='Taille du fichier (bytes)'
    )
    
    # WORKFLOW
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name='Statut'
    )
    admin_notes = models.TextField(
        blank=True,
        verbose_name='Notes admin'
    )
    rejection_reason = models.TextField(
        blank=True,
        verbose_name='Raison du refus'
    )
    moderated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='moderated_episodes',
        verbose_name='Modéré par'
    )
    moderated_at = models.DateTimeField(null=True, blank=True)
    
    # STATISTIQUES
    plays = models.PositiveIntegerField(
        default=0,
        verbose_name='Écoutes'
    )
    unique_listeners = models.PositiveIntegerField(
        default=0,
        verbose_name='Auditeurs uniques'
    )
    avg_completion_rate = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        verbose_name='Taux de complétion moyen'
    )
    likes = models.PositiveIntegerField(
        default=0,
        verbose_name='J\'aime'
    )
    shares_count = models.PositiveIntegerField(
        default=0,
        verbose_name='Partages'
    )
    
    # SEO
    meta_title = models.CharField(max_length=60, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)
    keywords = models.JSONField(default=list, blank=True)
    
    # DATES
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Épisode Podcast'
        verbose_name_plural = 'Épisodes Podcast'
        ordering = ['-published_at', '-episode_number']
        unique_together = ['series', 'episode_number', 'season_number']
        indexes = [
            models.Index(fields=['series', '-episode_number']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"{self.series.title} - EP{self.episode_number}: {self.title}"
    
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.series.slug}-ep{self.episode_number}-{self.title}")
            slug = base_slug
            counter = 1
            while PodcastEpisode.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        
        if self.status == 'published' and not self.published_at:
            self.published_at = timezone.now()
        
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('blog:podcast_episode', kwargs={'slug': self.slug})
    
    def get_duration_display(self):
        """Afficher la durée au format HH:MM:SS"""
        hours = self.duration // 3600
        minutes = (self.duration % 3600) // 60
        seconds = self.duration % 60
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        return f"{minutes:02d}:{seconds:02d}"


# ========================================
# PODCASTS - CHAPITRES
# ========================================

class PodcastChapter(models.Model):
    """
    Chapitres dans les épisodes (pour navigation rapide)
    """
    episode = models.ForeignKey(
        PodcastEpisode,
        on_delete=models.CASCADE,
        related_name='chapters',
        verbose_name='Épisode'
    )
    title = models.CharField(
        max_length=200,
        verbose_name='Titre du chapitre'
    )
    start_time = models.PositiveIntegerField(
        verbose_name='Temps de début (secondes)'
    )
    end_time = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name='Temps de fin (secondes)',
        help_text='Optionnel'
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name='Ordre'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Chapitre'
        verbose_name_plural = 'Chapitres'
        ordering = ['episode', 'order', 'start_time']
    
    def __str__(self):
        return f"{self.episode.title} - {self.title} ({self.get_time_display()})"
    
    def get_time_display(self):
        """Format MM:SS"""
        minutes = self.start_time // 60
        seconds = self.start_time % 60
        return f"{minutes:02d}:{seconds:02d}"


# ========================================
# PODCASTS - TRANSCRIPTIONS
# ========================================

class PodcastTranscript(models.Model):
    """
    Transcriptions texte des épisodes
    """
    episode = models.OneToOneField(
        PodcastEpisode,
        on_delete=models.CASCADE,
        related_name='transcript',
        verbose_name='Épisode'
    )
    content = models.TextField(
        verbose_name='Transcription complète'
    )
    language = models.CharField(
        max_length=10,
        default='fr',
        verbose_name='Langue'
    )
    is_auto_generated = models.BooleanField(
        default=False,
        verbose_name='Généré automatiquement',
        help_text='Par IA ou manuellement ?'
    )
    reviewed = models.BooleanField(
        default=False,
        verbose_name='Relu et corrigé'
    )
    srt_file = models.FileField(
        upload_to='transcripts/srt/',
        blank=True,
        null=True,
        verbose_name='Fichier SRT',
        help_text='Sous-titres'
    )
    vtt_file = models.FileField(
        upload_to='transcripts/vtt/',
        blank=True,
        null=True,
        verbose_name='Fichier VTT',
        help_text='Sous-titres web'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Transcription'
        verbose_name_plural = 'Transcriptions'
    
    def __str__(self):
        return f"Transcription - {self.episode.title}"


# ========================================
# PODCASTS - STATISTIQUES ÉCOUTE
# ========================================

class PodcastPlay(models.Model):
    """
    Tracking détaillé des écoutes
    """
    episode = models.ForeignKey(
        PodcastEpisode,
        on_delete=models.CASCADE,
        related_name='play_records',
        verbose_name='Épisode'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Utilisateur'
    )
    session_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Session anonyme'
    )
    play_duration = models.PositiveIntegerField(
        default=0,
        verbose_name='Durée écoutée (secondes)'
    )
    completion_rate = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        verbose_name='Taux de complétion'
    )
    device_type = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Type d\'appareil',
        help_text='mobile, tablet, desktop'
    )
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Écoute'
        verbose_name_plural = 'Écoutes'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['episode', '-created_at']),
            models.Index(fields=['user']),
        ]
    
    def __str__(self):
        user_str = self.user.username if self.user else f"Anonyme ({self.session_id[:8]})"
        return f"{user_str} - {self.episode.title} ({self.completion_rate*100:.0f}%)"


# ========================================
# PODCASTS - COMMENTAIRES
# ========================================

class PodcastComment(models.Model):
    """
    Commentaires sur les épisodes de podcast
    """
    episode = models.ForeignKey(
        PodcastEpisode,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Épisode'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='Utilisateur'
    )
    content = models.TextField(verbose_name='Commentaire')
    timestamp = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name='Timestamp (secondes)',
        help_text='Commentaire à un moment précis de l\'épisode'
    )
    is_approved = models.BooleanField(
        default=False,
        verbose_name='Approuvé'
    )
    likes = models.PositiveIntegerField(
        default=0,
        verbose_name='J\'aime'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Commentaire Podcast'
        verbose_name_plural = 'Commentaires Podcast'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.episode.title}"
    
    def get_timestamp_display(self):
        """Format MM:SS"""
        if not self.timestamp:
            return ""
        minutes = self.timestamp // 60
        seconds = self.timestamp % 60
        return f"{minutes:02d}:{seconds:02d}"


# ========================================
# PODCASTS - NOTES & AVIS
# ========================================

class PodcastRating(models.Model):
    """
    Notes et avis sur les séries de podcast
    """
    series = models.ForeignKey(
        PodcastSeries,
        on_delete=models.CASCADE,
        related_name='ratings',
        verbose_name='Série'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='Utilisateur'
    )
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='Note',
        help_text='De 1 à 5 étoiles'
    )
    review = models.TextField(
        blank=True,
        verbose_name='Avis',
        help_text='Optionnel'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Note/Avis'
        verbose_name_plural = 'Notes/Avis'
        unique_together = ['series', 'user']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.series.title} ({self.rating}⭐)"


# ========================================
# PODCASTS - ABONNEMENTS
# ========================================

class PodcastSubscription(models.Model):
    """
    Abonnements des utilisateurs aux séries
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='podcast_subscriptions',
        verbose_name='Utilisateur'
    )
    series = models.ForeignKey(
        PodcastSeries,
        on_delete=models.CASCADE,
        related_name='subscribers',
        verbose_name='Série'
    )
    notification_enabled = models.BooleanField(
        default=True,
        verbose_name='Notifications activées'
    )
    subscribed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Abonnement'
        verbose_name_plural = 'Abonnements'
        unique_together = ['user', 'series']
        ordering = ['-subscribed_at']
    
    def __str__(self):
        return f"{self.user.username} → {self.series.title}"


# ========================================
# PODCASTS - PLAYLISTS
# ========================================

class PodcastPlaylist(models.Model):
    """
    Playlists personnalisées d'épisodes
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='podcast_playlists',
        verbose_name='Utilisateur'
    )
    title = models.CharField(
        max_length=200,
        verbose_name='Titre'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Description'
    )
    episodes = models.ManyToManyField(
        PodcastEpisode,
        related_name='in_playlists',
        verbose_name='Épisodes'
    )
    is_public = models.BooleanField(
        default=False,
        verbose_name='Playlist publique'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Playlist'
        verbose_name_plural = 'Playlists'
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.title}"
    
    def get_total_duration(self):
        """Durée totale de la playlist en secondes"""
        return sum(ep.duration for ep in self.episodes.all())
    
# ========================================
# NEWSLETTER
# ========================================

class NewsletterSubscriber(models.Model):
    """
    Abonnés à la newsletter FahamNEWS
    """
    email = models.EmailField(
        unique=True,
        verbose_name='Email'
    )
    name = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Nom'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Actif'
    )
    subscribed_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date d\'inscription'
    )
    verification_token = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Token de vérification'
    )
    is_verified = models.BooleanField(
        default=False,
        verbose_name='Email vérifié'
    )
    
    class Meta:
        verbose_name = 'Abonné Newsletter'
        verbose_name_plural = 'Abonnés Newsletter'
        ordering = ['-subscribed_at']
    
    def __str__(self):
        return f"{self.email} ({'✅' if self.is_verified else '⏳'})"
    
    def save(self, *args, **kwargs):
        if not self.verification_token:
            import uuid
            self.verification_token = str(uuid.uuid4())
        super().save(*args, **kwargs)
        
# ========================================
# SYSTÈME DE POINTS - HISTORIQUE
# ========================================

class PointsHistory(models.Model):
    """
    Historique des points gagnés par les utilisateurs
    """
    
    ACTION_CHOICES = [
        ('signup', '🎁 Inscription'),
        ('article_read', '📖 Article lu complet'),
        ('podcast_listen', '🎧 Podcast écouté complet'),
        ('comment', '💬 Commentaire publié'),
        ('share', '📢 Partage'),
        ('favorite', '⭐ Ajout aux favoris'),
        ('daily_login', '📅 Connexion quotidienne'),
        ('referral', '🎁 Parrainage'),
        ('bonus', '🎉 Bonus admin'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='points_history',
        verbose_name='Utilisateur'
    )
    action = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES,
        verbose_name='Action'
    )
    points = models.IntegerField(
        verbose_name='Points gagnés'
    )
    description = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Description',
        help_text='Détails de l\'action'
    )
    related_object_type = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Type d\'objet lié',
        help_text='Ex: Post, PodcastEpisode'
    )
    related_object_id = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name='ID objet lié'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date'
    )
    
    class Meta:
        verbose_name = 'Historique Points'
        verbose_name_plural = 'Historiques Points'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.get_action_display()} (+{self.points} pts)"


# ========================================
# BADGES UTILISATEURS
# ========================================

class UserBadge(models.Model):
    """
    Badges débloqués par les utilisateurs
    """
    
    BADGE_CHOICES = [
        ('newcomer', '🆕 Nouveau venu'),
        ('reader', '📖 Lecteur'),
        ('active_reader', '📚 Lecteur assidu'),
        ('super_reader', '⭐ Super lecteur'),
        ('podcast_fan', '🎧 Fan de podcasts'),
        ('commentator', '💬 Commentateur'),
        ('sharer', '📢 Partageur'),
        ('veteran', '🏆 Vétéran'),
        ('legend', '👑 Légende'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='badges',
        verbose_name='Utilisateur'
    )
    badge_type = models.CharField(
        max_length=20,
        choices=BADGE_CHOICES,
        verbose_name='Type de badge'
    )
    earned_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Obtenu le'
    )
    
    class Meta:
        verbose_name = 'Badge'
        verbose_name_plural = 'Badges'
        unique_together = ['user', 'badge_type']
        ordering = ['-earned_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.get_badge_type_display()}"
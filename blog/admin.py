from django.contrib import admin
from .models import (
    Category, Post, Media, Comment, Reaction,
    Favorite, ReadingHistory, AdView, AdSpace, AffiliateLink,
    PodcasterApplication, PodcastSeries, PodcastEpisode,
    PodcastChapter, PodcastTranscript, PodcastPlay,
    PodcastComment, PodcastRating, PodcastSubscription, PodcastPlaylist,
    NewsletterSubscriber, PointsHistory, UserBadge
)
from django.utils import timezone


# ========================================
# CATÉGORIES
# ========================================

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'order', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['order', 'is_active']


# ========================================
# ARTICLES
# ========================================

class MediaInline(admin.TabularInline):
    """Médias intégrés dans l'article"""
    model = Media
    extra = 1
    fields = ['media_type', 'url', 'title', 'order']


class AffiliateLinkInline(admin.TabularInline):
    """Liens d'affiliation intégrés"""
    model = AffiliateLink
    extra = 1
    fields = ['title', 'url', 'button_text', 'click_count', 'is_active']
    readonly_fields = ['click_count']


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = [
        'title',
        'author',
        'category',
        'post_type',
        'status',
        'is_long',
        'views',
        'created_at'
    ]
    list_filter = [
        'status',
        'post_type',
        'category',
        'is_featured',
        'is_long',
        'created_at'
    ]
    search_fields = ['title', 'content', 'author__username']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = [
        'views',
        'unique_views',
        'read_completions',
        'shares_count',
        'is_long',
        'created_at',
        'updated_at'
    ]
    
    fieldsets = (
        ('📝 Informations de base', {
            'fields': ('title', 'slug', 'author', 'category', 'post_type', 'discovery_subcategory')
        }),
        ('✍️ Contenu', {
            'fields': ('content', 'excerpt', 'featured_image')
        }),
        ('🔍 SEO', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
        ('📊 Statut & Modération', {
            'fields': (
                'status',
                'admin_notes',
                'rejection_reason',
                'moderated_by',
                'moderated_at'
            )
        }),
        ('📈 Statistiques', {
            'fields': (
                'views',
                'unique_views',
                'read_completions',
                'shares_count',
                'is_long'
            ),
            'classes': ('collapse',)
        }),
        ('⚙️ Options', {
            'fields': ('is_featured',)
        }),
        ('📅 Dates', {
            'fields': ('created_at', 'updated_at', 'published_at'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [MediaInline, AffiliateLinkInline]
    
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    actions = ['approve_posts', 'publish_posts', 'reject_posts']
    
    def approve_posts(self, request, queryset):
        """Action groupée : Approuver les articles"""
        updated = queryset.update(
            status='approved',
            moderated_by=request.user,
            moderated_at=timezone.now()
        )
        self.message_user(request, f"{updated} article(s) approuvé(s).")
    approve_posts.short_description = "✅ Approuver les articles sélectionnés"
    
    def publish_posts(self, request, queryset):
        """Action groupée : Publier les articles"""
        updated = queryset.update(
            status='published',
            published_at=timezone.now()
        )
        self.message_user(request, f"{updated} article(s) publié(s).")
    publish_posts.short_description = "🌐 Publier les articles sélectionnés"
    
    def reject_posts(self, request, queryset):
        """Action groupée : Rejeter les articles"""
        updated = queryset.update(
            status='rejected',
            moderated_by=request.user,
            moderated_at=timezone.now()
        )
        self.message_user(request, f"{updated} article(s) rejeté(s).")
    reject_posts.short_description = "❌ Rejeter les articles sélectionnés"


# ========================================
# MÉDIAS
# ========================================

@admin.register(Media)
class MediaAdmin(admin.ModelAdmin):
    list_display = ['post', 'media_type', 'title', 'order', 'created_at']
    list_filter = ['media_type', 'created_at']
    search_fields = ['title', 'post__title']
    ordering = ['post', 'order']


# ========================================
# COMMENTAIRES
# ========================================

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = [
        'author',
        'post',
        'content_preview',
        'is_approved',
        'is_flagged',
        'upvotes',
        'created_at'
    ]
    list_filter = ['is_approved', 'is_flagged', 'created_at']
    search_fields = ['content', 'author__username', 'post__title']
    readonly_fields = ['created_at', 'updated_at']
    list_editable = ['is_approved']
    
    actions = ['approve_comments', 'flag_comments']
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Aperçu'
    
    def approve_comments(self, request, queryset):
        updated = queryset.update(is_approved=True, is_flagged=False)
        self.message_user(request, f"{updated} commentaire(s) approuvé(s).")
    approve_comments.short_description = "✅ Approuver les commentaires"
    
    def flag_comments(self, request, queryset):
        updated = queryset.update(is_flagged=True, is_approved=False)
        self.message_user(request, f"{updated} commentaire(s) signalé(s).")
    flag_comments.short_description = "🚩 Signaler les commentaires"


# ========================================
# RÉACTIONS
# ========================================

@admin.register(Reaction)
class ReactionAdmin(admin.ModelAdmin):
    list_display = ['user', 'post', 'reaction_type', 'created_at']
    list_filter = ['reaction_type', 'created_at']
    search_fields = ['user__username', 'post__title']
    date_hierarchy = 'created_at'


# ========================================
# FAVORIS
# ========================================

@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ['user', 'post', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'post__title']
    date_hierarchy = 'created_at'


# ========================================
# HISTORIQUE DE LECTURE
# ========================================

@admin.register(ReadingHistory)
class ReadingHistoryAdmin(admin.ModelAdmin):
    list_display = [
        'user',
        'post',
        'progress_percent',
        'completed',
        'time_spent_minutes',
        'updated_at'
    ]
    list_filter = ['completed', 'updated_at']
    search_fields = ['user__username', 'post__title']
    readonly_fields = ['created_at', 'updated_at']
    
    def progress_percent(self, obj):
        return f"{obj.progress * 100:.0f}%"
    progress_percent.short_description = 'Progression'
    
    def time_spent_minutes(self, obj):
        return f"{obj.time_spent // 60} min"
    time_spent_minutes.short_description = 'Temps passé'


# ========================================
# PUBLICITÉ
# ========================================

@admin.register(AdView)
class AdViewAdmin(admin.ModelAdmin):
    list_display = [
        'user_display',
        'post',
        'completed',
        'duration_watched',
        'clicked',
        'created_at'
    ]
    list_filter = ['completed', 'clicked', 'created_at']
    search_fields = ['user__username', 'session_id', 'post__title']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
    
    def user_display(self, obj):
        return obj.user.username if obj.user else f"Anonyme ({obj.session_id[:8]})"
    user_display.short_description = 'Utilisateur'


@admin.register(AdSpace)
class AdSpaceAdmin(admin.ModelAdmin):
    list_display = ['name', 'position', 'is_active', 'priority', 'created_at']
    list_filter = ['position', 'is_active']
    list_editable = ['is_active', 'priority']
    search_fields = ['name']


# ========================================
# LIENS D'AFFILIATION
# ========================================

@admin.register(AffiliateLink)
class AffiliateLinkAdmin(admin.ModelAdmin):
    list_display = [
        'title',
        'post',
        'button_text',
        'click_count',
        'is_active',
        'created_at'
    ]
    list_filter = ['is_active', 'created_at']
    search_fields = ['title', 'post__title']
    readonly_fields = ['click_count', 'created_at']
    list_editable = ['is_active']

# ========================================
# PODCASTS - CANDIDATURES
# ========================================

@admin.register(PodcasterApplication)
class PodcasterApplicationAdmin(admin.ModelAdmin):
    list_display = [
        'display_name',
        'user',
        'podcast_type',
        'experience_level',
        'status',
        'created_at'
    ]
    list_filter = [
        'status',
        'podcast_type',
        'experience_level',
        'created_at'
    ]
    search_fields = [
        'display_name',
        'full_name',
        'user__username',
        'bio'
    ]
    readonly_fields = ['created_at', 'updated_at', 'reviewed_at']
    
    fieldsets = (
        ('👤 Candidat', {
            'fields': ('user', 'full_name', 'display_name', 'phone')
        }),
        ('📝 Projet', {
            'fields': (
                'podcast_type',
                'themes',
                'frequency',
                'experience_level',
                'bio',
                'motivation'
            )
        }),
        ('🎨 Portfolio', {
            'fields': (
                'portfolio_links',
                'demo_file',
                'demo_external_link',
                'equipment_checklist'
            )
        }),
        ('📊 Statut', {
            'fields': (
                'status',
                'admin_notes',
                'rejection_reason',
                'reviewed_by',
                'reviewed_at'
            )
        }),
        ('📅 Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['accept_applications', 'reject_applications']
    
    def accept_applications(self, request, queryset):
        """Accepter les candidatures et promouvoir en podcaster"""
        for application in queryset:
            application.status = 'accepted'
            application.reviewed_by = request.user
            application.reviewed_at = timezone.now()
            application.save()
            
            # Promouvoir l'utilisateur en podcaster
            user = application.user
            user.role = 'podcaster'
            user.save()
        
        count = queryset.count()
        self.message_user(request, f"{count} candidature(s) acceptée(s). Utilisateurs promus en podcasters.")
    accept_applications.short_description = "✅ Accepter et promouvoir en podcaster"
    
    def reject_applications(self, request, queryset):
        updated = queryset.update(
            status='rejected',
            reviewed_by=request.user,
            reviewed_at=timezone.now()
        )
        self.message_user(request, f"{updated} candidature(s) rejetée(s).")
    reject_applications.short_description = "❌ Rejeter les candidatures"


# ========================================
# PODCASTS - SÉRIES
# ========================================

@admin.register(PodcastSeries)
class PodcastSeriesAdmin(admin.ModelAdmin):
    list_display = [
        'title',
        'podcaster',
        'podcast_type',
        'episode_count',
        'total_plays',
        'average_rating',
        'is_active',
        'created_at'
    ]
    list_filter = [
        'podcast_type',
        'is_active',
        'language',
        'created_at'
    ]
    search_fields = ['title', 'description', 'podcaster__username']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = [
        'episode_count',
        'total_plays',
        'average_rating',
        'created_at',
        'updated_at'
    ]
    
    fieldsets = (
        ('📝 Informations', {
            'fields': ('title', 'slug', 'podcaster', 'category', 'description')
        }),
        ('🎙️ Format', {
            'fields': ('podcast_type', 'language', 'is_explicit')
        }),
        ('🎨 Médias', {
            'fields': ('cover_image',)
        }),
        ('📊 Statistiques', {
            'fields': ('episode_count', 'total_plays', 'average_rating'),
            'classes': ('collapse',)
        }),
        ('🔗 Plateformes', {
            'fields': ('rss_feed_url', 'itunes_url', 'spotify_url'),
            'classes': ('collapse',)
        }),
        ('⚙️ Options', {
            'fields': ('is_active',)
        }),
        ('📅 Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# ========================================
# PODCASTS - ÉPISODES
# ========================================

class PodcastChapterInline(admin.TabularInline):
    model = PodcastChapter
    extra = 1
    fields = ['title', 'start_time', 'end_time', 'order']


@admin.register(PodcastEpisode)
class PodcastEpisodeAdmin(admin.ModelAdmin):
    list_display = [
        'episode_display',
        'series',
        'duration_display',
        'status',
        'plays',
        'avg_completion_rate',
        'published_at'
    ]
    list_filter = [
        'status',
        'series',
        'season_number',
        'published_at'
    ]
    search_fields = [
        'title',
        'description',
        'series__title'
    ]
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = [
        'plays',
        'unique_listeners',
        'avg_completion_rate',
        'likes',
        'shares_count',
        'file_size',
        'created_at',
        'updated_at'
    ]
    
    fieldsets = (
        ('📝 Informations', {
            'fields': (
                'series',
                'episode_number',
                'season_number',
                'title',
                'slug',
                'description',
                'show_notes'
            )
        }),
        ('🎧 Fichiers Média', {
            'fields': (
                'audio_file',
                'video_file',
                'video_external_url',
                'thumbnail',
                'duration',
                'file_size'
            )
        }),
        ('📊 Statut', {
            'fields': (
                'status',
                'admin_notes',
                'rejection_reason',
                'moderated_by',
                'moderated_at'
            )
        }),
        ('📈 Statistiques', {
            'fields': (
                'plays',
                'unique_listeners',
                'avg_completion_rate',
                'likes',
                'shares_count'
            ),
            'classes': ('collapse',)
        }),
        ('🔍 SEO', {
            'fields': ('meta_title', 'meta_description', 'keywords'),
            'classes': ('collapse',)
        }),
        ('📅 Dates', {
            'fields': ('published_at', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [PodcastChapterInline]
    
    actions = ['approve_episodes', 'publish_episodes', 'reject_episodes']
    
    def episode_display(self, obj):
        return f"S{obj.season_number}E{obj.episode_number}"
    episode_display.short_description = 'Épisode'
    
    def duration_display(self, obj):
        return obj.get_duration_display()
    duration_display.short_description = 'Durée'
    
    def approve_episodes(self, request, queryset):
        updated = queryset.update(
            status='approved',
            moderated_by=request.user,
            moderated_at=timezone.now()
        )
        self.message_user(request, f"{updated} épisode(s) approuvé(s).")
    approve_episodes.short_description = "✅ Approuver les épisodes"
    
    def publish_episodes(self, request, queryset):
        updated = queryset.update(
            status='published',
            published_at=timezone.now()
        )
        self.message_user(request, f"{updated} épisode(s) publié(s).")
    publish_episodes.short_description = "🌐 Publier les épisodes"
    
    def reject_episodes(self, request, queryset):
        updated = queryset.update(
            status='rejected',
            moderated_by=request.user,
            moderated_at=timezone.now()
        )
        self.message_user(request, f"{updated} épisode(s) rejeté(s).")
    reject_episodes.short_description = "❌ Rejeter les épisodes"


# ========================================
# PODCASTS - AUTRES MODÈLES
# ========================================

@admin.register(PodcastChapter)
class PodcastChapterAdmin(admin.ModelAdmin):
    list_display = ['episode', 'title', 'start_time_display', 'order']
    list_filter = ['episode__series']
    search_fields = ['title', 'episode__title']
    
    def start_time_display(self, obj):
        return obj.get_time_display()
    start_time_display.short_description = 'Timestamp'


@admin.register(PodcastTranscript)
class PodcastTranscriptAdmin(admin.ModelAdmin):
    list_display = [
        'episode',
        'language',
        'is_auto_generated',
        'reviewed',
        'created_at'
    ]
    list_filter = ['language', 'is_auto_generated', 'reviewed']
    search_fields = ['episode__title', 'content']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(PodcastPlay)
class PodcastPlayAdmin(admin.ModelAdmin):
    list_display = [
        'user_display',
        'episode',
        'play_duration_display',
        'completion_rate_display',
        'device_type',
        'created_at'
    ]
    list_filter = ['device_type', 'created_at']
    search_fields = ['user__username', 'episode__title']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
    
    def user_display(self, obj):
        return obj.user.username if obj.user else f"Anonyme ({obj.session_id[:8]})"
    user_display.short_description = 'Utilisateur'
    
    def play_duration_display(self, obj):
        minutes = obj.play_duration // 60
        seconds = obj.play_duration % 60
        return f"{minutes}:{seconds:02d}"
    play_duration_display.short_description = 'Durée'
    
    def completion_rate_display(self, obj):
        return f"{obj.completion_rate*100:.0f}%"
    completion_rate_display.short_description = 'Complétion'


@admin.register(PodcastComment)
class PodcastCommentAdmin(admin.ModelAdmin):
    list_display = [
        'user',
        'episode',
        'content_preview',
        'timestamp_display',
        'is_approved',
        'likes',
        'created_at'
    ]
    list_filter = ['is_approved', 'created_at']
    search_fields = ['content', 'user__username', 'episode__title']
    list_editable = ['is_approved']
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Commentaire'
    
    def timestamp_display(self, obj):
        return obj.get_timestamp_display() or '-'
    timestamp_display.short_description = 'Timestamp'


@admin.register(PodcastRating)
class PodcastRatingAdmin(admin.ModelAdmin):
    list_display = ['user', 'series', 'rating', 'has_review', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['user__username', 'series__title', 'review']
    
    def has_review(self, obj):
        return bool(obj.review)
    has_review.boolean = True
    has_review.short_description = 'Avis écrit'


@admin.register(PodcastSubscription)
class PodcastSubscriptionAdmin(admin.ModelAdmin):
    list_display = [
        'user',
        'series',
        'notification_enabled',
        'subscribed_at'
    ]
    list_filter = ['notification_enabled', 'subscribed_at']
    search_fields = ['user__username', 'series__title']


@admin.register(PodcastPlaylist)
class PodcastPlaylistAdmin(admin.ModelAdmin):
    list_display = [
        'title',
        'user',
        'episode_count',
        'is_public',
        'updated_at'
    ]
    list_filter = ['is_public', 'updated_at']
    search_fields = ['title', 'user__username']
    filter_horizontal = ['episodes']
    
    def episode_count(self, obj):
        return obj.episodes.count()
    episode_count.short_description = 'Nombre d\'épisodes'


# ========================================
# NEWSLETTER
# ========================================

@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = [
        'email',
        'name',
        'is_verified',
        'is_active',
        'subscribed_at'
    ]
    list_filter = ['is_verified', 'is_active', 'subscribed_at']
    search_fields = ['email', 'name']
    readonly_fields = ['verification_token', 'subscribed_at']
    
    actions = ['verify_subscribers', 'activate_subscribers', 'deactivate_subscribers']
    
    def verify_subscribers(self, request, queryset):
        updated = queryset.update(is_verified=True)
        self.message_user(request, f"{updated} abonné(s) vérifié(s).")
    verify_subscribers.short_description = "✅ Vérifier les abonnés"
    
    def activate_subscribers(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f"{updated} abonné(s) activé(s).")
    activate_subscribers.short_description = "🟢 Activer les abonnés"
    
    def deactivate_subscribers(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f"{updated} abonné(s) désactivé(s).")
    deactivate_subscribers.short_description = "🔴 Désactiver les abonnés"
    
# ========================================
# SYSTÈME DE POINTS
# ========================================

@admin.register(PointsHistory)
class PointsHistoryAdmin(admin.ModelAdmin):
    list_display = [
        'user',
        'action',
        'points',
        'description',
        'created_at'
    ]
    list_filter = ['action', 'created_at']
    search_fields = ['user__username', 'description']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
    
    def has_add_permission(self, request):
        return False  # Création automatique seulement


@admin.register(UserBadge)
class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ['user', 'badge_type', 'earned_at']
    list_filter = ['badge_type', 'earned_at']
    search_fields = ['user__username']
    readonly_fields = ['earned_at']
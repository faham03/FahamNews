/**
 * FahamNEWS - JavaScript Principal
 * Gestion du menu mobile, interactions et fonctionnalités
 */

// ========================================
// ATTENDRE LE CHARGEMENT DU DOM
// ========================================
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 FahamNEWS JavaScript chargé avec succès !');
    
    initMobileMenu();
    initSmoothScroll();
    initBackToTop();
    initShareButtons();
});

// ========================================
// MENU MOBILE (HAMBURGER)
// ========================================
function initMobileMenu() {
    const menuToggle = document.getElementById('menuToggle');
    const mainNav = document.getElementById('mainNav');
    
    if (menuToggle && mainNav) {
        // Toggle menu au clic
        menuToggle.addEventListener('click', function() {
            mainNav.classList.toggle('active');
            menuToggle.classList.toggle('active');
            
            // Empêcher le scroll du body quand menu ouvert
            if (mainNav.classList.contains('active')) {
                document.body.style.overflow = 'hidden';
            } else {
                document.body.style.overflow = '';
            }
        });
        
        // Fermer le menu en cliquant en dehors
        document.addEventListener('click', function(event) {
            if (!mainNav.contains(event.target) && !menuToggle.contains(event.target)) {
                mainNav.classList.remove('active');
                menuToggle.classList.remove('active');
                document.body.style.overflow = '';
            }
        });
        
        // Fermer le menu au redimensionnement (passage desktop)
        window.addEventListener('resize', function() {
            if (window.innerWidth >= 768) {
                mainNav.classList.remove('active');
                menuToggle.classList.remove('active');
                document.body.style.overflow = '';
            }
        });
    }
}

// ========================================
// SMOOTH SCROLL (ANCRES)
// ========================================
function initSmoothScroll() {
    const links = document.querySelectorAll('a[href^="#"]');
    
    links.forEach(link => {
        link.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            
            // Ignorer les liens "#" vides
            if (href === '#' || href === '#!') {
                e.preventDefault();
                return;
            }
            
            const target = document.querySelector(href);
            
            if (target) {
                e.preventDefault();
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// ========================================
// BOUTON RETOUR EN HAUT
// ========================================
function initBackToTop() {
    // Créer le bouton s'il n'existe pas
    let backToTopBtn = document.getElementById('backToTop');
    
    if (!backToTopBtn) {
        backToTopBtn = document.createElement('button');
        backToTopBtn.id = 'backToTop';
        backToTopBtn.className = 'back-to-top';
        backToTopBtn.innerHTML = '↑';
        backToTopBtn.setAttribute('aria-label', 'Retour en haut');
        document.body.appendChild(backToTopBtn);
    }
    
    // Afficher/masquer selon le scroll
    window.addEventListener('scroll', function() {
        if (window.pageYOffset > 300) {
            backToTopBtn.classList.add('visible');
        } else {
            backToTopBtn.classList.remove('visible');
        }
    });
    
    // Scroll vers le haut au clic
    backToTopBtn.addEventListener('click', function() {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });
}

// ========================================
// BOUTONS DE PARTAGE
// ========================================
function initShareButtons() {
    // Partage Facebook
    const facebookBtns = document.querySelectorAll('.share-btn.facebook');
    facebookBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const url = encodeURIComponent(window.location.href);
            window.open(`https://www.facebook.com/sharer/sharer.php?u=${url}`, '_blank', 'width=600,height=400');
        });
    });
    
    // Partage Twitter
    const twitterBtns = document.querySelectorAll('.share-btn.twitter');
    twitterBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const url = encodeURIComponent(window.location.href);
            const text = encodeURIComponent(document.title);
            window.open(`https://twitter.com/intent/tweet?url=${url}&text=${text}`, '_blank', 'width=600,height=400');
        });
    });
    
    // Partage WhatsApp
    const whatsappBtns = document.querySelectorAll('.share-btn.whatsapp');
    whatsappBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const url = encodeURIComponent(window.location.href);
            const text = encodeURIComponent(document.title);
            window.open(`https://wa.me/?text=${text}%20${url}`, '_blank');
        });
    });
    
    // Partage LinkedIn
    const linkedinBtns = document.querySelectorAll('.share-btn.linkedin');
    linkedinBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const url = encodeURIComponent(window.location.href);
            window.open(`https://www.linkedin.com/sharing/share-offsite/?url=${url}`, '_blank', 'width=600,height=400');
        });
    });
    
    // Copier le lien
    const copyBtns = document.querySelectorAll('.share-btn.copy');
    copyBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const url = window.location.href;
            
            // Copier dans le presse-papier
            if (navigator.clipboard) {
                navigator.clipboard.writeText(url).then(() => {
                    showNotification('✅ Lien copié !');
                });
            } else {
                // Fallback pour anciens navigateurs
                const input = document.createElement('input');
                input.value = url;
                document.body.appendChild(input);
                input.select();
                document.execCommand('copy');
                document.body.removeChild(input);
                showNotification('✅ Lien copié !');
            }
        });
    });
}

// ========================================
// NOTIFICATIONS TOAST
// ========================================
function showNotification(message, duration = 3000) {
    // Créer la notification
    const notification = document.createElement('div');
    notification.className = 'toast-notification';
    notification.textContent = message;
    document.body.appendChild(notification);
    
    // Animer l'apparition
    setTimeout(() => {
        notification.classList.add('show');
    }, 10);
    
    // Supprimer après la durée
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, duration);
}

// ========================================
// LAZY LOADING IMAGES
// ========================================
if ('IntersectionObserver' in window) {
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.add('loaded');
                observer.unobserve(img);
            }
        });
    });
    
    const images = document.querySelectorAll('img[data-src]');
    images.forEach(img => imageObserver.observe(img));
}

// ========================================
// DÉTECTION DU SCROLL POUR HEADER
// ========================================
let lastScroll = 0;
const header = document.querySelector('.header');

if (header) {
    window.addEventListener('scroll', () => {
        const currentScroll = window.pageYOffset;
        
        // Ajouter une classe "scrolled" quand on scroll
        if (currentScroll > 50) {
            header.classList.add('scrolled');
        } else {
            header.classList.remove('scrolled');
        }
        
        lastScroll = currentScroll;
    });
}

// ========================================
// FILTRES DES ARTICLES (Page liste)
// ========================================
const filterBtns = document.querySelectorAll('.filter-btn');

filterBtns.forEach(btn => {
    btn.addEventListener('click', function() {
        // Retirer "active" de tous les boutons
        filterBtns.forEach(b => b.classList.remove('active'));
        
        // Ajouter "active" au bouton cliqué
        this.classList.add('active');
        
        // TODO: Implémenter le filtrage AJAX
        console.log('Filtre sélectionné:', this.textContent);
    });
});

// ========================================
// UTILITAIRES
// ========================================

// Formater les nombres
function formatNumber(num) {
    if (num >= 1000000) {
        return (num / 1000000).toFixed(1) + 'M';
    }
    if (num >= 1000) {
        return (num / 1000).toFixed(1) + 'K';
    }
    return num.toString();
}

// Débounce pour optimiser les events
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Log de debug (désactivé en production)
function debug(...args) {
    if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
        console.log('[FahamNEWS]', ...args);
    }
}

// ========================================
// GESTION DES ERREURS GLOBALES
// ========================================
window.addEventListener('error', function(e) {
    debug('Erreur JavaScript:', e.message, e.filename, e.lineno);
});

// ========================================
// ANALYTICS (À CONFIGURER)
// ========================================
function trackEvent(category, action, label) {
    // TODO: Intégrer Google Analytics ou autre
    debug('Event tracked:', category, action, label);
}

// Export des fonctions utiles
window.FahamNEWS = {
    showNotification,
    formatNumber,
    trackEvent,
    debug
};

console.log('✅ FahamNEWS est prêt !');
/**
 * Particles Animation and Scroll Effects
 * 
 * This module provides:
 * - Animated floating particles in the background
 * - Scroll-based navbar effects
 * - Fade-in animations for cards using Intersection Observer
 * 
 * Creates a dynamic, engaging visual experience as users browse the blog.
 */

// Initialize when DOM is fully loaded
document.addEventListener('DOMContentLoaded', function() {
    // Create container for floating particles
    const particlesContainer = document.createElement('div');
    particlesContainer.className = 'particles-bg';
    document.body.appendChild(particlesContainer);
    
    /**
     * Create a single animated particle
     * 
     * Particles float upward at random speeds and positions.
     * Each particle is removed after completing its animation.
     */
    function createParticle() {
        const particle = document.createElement('div');
        particle.className = 'particle';
        particle.style.left = Math.random() * 100 + '%';  // Random horizontal position
        particle.style.animationDuration = (Math.random() * 10 + 15) + 's';  // Random duration (15-25s)
        particle.style.animationDelay = Math.random() * 5 + 's';  // Random delay (0-5s)
        particlesContainer.appendChild(particle);
        
        // Remove particle after animation completes
        setTimeout(() => {
            particle.remove();
        }, 25000);
    }
    
    // Create initial set of particles (staggered start)
    for (let i = 0; i < 30; i++) {
        setTimeout(() => createParticle(), i * 500);
    }
    
    // Continuously create new particles every 2 seconds
    setInterval(() => {
        createParticle();
    }, 2000);
});

// Navbar scroll effect - add shadow when scrolled down
window.addEventListener('scroll', function() {
    const navbar = document.querySelector('.navbar');
    if (window.scrollY > 50) {
        navbar.classList.add('scrolled');  // Add shadow effect
    } else {
        navbar.classList.remove('scrolled');  // Remove shadow
    }
});

// Intersection Observer configuration for fade-in animations
const observerOptions = {
    threshold: 0.1,                    // Trigger when 10% visible
    rootMargin: '0px 0px -50px 0px'   // Trigger 50px before element enters viewport
};

// Intersection Observer for fade-in effect on cards
const observer = new IntersectionObserver(function(entries) {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            // Fade in and slide up when card enters viewport
            entry.target.style.opacity = '1';
            entry.target.style.transform = 'translateY(0)';
        }
    });
}, observerOptions);

// Apply fade-in animation to all cards
document.querySelectorAll('.post-card, .sidebar-card').forEach(card => {
    // Initially hidden (will be revealed when scrolled into view)
    card.style.opacity = '0';
    card.style.transform = 'translateY(30px)';
    card.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
    observer.observe(card);
});


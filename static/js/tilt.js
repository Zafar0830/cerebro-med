/**
 * CEREBRO MED UMARBEK - Ultra-Smooth Fluid 3D Tilt & Magnetic Spotlight Controller
 * Features:
 * 1. 60fps RequestAnimationFrame with Physics Lerp (Damping factor: 0.12)
 * 2. Dynamic mouse spotlight follower (--mouse-x, --mouse-y)
 * 3. Soft, luxurious tilt (max 5-6 deg) with smooth elevation (-10px) and scale (1.02)
 * 4. Natural zero-glitch inertia recovery on mouseleave
 * 5. Touchscreen safe: gracefully disabled on mobile/tablet to avoid scrolling conflicts
 * 6. Smooth scroll to live queue booking on card click
 * 7. Staggered IntersectionObserver reveal animation on page scroll
 */

(function () {
    'use strict';

    function initShowcaseCards() {
        const isTouchDevice = window.matchMedia && window.matchMedia('(hover: none)').matches;
        const cards = document.querySelectorAll('.showcase-card');

        cards.forEach((card) => {
            let targetRotX = 0;
            let targetRotY = 0;
            let targetElevY = 0;
            let targetScale = 1;

            let currentRotX = 0;
            let currentRotY = 0;
            let currentElevY = 0;
            let currentScale = 1;

            let isHovered = false;
            let animFrameId = null;

            const maxTilt = 5.5;  // Subtle, high-end tilt angle
            const maxElev = -10;  // Lift card up by 10px

            function loop() {
                // Physics Lerp interpolation
                const ease = 0.12;
                currentRotX += (targetRotX - currentRotX) * ease;
                currentRotY += (targetRotY - currentRotY) * ease;
                currentElevY += (targetElevY - currentElevY) * ease;
                currentScale += (targetScale - currentScale) * ease;

                // Hardware-accelerated 3D transform with depth perspective
                card.style.transform = `perspective(1000px) translateY(${currentElevY.toFixed(2)}px) rotateX(${currentRotX.toFixed(2)}deg) rotateY(${currentRotY.toFixed(2)}deg) scale3d(${currentScale.toFixed(3)}, ${currentScale.toFixed(3)}, ${currentScale.toFixed(3)})`;

                const isReturning = Math.abs(currentRotX) > 0.04 ||
                                    Math.abs(currentRotY) > 0.04 ||
                                    Math.abs(currentElevY) > 0.04 ||
                                    Math.abs(currentScale - 1) > 0.002;

                if (isHovered || isReturning) {
                    animFrameId = requestAnimationFrame(loop);
                } else {
                    card.style.transform = '';
                    animFrameId = null;
                }
            }

            if (!isTouchDevice) {
                card.addEventListener('mouseenter', () => {
                    isHovered = true;
                    targetElevY = maxElev;
                    targetScale = 1.02;
                    if (!animFrameId) {
                        animFrameId = requestAnimationFrame(loop);
                    }
                });

                card.addEventListener('mousemove', (e) => {
                    const rect = card.getBoundingClientRect();
                    const x = e.clientX - rect.left;
                    const y = e.clientY - rect.top;

                    // Update CSS variables for the dynamic spotlight glow
                    card.style.setProperty('--mouse-x', `${x.toFixed(1)}px`);
                    card.style.setProperty('--mouse-y', `${y.toFixed(1)}px`);

                    const centerX = rect.width / 2;
                    const centerY = rect.height / 2;

                    const normX = (x - centerX) / centerX;
                    const normY = (y - centerY) / centerY;

                    targetRotX = -normY * maxTilt;
                    targetRotY = normX * maxTilt;
                    targetElevY = maxElev;
                    targetScale = 1.02;
                });

                card.addEventListener('mouseleave', () => {
                    isHovered = false;
                    targetRotX = 0;
                    targetRotY = 0;
                    targetElevY = 0;
                    targetScale = 1;
                });
            }

            // Click smoothly scrolls down to queue booking section
            card.addEventListener('click', (e) => {
                // If clicked an inner interactive link, allow standard behavior
                if (e.target.closest('a') && !e.target.closest('.showcase-action-pill')) {
                    return;
                }
                const liveBoard = document.getElementById('live-board');
                if (liveBoard) {
                    liveBoard.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
            });
        });

        // IntersectionObserver for staggered fade-in entrance
        if ('IntersectionObserver' in window) {
            const observer = new IntersectionObserver((entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add('showcase-card-visible');
                    }
                });
            }, { threshold: 0.12 });

            cards.forEach((card) => observer.observe(card));
        } else {
            // Fallback for older browsers
            cards.forEach((card) => card.classList.add('showcase-card-visible'));
        }
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initShowcaseCards);
    } else {
        initShowcaseCards();
    }
})();

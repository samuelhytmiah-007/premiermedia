// Gallery Morph - Scroll-Based Animation (Vanilla JS Version)
(function() {
    'use strict';
    
    // Configuration
    const TOTAL_IMAGES = 20;
    const MAX_SCROLL = 3000;
    const IMG_WIDTH = 60;
    const IMG_HEIGHT = 85;
    
    // Portfolio Images
    const GALLERY_IMAGES = [
        'img/random%20images/DSC_5417.jpg',
        'img/random%20images/DSC_6489.jpg',
        'img/random%20images/DSC_6007.jpg',
        'img/random%20images/DSC_8804.jpg',
        'img/random%20images/DSC_5795.jpg',
        'img/random%20images/DSC_5693.jpg',
        'img/random%20images/DSC_6412.jpg',
        'img/random%20images/DSC_5727.jpg',
        'img/random%20images/DSC_6415.jpg',
        'img/random%20images/DSC_5548.jpg',
        'img/random%20images/DSC_6386.jpg',
        'img/random%20images/DSC_6482.jpg',
        'img/random%20images/DSC_2902.jpg',
        'img/random%20images/DSC_2838.jpg',
        'img/random%20images/DSC_8821.jpg',
        'img/random%20images/DSC_8827.jpg',
        'img/random%20images/DSC_8833.jpg',
        'img/random%20images/485A6177.jpg',
        'img/random%20images/485A6204.jpg',
        'img/random%20images/485A6213.jpg'
    ];
    
    const CARD_LABELS = [
        'Couples', 'Destination', 'Romance', 'Elopements',
        'Proposals', 'Portraits', 'Weddings', 'Anniversaries',
        'Engagements', 'Celebrations', 'Intimate Moments', 'Love Stories',
        'Cinematic', 'Golden Hour', 'Editorial', 'Fine Art',
        'Lifestyle', 'Luxury', 'Events', 'Memories'
    ];
    
    // Animation State
    let currentPhase = 'scatter';
    let virtualScroll = 0;
    let containerSize = { width: 0, height: 0 };
    let cards = [];
    let scatterPositions = [];
    let mouseX = 0;
    let smoothMouseX = 0;
    let rafId = null;
    
    // Helper: Linear interpolation
    function lerp(start, end, t) {
        return start * (1 - t) + end * t;
    }
    
    // Helper: Smooth value (simple easing)
    function smoothValue(current, target, speed) {
        return current + (target - current) * speed;
    }
    
    // Helper: Clamp value
    function clamp(value, min, max) {
        return Math.max(min, Math.min(max, value));
    }
    
    // Lightbox
    function createLightbox() {
        const lb = document.createElement('div');
        lb.id = 'morphLightbox';
        lb.style.cssText = [
            'position:fixed', 'inset:0', 'z-index:99999',
            'background:rgba(0,0,0,0.92)',
            'display:flex', 'align-items:center', 'justify-content:center',
            'opacity:0', 'pointer-events:none',
            'transition:opacity .3s ease',
            'cursor:zoom-out'
        ].join(';');

        const img = document.createElement('img');
        img.id = 'morphLightboxImg';
        img.style.cssText = [
            'max-width:90vw', 'max-height:90vh',
            'border-radius:6px',
            'box-shadow:0 8px 48px rgba(0,0,0,0.8)',
            'transform:scale(0.92)',
            'transition:transform .3s ease',
            'pointer-events:none',
            'user-select:none'
        ].join(';');

        const caption = document.createElement('p');
        caption.id = 'morphLightboxCaption';
        caption.style.cssText = [
            'position:absolute', 'bottom:24px', 'left:0', 'right:0',
            'text-align:center',
            'font-family:Raleway,sans-serif',
            'font-size:11px', 'letter-spacing:4px',
            'text-transform:uppercase', 'color:rgba(255,255,255,0.55)',
            'pointer-events:none'
        ].join(';');

        const closeBtn = document.createElement('button');
        closeBtn.id = 'morphLightboxClose';
        closeBtn.innerHTML = '&times;';
        closeBtn.style.cssText = [
            'position:absolute', 'top:20px', 'right:28px',
            'background:none', 'border:none',
            'color:#fff', 'font-size:36px', 'line-height:1',
            'cursor:pointer', 'padding:0', 'opacity:0.7'
        ].join(';');

        lb.appendChild(img);
        lb.appendChild(caption);
        lb.appendChild(closeBtn);
        document.body.appendChild(lb);

        function openLightbox(src, label) {
            img.src = src;
            caption.textContent = label;
            lb.style.pointerEvents = 'auto';
            lb.style.opacity = '1';
            img.style.transform = 'scale(1)';
            document.body.style.overflow = 'hidden';
        }

        function closeLightbox() {
            lb.style.opacity = '0';
            img.style.transform = 'scale(0.92)';
            lb.style.pointerEvents = 'none';
            document.body.style.overflow = '';
        }

        lb.addEventListener('click', closeLightbox);
        closeBtn.addEventListener('click', (e) => { e.stopPropagation(); closeLightbox(); });
        document.addEventListener('keydown', (e) => { if (e.key === 'Escape') closeLightbox(); });

        return { openLightbox };
    }

    const lightbox = createLightbox();

    // Create a single morph card
    function createMorphCard(imgSrc, index) {
        const card = document.createElement('div');
        card.className = 'morph-card phase-scatter';
        card.dataset.index = index;
        card.style.cursor = 'pointer';
        
        const cardInner = document.createElement('div');
        cardInner.className = 'morph-card-inner';
        
        // Front
        const cardFront = document.createElement('div');
        cardFront.className = 'morph-card-front';
        const img = document.createElement('img');
        img.src = imgSrc;
        img.alt = CARD_LABELS[index];
        img.loading = 'lazy';
        cardFront.appendChild(img);
        
        // Back
        const cardBack = document.createElement('div');
        cardBack.className = 'morph-card-back';
        const backLabel = document.createElement('p');
        backLabel.className = 'morph-card-back-label';
        backLabel.textContent = 'VIEW';
        const backTitle = document.createElement('p');
        backTitle.className = 'morph-card-back-title';
        backTitle.textContent = CARD_LABELS[index];
        cardBack.appendChild(backLabel);
        cardBack.appendChild(backTitle);
        
        cardInner.appendChild(cardFront);
        cardInner.appendChild(cardBack);
        card.appendChild(cardInner);

        // Click → open lightbox
        card.addEventListener('click', (e) => {
            e.stopPropagation();
            lightbox.openLightbox(imgSrc, CARD_LABELS[index]);
        });
        
        return card;
    }
    
    // Initialize gallery
    function initGallery() {
        const container = document.getElementById('morphContainer');
        const cardsContainer = document.getElementById('morphCardsContainer');
        
        if (!container || !cardsContainer) return;
        
        // Get container size
        updateContainerSize(container);
        
        // Generate scatter positions
        scatterPositions = GALLERY_IMAGES.map(() => ({
            x: (Math.random() - 0.5) * 1500,
            y: (Math.random() - 0.5) * 1000,
            rotation: (Math.random() - 0.5) * 180,
            scale: 0.6,
            opacity: 0
        }));
        
        // Create cards
        GALLERY_IMAGES.forEach((imgSrc, index) => {
            const card = createMorphCard(imgSrc, index);
            cardsContainer.appendChild(card);
            cards.push(card);
        });
        
        // Start intro sequence
        setTimeout(() => setPhase('line'), 500);
        setTimeout(() => setPhase('circle'), 2500);
        
        // Setup event listeners
        setupEventListeners(container);
        
        // Start animation loop
        startAnimationLoop();
    }
    
    // Update container size
    function updateContainerSize(container) {
        containerSize = {
            width: container.offsetWidth,
            height: container.offsetHeight
        };
    }
    
    // Set animation phase
    function setPhase(phase) {
        currentPhase = phase;
        cards.forEach(card => {
            card.className = `morph-card phase-${phase}`;
        });
    }
    
    // Setup event listeners
    function setupEventListeners(container) {
        // Wheel event (virtual scroll)
        container.addEventListener('wheel', (e) => {
            e.preventDefault();
            virtualScroll = clamp(virtualScroll + e.deltaY, 0, MAX_SCROLL);
        }, { passive: false });
        
        // Touch events
        let touchStartY = 0;
        container.addEventListener('touchstart', (e) => {
            touchStartY = e.touches[0].clientY;
        }, { passive: true });
        
        container.addEventListener('touchmove', (e) => {
            const touchY = e.touches[0].clientY;
            const deltaY = touchStartY - touchY;
            touchStartY = touchY;
            virtualScroll = clamp(virtualScroll + deltaY * 2, 0, MAX_SCROLL);
        }, { passive: true });
        
        // Mouse move (parallax)
        container.addEventListener('mousemove', (e) => {
            const rect = container.getBoundingClientRect();
            const relativeX = e.clientX - rect.left;
            const normalizedX = (relativeX / rect.width) * 2 - 1;
            mouseX = normalizedX * 100;
        });
        
        // Resize observer
        const resizeObserver = new ResizeObserver(() => {
            updateContainerSize(container);
        });
        resizeObserver.observe(container);
    }
    
    // Calculate card position based on current state
    function calculateCardPosition(index) {
        const centerX = containerSize.width / 2;
        const centerY = containerSize.height / 2;
        
        // Phase 1: Scatter
        if (currentPhase === 'scatter') {
            return scatterPositions[index];
        }
        
        // Phase 2: Line
        if (currentPhase === 'line') {
            const lineSpacing = 70;
            const lineTotalWidth = TOTAL_IMAGES * lineSpacing;
            const lineX = index * lineSpacing - lineTotalWidth / 2;
            return {
                x: centerX + lineX,
                y: centerY,
                rotation: 0,
                scale: 1,
                opacity: 1
            };
        }
        
        // Phase 3: Circle or morphing to Arc
        const morphProgress = clamp((virtualScroll - 0) / 600, 0, 1);
        const scrollRotation = clamp((virtualScroll - 600) / 2400, 0, 1);
        
        // Smooth mouse parallax
        smoothMouseX = smoothValue(smoothMouseX, mouseX, 0.1);
        
        // Update intro/active text visibility
        updateTextVisibility(morphProgress);
        
        // Circle position
        const isMobile = containerSize.width < 768;
        const minDimension = Math.min(containerSize.width, containerSize.height);
        const circleRadius = Math.min(minDimension * 0.35, 350);
        
        const circleAngle = (index / TOTAL_IMAGES) * 360;
        const circleRad = (circleAngle * Math.PI) / 180;
        const circlePos = {
            x: centerX + Math.cos(circleRad) * circleRadius,
            y: centerY + Math.sin(circleRad) * circleRadius,
            rotation: circleAngle + 90
        };
        
        // Arc position
        const baseRadius = Math.min(containerSize.width, containerSize.height * 1.5);
        const arcRadius = baseRadius * (isMobile ? 1.4 : 1.1);
        const arcApexY = containerSize.height * (isMobile ? 0.35 : 0.25);
        const arcCenterY = arcApexY + arcRadius;
        
        const spreadAngle = isMobile ? 100 : 130;
        const startAngle = -90 - (spreadAngle / 2);
        const step = spreadAngle / (TOTAL_IMAGES - 1);
        
        const maxRotation = spreadAngle * 0.8;
        const boundedRotation = -scrollRotation * maxRotation;
        
        const currentArcAngle = startAngle + (index * step) + boundedRotation;
        const arcRad = (currentArcAngle * Math.PI) / 180;
        
        const arcPos = {
            x: Math.cos(arcRad) * arcRadius + centerX + smoothMouseX,
            y: Math.sin(arcRad) * arcRadius + arcCenterY,
            rotation: currentArcAngle + 90,
            scale: isMobile ? 1.4 : 1.8
        };
        
        // Interpolate between circle and arc
        return {
            x: lerp(circlePos.x, arcPos.x, morphProgress),
            y: lerp(circlePos.y, arcPos.y, morphProgress),
            rotation: lerp(circlePos.rotation, arcPos.rotation, morphProgress),
            scale: lerp(1, arcPos.scale, morphProgress),
            opacity: 1
        };
    }
    
    // Update text visibility based on morph progress
    function updateTextVisibility(morphProgress) {
        const introText = document.getElementById('morphIntroText');
        const activeContent = document.getElementById('morphActiveContent');
        
        if (introText && activeContent) {
            if (morphProgress < 0.5) {
                introText.classList.remove('fade-out');
                activeContent.classList.remove('fade-in');
            } else {
                introText.classList.add('fade-out');
                activeContent.classList.add('fade-in');
            }
        }
    }
    
    // Animation loop
    function animateCards() {
        cards.forEach((card, index) => {
            const pos = calculateCardPosition(index);
            
            // Apply transform
            const translateX = pos.x - (IMG_WIDTH * pos.scale) / 2;
            const translateY = pos.y - (IMG_HEIGHT * pos.scale) / 2;
            
            card.style.transform = `
                translate(${translateX}px, ${translateY}px) 
                rotate(${pos.rotation}deg) 
                scale(${pos.scale})
            `;
            card.style.opacity = pos.opacity;
        });
        
        rafId = requestAnimationFrame(animateCards);
    }
    
    // Start animation loop
    function startAnimationLoop() {
        if (rafId) cancelAnimationFrame(rafId);
        animateCards();
    }
    
    // Initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initGallery);
    } else {
        initGallery();
    }
    
})();


// Nieve de temporada (DT-124): cae sin parar en todas las pantallas.
(function () {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    const symbols = ['❄️', '❅', '❆', '\u{1F384}', '✨'];
    const count = window.innerWidth < 576 ? 20 : 40;
    const fragment = document.createDocumentFragment();

    for (let i = 0; i < count; i++) {
        const particle = document.createElement('div');
        particle.className = 'navidad-particula';
        particle.setAttribute('aria-hidden', 'true');
        particle.textContent = symbols[Math.floor(Math.random() * symbols.length)];
        particle.style.left = Math.random() * 100 + 'vw';
        particle.style.fontSize = Math.random() * 15 + 12 + 'px';
        particle.style.animationDuration = Math.random() * 5 + 4 + 's';
        particle.style.animationDelay = Math.random() * 5 + 's';
        fragment.appendChild(particle);
    }
    document.body.appendChild(fragment);
})();

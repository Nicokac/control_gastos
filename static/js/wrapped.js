// Tu año: pantallas tipo historia. Sin este script, las pantallas se ven una debajo de la otra.
(function () {
    const DURATION = 7000;
    const AMOUNTS_KEY = 'dashboard_amounts_hidden';

    const story = document.getElementById('wrStory');
    if (!story) return;

    document.querySelectorAll('[data-color]').forEach(function (el) {
        el.style.color = el.getAttribute('data-color');
    });

    initAmounts();
    initShare();

    const slides = Array.from(story.querySelectorAll('.wr-slide'));
    const next = document.getElementById('wrNext');
    const prev = document.getElementById('wrPrev');
    const pauseBtn = document.getElementById('wrPause');
    if (slides.length < 2 || !next || !prev) return;

    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const progress = story.querySelector('.wr-progress');
    const bars = slides.map(function () {
        const bar = document.createElement('span');
        bar.appendChild(document.createElement('i'));
        progress.appendChild(bar);
        return bar;
    });

    let index = 0;
    let elapsed = 0;
    let paused = reducedMotion;
    let last = performance.now();

    story.classList.add('wr-js');
    updatePauseButton();
    show(0);
    requestAnimationFrame(tick);

    next.addEventListener('click', function () { go(index + 1); });
    prev.addEventListener('click', function () { go(index - 1); });
    if (pauseBtn) {
        pauseBtn.addEventListener('click', function () {
            paused = !paused;
            updatePauseButton();
        });
    }
    document.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight' || (e.key === ' ' && e.target === document.body)) {
            e.preventDefault();
            go(index + 1);
        } else if (e.key === 'ArrowLeft') {
            go(index - 1);
        }
    });
    window.addEventListener('resize', function () { fitAmounts(slides[index]); });
    document.addEventListener('visibilitychange', function () {
        last = performance.now();
    });

    function go(i) {
        if (i < 0 || i >= slides.length) return;
        show(i);
    }

    function show(i) {
        index = i;
        elapsed = 0;
        slides.forEach(function (slide, n) {
            slide.classList.toggle('is-active', n === i);
        });
        bars.forEach(function (bar, n) {
            const done = n < i || (n === i && i === slides.length - 1);
            bar.firstChild.style.width = done ? '100%' : '0';
        });
        story.classList.toggle('is-last', i === slides.length - 1);
        slides[i].querySelectorAll('[data-count]').forEach(countUp);
        fitAmounts(slides[i]);
    }

    // Un monto de muchas cifras no entra con la letra de la pantalla: se achica hasta que entre.
    function fitAmounts(root) {
        root.querySelectorAll('.wr-amount').forEach(function (el) {
            el.style.fontSize = '';
            let size = parseFloat(getComputedStyle(el).fontSize);
            while (el.scrollWidth > el.clientWidth && size > 18) {
                size -= 2;
                el.style.fontSize = size + 'px';
            }
        });
    }

    function tick(now) {
        const delta = now - last;
        last = now;
        if (!paused && !document.hidden && index < slides.length - 1) {
            elapsed += delta;
            bars[index].firstChild.style.width = Math.min(100, (elapsed / DURATION) * 100) + '%';
            if (elapsed >= DURATION) go(index + 1);
        }
        requestAnimationFrame(tick);
    }

    function updatePauseButton() {
        if (!pauseBtn) return;
        pauseBtn.setAttribute('aria-label', paused ? 'Reanudar' : 'Pausar');
        pauseBtn.firstElementChild.className = paused ? 'bi bi-play-fill' : 'bi bi-pause-fill';
    }

    function countUp(el) {
        const target = parseInt(el.getAttribute('data-count'), 10);
        if (!target || reducedMotion) return;
        const start = performance.now();
        function step(now) {
            const t = Math.min(1, (now - start) / 900);
            el.textContent = Math.round(target * (1 - Math.pow(1 - t, 3))).toLocaleString('es-AR');
            if (t < 1) requestAnimationFrame(step);
        }
        requestAnimationFrame(step);
    }

    function initAmounts() {
        const btn = document.getElementById('wrAmounts');
        if (!btn) return;
        let hidden = false;
        try {
            hidden = localStorage.getItem(AMOUNTS_KEY) === '1';
        } catch {}
        apply();
        btn.addEventListener('click', function () {
            hidden = !hidden;
            apply();
            try {
                localStorage.setItem(AMOUNTS_KEY, hidden ? '1' : '0');
            } catch {}
        });
        function apply() {
            document.body.classList.toggle('amounts-hidden', hidden);
            btn.setAttribute('aria-label', hidden ? 'Mostrar montos' : 'Ocultar montos');
            btn.firstElementChild.className = hidden ? 'bi bi-eye-slash' : 'bi bi-eye';
        }
    }

    function initShare() {
        const btn = document.getElementById('wrShare');
        const note = document.getElementById('wrShareNote');
        if (!btn) return;
        const text = story.getAttribute('data-share-text');
        const url = story.getAttribute('data-share-url');
        btn.addEventListener('click', function () {
            if (navigator.share) {
                navigator.share({ text: text, url: url }).catch(function () {});
                return;
            }
            if (navigator.clipboard) {
                navigator.clipboard.writeText(text + ' ' + url).then(function () {
                    note.textContent = 'Texto copiado. Pegalo donde quieras.';
                }, function () {
                    note.textContent = text + ' ' + url;
                });
                return;
            }
            note.textContent = text + ' ' + url;
        });
    }
})();

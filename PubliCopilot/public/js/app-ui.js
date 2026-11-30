/* PubliCopilot — navegação e utilidades compartilhadas dos módulos (v3.4).
   Sem dependências. Carregar com defer no fim da página. */
(function () {
    'use strict';

    function pronto(fn) {
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', fn);
        } else {
            fn();
        }
    }

    pronto(function () {
        // Menu mobile: injeta o botão apenas se houver navegação de módulo.
        var header = document.querySelector('.pc-header .container');
        var nav = document.querySelector('.pc-nav');
        if (header && nav && !header.querySelector('.nav-toggle')) {
            var btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'nav-toggle';
            btn.setAttribute('aria-label', 'Abrir menu');
            btn.setAttribute('aria-expanded', 'false');
            btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 18h18v-2H3v2zm0-5h18v-2H3v2zm0-7v2h18V6H3z"/></svg>';
            btn.addEventListener('click', function () {
                var aberto = nav.classList.toggle('aberto');
                btn.setAttribute('aria-expanded', aberto ? 'true' : 'false');
            });
            header.insertBefore(btn, nav);
        }

        // Índice do parecer: destaca a seção visível.
        var links = Array.prototype.slice.call(
            document.querySelectorAll('.report-nav a[href^="#"]')
        );
        var secoes = links.map(function (a) {
            return document.querySelector(a.getAttribute('href'));
        });
        if ('IntersectionObserver' in window && secoes.some(Boolean)) {
            var observer = new IntersectionObserver(function (entries) {
                entries.forEach(function (entry) {
                    if (!entry.isIntersecting) return;
                    var id = '#' + entry.target.id;
                    links.forEach(function (a) {
                        a.classList.toggle('ativo', a.getAttribute('href') === id);
                    });
                });
            }, { rootMargin: '-25% 0px -60% 0px', threshold: 0 });
            secoes.forEach(function (secao) {
                if (secao && secao.id) observer.observe(secao);
            });
        }

        // Botão "voltar ao topo".
        var topo = document.createElement('button');
        topo.type = 'button';
        topo.className = 'to-top no-print';
        topo.setAttribute('aria-label', 'Voltar ao topo');
        topo.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12l1.41 1.41L11 7.83V20h2V7.83l5.58 5.59L20 12l-8-8-8 8z"/></svg>';
        topo.addEventListener('click', function () {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
        document.body.appendChild(topo);
        window.addEventListener('scroll', function () {
            topo.classList.toggle('visivel', window.pageYOffset > 600);
        }, { passive: true });
    });

    // Utilitários expostos para as páginas.
    window.PubliUI = {
        imprimir: function () { window.print(); },

        copiarTexto: function (texto, botao, rotulo) {
            var original = botao ? botao.textContent : null;
            function ok() {
                if (!botao) return;
                botao.textContent = 'Copiado!';
                setTimeout(function () { botao.textContent = original || rotulo; }, 1800);
            }
            if (navigator.clipboard && navigator.clipboard.writeText) {
                navigator.clipboard.writeText(texto).then(ok).catch(function () {
                    PubliUI._copiarFallback(texto, ok);
                });
            } else {
                PubliUI._copiarFallback(texto, ok);
            }
        },

        _copiarFallback: function (texto, ok) {
            var area = document.createElement('textarea');
            area.value = texto;
            area.style.position = 'fixed';
            area.style.opacity = '0';
            document.body.appendChild(area);
            area.select();
            try { document.execCommand('copy'); ok(); } catch (e) { /* silencioso */ }
            document.body.removeChild(area);
        },

        baixar: function (nome, conteudo, tipo) {
            var blob = new Blob([conteudo], { type: tipo || 'text/plain;charset=utf-8' });
            var url = URL.createObjectURL(blob);
            var a = document.createElement('a');
            a.href = url;
            a.download = nome;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
        },
    };
})();

// Palco 3D da palestra, sem dependências: 2.087 trechos (os problemas "cabeça
// de cartaz") em seis aglomerados, um por tema do esquema congelado. A nuvem
// gira em 3D (projeção em perspectiva) e o slide pode acender um tema.
// API: window.Palco3D.criar(canvas) -> { cena, ligar, ajustar, ligado, info, renderizarAgora }
(function () {
  const TEMAS = [
    { id: 'evaluation', n: 620, cor: [224, 122, 95] },
    { id: 'capability', n: 358, cor: [111, 155, 209] },
    { id: 'security-reliability', n: 412, cor: [201, 93, 99] },
    { id: 'tooling-operations', n: 281, cor: [127, 174, 154] },
    { id: 'data-training', n: 172, cor: [180, 142, 173] },
    { id: 'practice-adoption', n: 244, cor: [207, 198, 184] },
  ];
  const F0 = 1580;
  const D = 25;

  function criar(canvas) {
    const ctx = canvas.getContext('2d');
    let semente = 20261201;
    const rnd = () => ((semente = (semente * 1664525 + 1013904223) % 4294967296) / 4294967296);
    const gauss = () => {
      const u = Math.max(1e-6, rnd());
      return Math.sqrt(-2 * Math.log(u)) * Math.cos(6.2831853 * rnd());
    };

    const pts = [];
    TEMAS.forEach((tema, i) => {
      const ang = (i / TEMAS.length) * 6.2831853;
      const ax = Math.cos(ang) * 9;
      const az = Math.sin(ang) * 9;
      const ay = i % 2 ? 2.1 : -2.1;
      const sigma = 1.3 + Math.sqrt(tema.n) / 36;
      for (let j = 0; j < tema.n; j++) {
        pts.push({
          x: ax + gauss() * sigma,
          y: ay + gauss() * sigma * 0.72,
          z: az + gauss() * sigma,
          g: i,
          fase: rnd(),
          brilho: 0.6 + rnd() * 0.4,
        });
      }
    });

    // sprites por tema
    const sprites = TEMAS.map((tema) => {
      const s = document.createElement('canvas');
      s.width = s.height = 64;
      const c = s.getContext('2d');
      const [r, g, b] = tema.cor;
      const grad = c.createRadialGradient(32, 32, 0, 32, 32, 32);
      grad.addColorStop(0, `rgba(${r},${g},${b},1)`);
      grad.addColorStop(0.35, `rgba(${r},${g},${b},.55)`);
      grad.addColorStop(1, `rgba(${r},${g},${b},0)`);
      c.fillStyle = grad;
      c.fillRect(0, 0, 64, 64);
      return s;
    });

    const est = { rot: 0, zoom: 1, ox: 0, oy: 0, foco: -2, ligado: true, giro: 1 };
    let t = 0;
    let ultimo = performance.now();
    let W = 1920;
    let H = 1080;

    function projetar(p, rot, zoom, ox, oy) {
      const cos = Math.cos(rot);
      const sin = Math.sin(rot);
      const tilt = 0.17;
      const x1 = p.x * cos + p.z * sin;
      const z1 = -p.x * sin + p.z * cos;
      const y2 = p.y * Math.cos(tilt) - z1 * Math.sin(tilt);
      const z2 = p.y * Math.sin(tilt) + z1 * Math.cos(tilt);
      const depth = z2 + D;
      const k = (F0 * (H / 1080)) / Math.max(3, depth);
      let sx = W / 2 + x1 * k;
      let sy = H / 2 - y2 * k;
      sx = W / 2 + (sx - W / 2) * zoom + ox;
      sy = H / 2 + (sy - H / 2) * zoom + oy;
      return { x: sx, y: sy, k, depth };
    }

    function desenhar(dt) {
      t += dt;
      if (est.foco < 0) est.rot += dt * 0.055 * est.giro;
      ctx.clearRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'lighter';
      const foco = est.foco;
      for (let i = 0; i < pts.length; i++) {
        const p = pts[i];
        const q = projetar(p, est.rot, est.zoom, est.ox, est.oy);
        if (q.depth < 4) continue;
        const em = foco === p.g;
        const tw = 0.74 + 0.26 * Math.sin(t * 1.25 + p.fase * 6.2831853);
        const fade = Math.min(1, Math.max(0.18, 1.35 - q.depth / 58));
        ctx.globalAlpha = (em ? 0.95 : foco >= 0 ? 0.14 : 0.3) * tw * fade * p.brilho;
        const s = (em ? 10.5 : 6.2) * (q.k / 62) * est.zoom;
        ctx.drawImage(sprites[p.g], q.x - s / 2, q.y - s / 2, s, s);
      }
      ctx.globalAlpha = 1;
      ctx.globalCompositeOperation = 'source-over';
    }

    function quadro() {
      if (!est.ligado) return;
      const agora = performance.now();
      const dt = Math.min(0.05, (agora - ultimo) / 1000);
      ultimo = agora;
      desenhar(dt);
      requestAnimationFrame(quadro);
    }

    function cena(nome) {
      const [base, tema] = String(nome || 'campo').split(':');
      const idx = TEMAS.findIndex((x) => x.id === tema);
      if (base === 'campo' && idx >= 0) {
        const p = { x: 0, y: 0, z: 0 };
        TEMAS.forEach((tem, i) => {
          if (i !== idx) return;
          const ang = (i / TEMAS.length) * 6.2831853;
          p.x = Math.cos(ang) * 9;
          p.z = Math.sin(ang) * 9;
          p.y = i % 2 ? 2.1 : -2.1;
        });
        const q = projetar(p, 0, 1, 0, 0);
        const zoom = 1.75;
        const ox = -(q.x - W / 2) * (zoom - 1);
        const oy = -(q.y - H / 2) * (zoom - 1);
        gsap.to(est, { rot: 0, duration: 1.2, ease: 'power2.inOut', overwrite: 'auto' });
        gsap.to(est, { zoom, ox, oy, duration: 1.6, ease: 'power3.inOut', overwrite: 'auto' });
        gsap.to(est, { foco: idx, duration: 0.8, ease: 'power2.out', overwrite: 'auto' });
      } else {
        gsap.to(est, { zoom: 1, ox: 0, oy: 0, duration: 1.6, ease: 'power3.inOut', overwrite: 'auto' });
        gsap.to(est, { foco: -2, duration: 0.8, ease: 'power2.out', overwrite: 'auto' });
      }
    }

    function ajustar(escala = 1) {
      const dpr = 1;
      W = Math.round(1920 * escala * dpr);
      H = Math.round(1080 * escala * dpr);
      canvas.width = W;
      canvas.height = H;
      desenhar(0);
    }

    ajustar(1);
    requestAnimationFrame(quadro);

    return {
      cena,
      ajustar,
      ligar(v) {
        est.ligado = v;
        canvas.style.visibility = v ? 'visible' : 'hidden';
      },
      get ligado() {
        return est.ligado;
      },
      info: () => ({ pontos: pts.length, foco: est.foco }),
      renderizarAgora() {
        desenhar(0);
      },
    };
  }

  window.Palco3D = { criar };
})();

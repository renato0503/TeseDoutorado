/* Acesso provisorio por codigo (fase de testes, ate a nova tela de login).
 * Mostra um overlay pedindo o codigo; uma vez validado, fica salvo no
 * navegador e e enviado a API no header X-Codigo-Acesso. */
(function () {
  'use strict';

  const HASH = '023f5351b94db0bdcde8dd21da240ac75adc1fc82371c516543b25485cb900de';
  const CHAVE = 'publi_codigo_acesso';

  async function sha256(texto) {
    const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(texto));
    return Array.from(new Uint8Array(buf)).map(b => b.toString(16).padStart(2, '0')).join('');
  }

  function lerCodigo() {
    try { return localStorage.getItem(CHAVE) || ''; } catch (e) { return window.__publiCodigo || ''; }
  }

  function salvarCodigo(codigo) {
    window.__publiCodigo = codigo;
    try { localStorage.setItem(CHAVE, codigo); } catch (e) { /* modo privado */ }
  }

  async function codigoValido(codigo) {
    return !!codigo && (await sha256(codigo.trim())) === HASH;
  }

  function mostrarOverlay() {
    const ov = document.createElement('div');
    ov.id = 'acesso-overlay';
    ov.innerHTML =
      '<form id="acesso-form" autocomplete="off">' +
      '<h2>PubliCopilot</h2>' +
      '<p>Digite o código de acesso para testar a plataforma.</p>' +
      '<input id="acesso-input" type="password" inputmode="numeric" placeholder="Código de acesso" autofocus>' +
      '<div id="acesso-erro"></div>' +
      '<button type="submit">Entrar</button>' +
      '</form>';
    const st = document.createElement('style');
    st.textContent =
      '#acesso-overlay{position:fixed;inset:0;z-index:99999;display:flex;align-items:center;justify-content:center;background:rgba(10,20,25,.82);padding:16px}' +
      '#acesso-form{background:#fff;color:#111;border-radius:12px;padding:28px;width:100%;max-width:360px;box-shadow:0 20px 50px rgba(0,0,0,.35);font-family:inherit}' +
      '#acesso-form h2{margin:0 0 6px;font-size:22px}' +
      '#acesso-form p{margin:0 0 16px;color:#555;font-size:14px}' +
      '#acesso-input{width:100%;box-sizing:border-box;padding:12px;font-size:18px;letter-spacing:4px;border:1px solid #ccc;border-radius:8px;text-align:center}' +
      '#acesso-erro{min-height:18px;color:#c0392b;font-size:13px;margin:8px 0}' +
      '#acesso-form button{width:100%;padding:12px;border:0;border-radius:8px;background:#0f766e;color:#fff;font-size:16px;font-weight:600;cursor:pointer}';
    document.head.appendChild(st);
    document.body.appendChild(ov);
    const input = document.getElementById('acesso-input');
    input.focus();
    document.getElementById('acesso-form').addEventListener('submit', async (ev) => {
      ev.preventDefault();
      const codigo = input.value.trim();
      if (await codigoValido(codigo)) {
        salvarCodigo(codigo);
        ov.remove();
      } else {
        document.getElementById('acesso-erro').textContent = 'Código inválido.';
        input.select();
      }
    });
  }

  async function iniciar() {
    if (!(await codigoValido(lerCodigo()))) mostrarOverlay();
  }

  window.PubliAcesso = {
    // Chamada direta a Cloud Function: o rewrite /api/** do Firebase Hosting
    // corta requisicoes em 60s, e a geracao de edital completo pode passar disso.
    apiUrl: 'https://us-central1-publicopiloto.cloudfunctions.net/analisar_minuta',
    // Headers extras para chamadas a /api/**
    headers() {
      const c = lerCodigo();
      return c ? { 'X-Codigo-Acesso': c } : {};
    },
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar);
  else iniciar();
})();

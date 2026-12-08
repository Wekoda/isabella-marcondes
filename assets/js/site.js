(() => {
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];

  // toast
  const toast = $('.toast');
  let tt;
  const avisa = (msg) => {
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add('on');
    clearTimeout(tt);
    tt = setTimeout(() => toast.classList.remove('on'), 2200);
  };

  // menu mobile
  const mb = $('.menu-btn'), menu = $('#menu');
  if (mb && menu) {
    const set = (open) => {
      mb.setAttribute('aria-expanded', open);
      menu.classList.toggle('aberto', open);
      $('.sr', mb).textContent = open ? 'Fechar menu' : 'Abrir menu';
    };
    mb.addEventListener('click', () => set(mb.getAttribute('aria-expanded') !== 'true'));
    menu.addEventListener('click', (e) => { if (e.target.closest('a')) set(false); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') set(false); });
  }

  // projetos: filtro + vista + preview
  const lista = $('.projs');
  if (lista) {
    const chips = $$('.chip'), itens = $$('.proj', lista), vazio = $('.vazio');
    const filtra = (f, rolar) => {
      if (!chips.some((c) => c.dataset.f === f)) f = 'todos';
      chips.forEach((c) => c.setAttribute('aria-pressed', c.dataset.f === f));
      let n = 0;
      itens.forEach((it) => {
        const ok = f === 'todos' || it.dataset.tags.split(' ').includes(f);
        it.hidden = !ok; if (ok) n++;
      });
      vazio.hidden = n > 0;
      const u = new URL(location);
      f === 'todos' ? u.searchParams.delete('f') : u.searchParams.set('f', f);
      history.replaceState(null, '', u);
      if (rolar) $('#projetos').scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    };
    const troca = (fn) => (document.startViewTransition && !matchMedia('(prefers-reduced-motion: reduce)').matches) ? document.startViewTransition(fn) : fn();
    chips.forEach((c) => c.addEventListener('click', () => troca(() => filtra(c.dataset.f))));
    $$('.vazio [data-f]').forEach((b) => b.addEventListener('click', () => troca(() => filtra(b.dataset.f))));
    $$('.serv-lista a').forEach((a) => a.addEventListener('click', (e) => {
      e.preventDefault(); filtra(a.dataset.f, true);
    }));
    filtra(new URLSearchParams(location.search).get('f') || 'todos');

    const vb = $$('.vista button');
    const fino = matchMedia('(hover: hover) and (pointer: fine)').matches;
    const setV = (v) => {
      lista.dataset.v = v;
      vb.forEach((b) => b.setAttribute('aria-pressed', b.dataset.v === v));
      try { localStorage.setItem('vista', v); } catch (e) {}
    };
    let salvo = null;
    try { salvo = localStorage.getItem('vista'); } catch (e) {}
    setV(salvo || (fino && innerWidth > 900 ? 'lista' : 'grade'));
    vb.forEach((b) => b.addEventListener('click', () => troca(() => setV(b.dataset.v))));

    const pv = $('.preview');
    if (fino && pv) {
      let x = 0, y = 0, cx = 0, cy = 0, raf;
      const loop = () => {
        cx += (x - cx) * 0.18; cy += (y - cy) * 0.18;
        pv.style.left = cx + 'px'; pv.style.top = cy + 'px';
        raf = requestAnimationFrame(loop);
      };
      itens.forEach((it) => {
        it.addEventListener('mouseenter', (e) => {
          if (lista.dataset.v !== 'lista') return;
          pv.src = it.dataset.capa;
          x = cx = e.clientX + 200; y = cy = e.clientY;
          pv.classList.add('on');
          cancelAnimationFrame(raf); loop();
        });
        it.addEventListener('mousemove', (e) => { x = e.clientX + 200; y = e.clientY; });
        it.addEventListener('mouseleave', () => { pv.classList.remove('on'); cancelAnimationFrame(raf); });
      });
    }
  }

  // rostos do cartão trocando a cada 1,5s
  const rostos = $$('.marca-fig img');
  if (rostos.length > 1 && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    let ri = 0;
    setInterval(() => {
      if (document.hidden) return;
      rostos[ri].classList.toggle('on', false);
      ri = (ri + 1) % rostos.length;
      rostos[ri].classList.toggle('on', true);
    }, 1500);
  }

  // figurinhas arrastáveis
  const dica = $('.figs-dica');
  $$('.fig').forEach((f) => {
    let sx, sy, ox = 0, oy = 0;
    f.addEventListener('pointerdown', (e) => {
      f.setPointerCapture(e.pointerId);
      sx = e.clientX - ox; sy = e.clientY - oy;
      f.classList.add('pega');
      if (dica) dica.classList.add('some');
    });
    f.addEventListener('pointermove', (e) => {
      if (!f.classList.contains('pega')) return;
      ox = e.clientX - sx; oy = e.clientY - sy;
      f.style.setProperty('--x', ox + 'px'); f.style.setProperty('--y', oy + 'px');
    });
    const solta = () => f.classList.remove('pega');
    f.addEventListener('pointerup', solta);
    f.addEventListener('pointercancel', solta);
  });

  // lightbox
  const lb = $('.lightbox');
  if (lb) {
    const img = $('img', lb);
    $$('.zoom').forEach((b) => b.addEventListener('click', () => {
      const i = $('img', b);
      img.src = b.dataset.full; img.alt = i.alt;
      lb.showModal();
    }));
    lb.addEventListener('click', (e) => { if (e.target === lb || e.target === img) lb.close(); });
  }

  // copiar
  $$('.copiar').forEach((b) => b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(b.dataset.copiar); avisa('Copiado: ' + b.dataset.copiar); }
    catch (e) { avisa('Não deu para copiar. Selecione o texto ao lado.'); }
  }));

  // montador de mensagem
  const fm = $('.montador');
  if (fm) {
    const erro = $('.erro', fm);
    const t0 = Date.now();
    const dddIn = fm.elements.ddd, numIn = fm.elements.numero;
    if (dddIn && numIn) {
      dddIn.addEventListener('input', () => { dddIn.value = dddIn.value.replace(/\D/g, '').slice(0, 2); if (dddIn.value.length === 2) numIn.focus(); });
      numIn.addEventListener('input', () => { const v = numIn.value.replace(/\D/g, '').slice(0, 9); numIn.value = v.length > 4 ? v.slice(0, -4) + '-' + v.slice(-4) : v; });
    }
    fm.addEventListener('submit', (e) => {
      e.preventDefault();
      const via = e.submitter ? e.submitter.value : 'wa';
      const d = new FormData(fm);
      const nome = (d.get('nome') || '').trim();
      const nomeEl = fm.elements.nome;
      if (!nome) {
        erro.textContent = 'Escreva seu nome para eu saber com quem estou falando.';
        erro.hidden = false; nomeEl.setAttribute('aria-invalid', 'true'); nomeEl.focus();
        return;
      }
      erro.hidden = true; nomeEl.removeAttribute('aria-invalid');
      const servs = d.getAll('servico');
      const emp = (d.get('empresa') || '').trim();
      const msg = (d.get('msg') || '').trim();
      const linhas = [`Olá, Isabella! Sou ${nome}${emp ? `, da ${emp}` : ''}.`];
      if (servs.length) linhas.push(`Tenho interesse em: ${servs.join(', ')}.`);
      if (msg) linhas.push('', msg);
      linhas.push('', 'Vi seu portfólio e gostaria de conversar.');
      const texto = linhas.join('\n');
      if (via === 'direto') {
        const dddEl = fm.elements.ddd, numEl = fm.elements.numero, mailEl = fm.elements.email;
        const ddd = dddEl.value.replace(/\D/g, ''), num = numEl.value.replace(/\D/g, '');
        const email = mailEl.value.trim();
        [dddEl, numEl, mailEl].forEach((el) => el.removeAttribute('aria-invalid'));
        const falha = (el, txt) => { erro.textContent = txt; erro.hidden = false; el.setAttribute('aria-invalid', 'true'); el.focus(); };
        if (!/^[1-9][1-9]$/.test(ddd)) return falha(dddEl, 'Coloque o DDD com 2 números, por exemplo 11 ou 12.');
        if (!/^9?\d{8}$/.test(num)) return falha(numEl, 'Confira o número: são 8 ou 9 dígitos, sem o DDD.');
        if (email && !/^\S+@\S+\.\S+$/.test(email)) return falha(mailEl, 'Confira o e-mail ou deixe o campo em branco.');
        erro.hidden = true;
        const contato = `(${ddd}) ${num.slice(0, -4)}-${num.slice(-4)}`;
        const corpo = (email ? `E-mail: ${email}\n\n` : '') + msg;
        const bt = e.submitter; const rot = bt.textContent;
        bt.disabled = true; bt.textContent = 'Enviando…';
        fetch(fm.dataset.relay, { method: 'POST', body: JSON.stringify({
          nome, empresa: emp, contato, servicos: servs.join(', '), msg: corpo, site: d.get('site') || '', t: Date.now() - t0
        }) })
          .then((r) => r.json())
          .then((r) => {
            if (!r.ok) throw new Error(r.erro || 'falha');
            fm.innerHTML = `<div class="enviado" role="status" tabindex="-1"><img src="assets/img/fig-rock.webp" alt="" width="557" height="600"><h2 class="display">Mensagem enviada!</h2><p>Recebi no meu WhatsApp, ${nome.split(' ')[0]}. Respondo no WhatsApp ${contato} assim que puder.</p></div>`;
            $('.enviado', fm).focus();
          })
          .catch(() => {
            bt.disabled = false; bt.textContent = rot;
            erro.textContent = 'Não consegui enviar agora. Use o link "seu WhatsApp" logo abaixo, que abre a conversa com o texto pronto.';
            erro.hidden = false;
          });
        return;
      }
      if (via === 'email') {
        const assunto = servs.length ? `Portfólio: ${servs.join(', ')}` : 'Contato pelo portfólio';
        location.href = `mailto:${fm.dataset.email}?subject=${encodeURIComponent(assunto)}&body=${encodeURIComponent(texto)}`;
      } else {
        window.open(`https://wa.me/${fm.dataset.wa}?text=${encodeURIComponent(texto)}`, '_blank', 'noopener');
      }
    });
  }
})();

(()=>{'use strict';
 const menu=document.querySelector('#mobilemenu'), toggle=document.querySelector('#menubtn');
 function close(){menu.classList.remove('open');toggle.setAttribute('aria-expanded','false');toggle.setAttribute('aria-label','Open navigation')}
 toggle.addEventListener('click',()=>{let open=menu.classList.toggle('open');toggle.setAttribute('aria-expanded',String(open));toggle.setAttribute('aria-label',open?'Close navigation':'Open navigation')});
 menu.querySelectorAll('a').forEach(a=>a.addEventListener('click',close));document.addEventListener('keydown',e=>{if(e.key==='Escape')close()});
 for(const y of document.querySelectorAll('.year')) y.textContent=new Date().getFullYear();
 const dlg=document.querySelector('#contact-dialog');for(const b of document.querySelectorAll('[data-contact]'))b.addEventListener('click',()=>dlg.showModal());
 document.querySelectorAll('dialog [data-close]').forEach(b=>b.addEventListener('click',()=>b.closest('dialog').close()));
 document.querySelectorAll('dialog').forEach(d=>d.addEventListener('click',e=>{if(e.target===d)d.close()}));
 const filters=document.querySelectorAll('[data-filter]'), cards=document.querySelectorAll('[data-category]');
 filters.forEach(b=>b.addEventListener('click',()=>{let count=0;filters.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));cards.forEach(c=>{c.hidden=b.dataset.filter!=='all'&&c.dataset.category!==b.dataset.filter;if(!c.hidden)count++});document.querySelector('#filter-status').textContent=count+' agent concepts shown.'}));
 const agentDialog=document.querySelector('#agent-dialog');if(agentDialog)document.querySelectorAll('[data-agent]').forEach(b=>b.addEventListener('click',()=>{const c=b.closest('.agent-card');agentDialog.querySelector('h2').textContent=c.querySelector('h3').textContent;agentDialog.querySelector('.agent-desc').textContent=c.querySelector('p').textContent;agentDialog.showModal()}));
})();

/* GK3 Engage Agent 005 — sitewide launcher.
   The published agent is the single source of conversation knowledge.
   No remote script, analytics, credentials, or chat transmission added here. */
(function () {
  'use strict';
  function installEngage() {
    // Labs already has an inline V1 launcher. Keep it and its card button.
    if (document.getElementById('gk3-engage-launcher')) return;
    if (!/^https?:$/.test(location.protocol) || window.top !== window.self) return;
    if (/(^|\/)engage-agent\.html$/.test(location.pathname)) return;

    const url = new URL('/engage-agent.html', location.origin);
    url.searchParams.set('widget', '1');
    url.searchParams.set('parent', location.origin);

    const b = document.createElement('button');
    b.id = 'gk3-engage-launcher';
    b.type = 'button';
    b.textContent = 'Chat with GK3';
    b.setAttribute('aria-expanded', 'false');
    b.setAttribute('aria-controls', 'gk3-engage-frame');
    b.style.cssText = 'position:fixed;right:18px;bottom:18px;right:max(18px,env(safe-area-inset-right));bottom:max(18px,env(safe-area-inset-bottom));z-index:1000;background:#102a43;color:white;border:2px solid #d4a135;border-radius:999px;padding:12px 18px;font:650 14px system-ui;cursor:pointer;box-shadow:0 6px 25px #102a4335;line-height:1.3';

    const f = document.createElement('iframe');
    f.id = 'gk3-engage-frame';
    f.title = 'Engage Agent — GK3 website concierge';
    f.style.cssText = 'display:none;position:fixed;right:12px;bottom:76px;width:min(400px,calc(100vw - 24px));height:min(650px,calc(100vh - 100px));height:min(650px,calc(100dvh - 100px));border:0;border-radius:15px;background:white;z-index:1000;box-shadow:0 10px 45px #102a4340';
    f.referrerPolicy = 'strict-origin';

    function setOpen(open) {
      if (open && !f.getAttribute('src')) f.src = url.href;
      f.style.display = open ? 'block' : 'none';
      b.textContent = open ? 'Close chat' : 'Chat with GK3';
      b.setAttribute('aria-expanded', String(open));
      if (!open) b.focus();
    }
    b.addEventListener('click', () => setOpen(b.getAttribute('aria-expanded') !== 'true'));
    window.addEventListener('message', e => {
      if (e.source === f.contentWindow && e.origin === url.origin &&
          e.data && e.data.type === 'gk3-engage-close') setOpen(false);
    });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && b.getAttribute('aria-expanded') === 'true') setOpen(false);
    });
    document.body.append(f, b);
    const card = document.getElementById('engage-open-from-card');
    if (card) card.addEventListener('click', () => setOpen(true));
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', installEngage, { once: true });
  } else {
    installEngage();
  }
})();

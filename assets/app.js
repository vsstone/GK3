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

// Vérifie le visualiseur sur un échantillon de cellules (voir explorer/verifier_visualiseur.py).
// Usage : node explorer/site/verifier.js echantillon.json
const { chromium } = require('playwright');
const fs=require('fs');
(async () => {
  const s=JSON.parse(fs.readFileSync(process.argv[2]));
  const b = await chromium.launch(); const p = await b.newPage();
  const base='file://' + require('path').resolve(__dirname, 'index.html');
  let ok=0, ko=[];
  for (const [portee,annee,id,page,l,c,v] of s) {
    const q=new URLSearchParams({annee,portee,page}); if(portee!=='quebec') q.set('id',String(id));
    await p.goto(base+'?'+q); await p.waitForFunction(()=>document.querySelector('#feuille table'),null,{timeout:5000}).catch(()=>{});
    const shown = await p.evaluate(([l,c])=>{
      // texte sans les unités (span.u) affichées sous les numéros de colonne ou après les valeurs
      const txt=(el)=>{const k=el.cloneNode(true); k.querySelectorAll('.u').forEach(u=>u.remove()); return k.textContent.trim();};
      for (const t of document.querySelectorAll('#feuille table.form')) {
        const nums=[...t.querySelectorAll('thead tr.nums th')].map(txt);
        const ci=nums.indexOf(String(c)); if(ci<0) continue;
        for (const tr of t.querySelectorAll('tbody tr')) {
          const no=tr.querySelector('td.no'); if(!no||+no.textContent!==l) continue;
          return txt(tr.children[ci]);
        }
      }
      return null;
    },[l,c]);
    const num = shown==null?null:Number(shown.replace(/\s| | /g,'').replace('*','').replace(',','.'));
    if (num!==null && Math.abs(num-v)<0.006) ok++; else ko.push({portee,annee,id,page,l,c,v,shown});
  }
  console.log(JSON.stringify({total:s.length, ok, ko:ko.slice(0,20), nko:ko.length}));
  await b.close();
})();

/* Extrae preguntas de un PDF dentro del navegador (el archivo no sale del equipo).
   window.extraerPdf(archivo, {progreso, cancelado}) -> {formato, examen, preguntas, avisos}
   Misma lógica que tools/extraer_pdf.py, con más estilos de numeración y sin instalar nada. */
{
const PREG=[
  [/^\s*(?:QUESTION|PREGUNTA)\s*(?:N[oº°]\.?|#|:)?\s*(\d{1,4})(?:\s*(?:of|de|\/)\s*\d+)?\s*(?:[:.)-]\s*|\s+|$)(.*)$/i,false],
  [/^\s*(?:NO\.?|N[º°]\.?|Q)\s*[:#]?\s*(\d{1,4})\s*(?:[:.)-]\s*|\s+|$)(.*)$/i,false],
  [/^\s*(\d{1,4})\s*[.)]\s+(.*)$/,true]];
const OPC=/^\s*\(?([A-H])[.):](?:\s+(.*))?$/;
const RESP=/^\s*(?:Correct\s+|Suggested\s+)?(?:Answers?|Respuestas?(?:\s+correctas?)?)\s*(?:\(s\))?\s*:\s*(.*)$/i;
const EXPL=/^\s*(?:Explanation|Explicaci[oó]n|Justificaci[oó]n)(?:\s*\/\s*Reference)?\s*(?::\s*(.*)|$)/i;
const SECC=/^\s*(?:Section|Secci[oó]n|Topic|Tema)\s*(?:\d+\s*)?[:,]\s*(.*)$/i;
const CLAVE=/^\s*(?:answer\s+key|hoja\s+de\s+respuestas|clave(?:\s+de\s+respuestas)?|respuestas|soluciones)\s*:?\s*$/i;
const ELIGE=/\(\s*(?:Choose|Select|Elija|Elige|Seleccione)\s+(two|three|four|five|dos|tres|cuatro|cinco|[2-5])\b[^)]*\)/i;
const NUM={two:2,three:3,four:4,five:5,dos:2,tres:3,cuatro:4,cinco:5};
const TEMAS=[['VPN y MPLS',/\bMPLS\b|\bLDP\b|\bVRF\b|L3VPN|DMVPN|\bNHRP\b|IPsec|\bVPN\b/i],
  ['Seguridad',/\bAAA\b|TACACS|RADIUS|\bACLs?\b|access[- ]list|firewall|802\.1X|CoPP|uRPF/i],
  ['BGP',/\bBGP\b/],['OSPF',/OSPF/],['EIGRP',/EIGRP/],['IS-IS',/IS-IS/],
  ['Switching',/\bVLANs?\b|spanning[- ]tree|\bSTP\b|EtherChannel|\bLACP\b|trunk/i],
  ['Inalámbrico',/wireless|\bWLC\b|\bSSID\b|802\.11|Wi-?Fi/i],
  ['Servicios de red',/DHCP|\bNTP\b|SNMP|syslog|NetFlow|\bNAT\b|\bDNS\b|IP SLA|\bQoS\b/i],
  ['Automatización',/NETCONF|RESTCONF|YANG|\bAPI\b|\bJSON\b|Ansible|Python/i],
  ['IPv6',/IPv6/i],['Enrutamiento',/\brout(?:e|es|er|ing)\b|enrutamiento/i]];
const letras=t=>{const m=/^\s*((?:[A-H](?:\s*[,;&/]\s*|\s+(?:and|y|e)\s+|\s*))+)(?![A-Za-z])/.exec(t||'');return m?[...new Set(m[1].replace(/\b(and|y|e)\b/g,'').match(/[A-H]/g)||[])]:[]};
const norm=t=>t.replace(/\d+/g,'#').trim();
const esPreg=t=>PREG[0][0].test(t)||PREG[1][0].test(t);

/* une fragmentos de texto en renglones, de arriba abajo */
function renglones(tc,vp,U){
  const its=[];for(const i of tc.items){if(!i.str)continue;const m=U.transform(vp.transform,i.transform);
    its.push({s:i.str,x:m[4],y:m[5],w:i.width,h:Math.hypot(m[2],m[3])||i.height||10})}
  its.sort((a,b)=>a.y-b.y||a.x-b.x);const ls=[];
  for(const i of its){if(!i.s.trim())continue;const l=ls[ls.length-1];if(l&&Math.abs(l.y-i.y)<=Math.max(2,Math.min(l.h,i.h)*.35))l.p.push(i);else ls.push({y:i.y,h:i.h,p:[i]})}
  return ls.map(l=>{l.p.sort((a,b)=>a.x-b.x);let t='',fin=null;for(const i of l.p){if(fin!==null&&i.x-fin>i.h*.18&&!/\s$/.test(t)&&!/^\s/.test(i.s))t+=' ';t+=i.s;fin=i.x+i.w}
    return{y:l.y-l.h/2,t:t.replace(/\s+/g,' ').trim()}}).filter(l=>l.t)}

/* rectángulos de las imágenes de la página, en coordenadas del viewport */
async function cajas(page,vp,L){
  const ops=await page.getOperatorList(),O=L.OPS,mul=L.Util.transform,out=[];let m=vp.transform.slice();const pila=[];
  for(let k=0;k<ops.fnArray.length;k++){const f=ops.fnArray[k],a=ops.argsArray[k];
    if(f===O.save)pila.push(m);else if(f===O.restore)m=pila.pop()||m;
    else if(f===O.transform)m=mul(m,a);
    else if(f===O.paintFormXObjectBegin){pila.push(m);if(a&&a[0])m=mul(m,a[0])}
    else if(f===O.paintFormXObjectEnd)m=pila.pop()||m;
    else if(f===O.paintImageXObject||f===O.paintInlineImageXObject||f===O.paintImageMaskXObject){
      const xs=[m[4],m[4]+m[0],m[4]+m[2],m[4]+m[0]+m[2]],ys=[m[5],m[5]+m[1],m[5]+m[3],m[5]+m[1]+m[3]];
      const x=Math.max(0,Math.min(...xs)),y=Math.max(0,Math.min(...ys)),w=Math.min(vp.width,Math.max(...xs))-x,h=Math.min(vp.height,Math.max(...ys))-y;
      if(w<30||h<15||w*h>vp.width*vp.height*.9)continue;
      out.push({x,y,w,h,id:[x,y,w,h].map(n=>Math.round(n/4)).join()})}}
  return out}

function reflow(ls){const out=[];for(const l of ls){const p=out.length?out[out.length-1]:'';const ult=p.split('\n').pop();
    if(p&&ult.length>=72&&!p.endsWith(':')&&!l.includes('%')&&!/^\s*([-•+*]|\d+\.|[A-Z][\w-]*[#>(])/.test(l))out[out.length-1]=p+' '+l;else out.push(l)}
  return out.join('\n').trim()}

let lib=null;
const cargar=()=>lib||(lib=import(new URL('vendor/pdfjs/pdf.min.js',document.baseURI)).then(L=>{L.GlobalWorkerOptions.workerSrc=new URL('vendor/pdfjs/pdf.worker.min.js',document.baseURI).href;return L}).catch(e=>{lib=null;throw e}));

window.extraerPdf=async(archivo,{progreso=()=>{},cancelado=()=>false}={})=>{
  const L=await cargar();
  const tarea=L.getDocument({data:new Uint8Array(await archivo.arrayBuffer()),isEvalSupported:false,verbosity:0});
  let pdf;try{pdf=await tarea.promise}catch(e){throw new Error(e.name==='PasswordException'?'El PDF pide contraseña para abrirse. Guárdalo sin contraseña y vuelve a cargarlo.':'No se pudo abrir el PDF: '+e.message)}
  try{
    const N=pdf.numPages,abrir=async n=>{const page=await pdf.getPage(n),vp=page.getViewport({scale:1});return{page,vp,ls:renglones(await page.getTextContent(),vp,L.Util)}};
    /* muestra de páginas: lo que se repite en el mismo lugar es logo, cabecera o pie */
    const nm=Math.min(N,14),cuenta={};let conTexto=0;
    for(let k=0;k<nm;k++){const{page,vp,ls}=await abrir(1+Math.floor(k*(N-1)/Math.max(1,nm-1)));if(ls.length)conTexto++;const v=new Set();
      ls.forEach(l=>{if((l.y<vp.height*.12||l.y>vp.height*.88)&&!esPreg(l.t))v.add('t'+norm(l.t))});
      (await cajas(page,vp,L)).forEach(c=>v.add('i'+c.id));v.forEach(x=>cuenta[x]=(cuenta[x]||0)+1);page.cleanup()}
    if(!conTexto)throw new Error('Este PDF es una imagen escaneada, sin texto. Pásalo antes por un programa de OCR (reconocimiento de texto) y vuelve a cargarlo.');
    const rep=k=>nm>=4&&(cuenta[k]||0)>=nm*.4;
    /* recorrido completo: secuencia ordenada de renglones e imágenes */
    const seq=[];
    for(let n=1;n<=N;n++){if(cancelado())throw new Error('cancelado');
      const{page,vp,ls}=await abrir(n),its=[];
      ls.forEach(l=>{const borde=l.y<vp.height*.12||l.y>vp.height*.88;if(borde&&(rep('t'+norm(l.t))||/^(?:page|p[áa]gina)?\s*\d{1,4}(?:\s*(?:of|de|\/)\s*\d+)?$/i.test(l.t)))return;its.push({y:l.y,t:l.t,n})});
      const cs=(await cajas(page,vp,L)).filter(c=>!rep('i'+c.id));
      if(cs.length){const esc=1.6,v2=page.getViewport({scale:esc}),cv=document.createElement('canvas');cv.width=v2.width;cv.height=v2.height;
        await page.render({canvasContext:cv.getContext('2d'),viewport:v2}).promise;
        for(const c of cs){const r=document.createElement('canvas');r.width=Math.max(1,c.w*esc);r.height=Math.max(1,c.h*esc);r.getContext('2d').drawImage(cv,c.x*esc,c.y*esc,c.w*esc,c.h*esc,0,0,r.width,r.height);
          its.push({y:c.y+c.h/2,img:r.toDataURL('image/jpeg',.75),n});r.width=0}cv.width=0}
      its.sort((a,b)=>a.y-b.y);seq.push(...its);page.cleanup();progreso(n,N)}
    return armar(seq,archivo.name)
  }finally{tarea.destroy()}};

/* elige el estilo de numeración que da la secuencia más larga y arma las preguntas */
function armar(seq,nombre){
  const marcas=PREG.map(([re,estricto])=>{const v=[];let ult=0;seq.forEach((s,k)=>{if(!s.t)return;const m=re.exec(s.t);if(!m)return;const n=+m[1];
      if(estricto?n===ult+1:(n>ult&&n<=ult+60)||(n===1&&ult>1)||!v.length){v.push([k,n,m[2]||'']);ult=n}});return v});
  const utiles=marcas.map(v=>v.filter(([k],j)=>{const fin=v[j+1]?.[0]??seq.length;for(let i=k+1;i<fin;i++)if(seq[i].t&&(OPC.test(seq[i].t)||RESP.test(seq[i].t)))return true;return false}).length);
  const mejor=utiles.indexOf(Math.max(...utiles));
  if(!utiles[mejor])throw new Error('No se encontraron preguntas. El PDF debe traer cada pregunta numerada («Question 1», «Pregunta 1» o «1.»), opciones «A.», «B.»… y una línea «Answer:» o «Respuesta:».');
  const ini=new Map(marcas[mejor].map(([k,n,r])=>[k,[n,r]])),qs=[],clave={};let q=null,est='',enClave=false;
  seq.forEach((s,k)=>{
    if(s.t&&CLAVE.test(s.t)&&qs.length>1&&est!=='exp'){enClave=true;return}
    if(enClave){if(s.t)for(const m of s.t.matchAll(/(\d{1,4})\s*[.):\-]?\s*([A-H](?:\s*,?\s*[A-H])*)(?![A-Za-z])/g))clave[m[1]]=m[2].match(/[A-H]/g);return}
    if(ini.has(k)){const[n,r]=ini.get(k);q={n,pag:s.n,stem:[],ops:[],ans:null,exp:[],im:[],imR:[],imE:[],drag:false,secc:''};qs.push(q);est='stem';
      const tm=/^Topic\s*(\d+)\s*$/i.exec(r);if(tm)q.secc='Topic '+tm[1];else if(r.trim())q.stem.push(r.trim());return}
    if(!q)return;
    if(s.img){if(est==='ops'&&!q.ops[q.ops.length-1].im&&!q.ops[q.ops.length-1].t.length)q.ops[q.ops.length-1].im=s.img;else(est==='ans'?q.imR:est==='exp'?q.imE:q.im).push(s.img);return}
    const t=s.t;let m;
    if(est==='stem'||est==='ops'){
      if(m=RESP.exec(t)){q.ans=letras(m[1]);if(!q.ans.length&&m[1].trim())q.exp.push(m[1].trim());est='ans';return}
      if(m=EXPL.exec(t)){est='exp';if(m[1])q.exp.push(m[1]);return}
      if((m=OPC.exec(t))&&m[1]===String.fromCharCode(65+q.ops.length)){q.ops.push({id:m[1],t:m[2]?[m[2].trim()]:[],im:null});est='ops';return}
      if(est==='ops')q.ops[q.ops.length-1].t.push(t);else if(/^\s*drag\s*(?:and|&)?\s*drop/i.test(t)){q.drag=true;if(!/^\s*drag\s*(?:and|&)?\s*drop(?:\s+question)?\s*-?\s*$/i.test(t))q.stem.push(t)}else q.stem.push(t);
      return}
    if(m=EXPL.exec(t)){est='exp';if(m[1])q.exp.push(m[1]);return}
    if(est==='ans'&&(m=SECC.exec(t))){if(!/^\(?none\)?$/i.test(m[1]))q.secc=m[1].trim();return}
    q.exp.push(t)});
  const avisos=[],vistos=new Set(),reinicia=qs.some((x,i)=>i&&x.n<=qs[i-1].n);
  const out=qs.map((x,i)=>{const n=reinicia?i+1:x.n,stem=reflow(x.stem),exp=reflow(x.exp);let ans=x.ans||[];if(!ans.length&&clave[x.n])ans=clave[x.n];
    const m=ELIGE.exec(stem),pide=m?(NUM[m[1].toLowerCase()]||+m[1]):0;
    const tipo=/LAB SIMULATION|^Simulation\b/im.test(stem)?'laboratorio':x.drag||(!x.ops.length&&!ans.length)?'arrastrar':ans.length>1||pide>1?'multiple':'unica';
    const ops=x.ops.map(o=>({id:o.id,texto:reflow(o.t),...(o.im?{imagen:o.im}:{})})),ids=ops.map(o=>o.id),av=t=>avisos.push(`Pregunta ${n} (página ${x.pag}): ${t}`);
    if(tipo==='unica'||tipo==='multiple'){
      if(!ans.length)av('no se encontró la respuesta correcta');else if(ans.some(a=>!ids.includes(a)))av(`la respuesta ${ans.join('')} no está entre las opciones`);
      if(ops.length<2)av('tiene menos de 2 opciones');else if(ops.some(o=>!o.texto&&!o.imagen))av('hay una opción vacía');
      if(pide&&ans.length&&pide!==ans.length)av(`pide elegir ${pide} y la clave trae ${ans.length}`)}
    else if(!exp&&!x.imR.length&&!x.imE.length)av('no trae solución');
    if(/exhibit/i.test(stem)&&!x.im.length)av('menciona una imagen que no se detectó');
    if(!stem&&!x.im.length)av('enunciado vacío');
    vistos.add(n);const todo=stem+' '+ops.map(o=>o.texto).join(' ');
    return{id:'Q-'+String(n).padStart(4,'0'),numero:n,tipo,enunciado:stem,imagenes:x.im,opciones:ops,correctas:ans,seleccionesRequeridas:tipo==='unica'||tipo==='multiple'?pide||Math.max(1,ans.length):0,
      explicacion:exp,imagenesRespuesta:x.imR,imagenesExplicacion:x.imE,tema:x.secc||(TEMAS.find(([,re])=>re.test(todo))||['General'])[0],...(x.secc?{}:{temaInferido:true}),fuente:{archivo:nombre,pagina:x.pag}}});
  const max=Math.max(...vistos),falta=[];for(let i=1;i<=max;i++)if(!vistos.has(i))falta.push(i);
  if(falta.length)avisos.unshift(`Faltan en la numeración: ${falta.slice(0,30).join(', ')}${falta.length>30?` y ${falta.length-30} más`:''}`);
  const base=nombre.replace(/\.pdf$/i,'').trim(),cod=/\b(\d{3}-\d{3}|JN0-\d{3}|4A0-\w{3}|H\d{2}-\d{3}|(?:NSE\d|FCP|FCSS)_\w+(?:-[\d.]+)?)\b/i.exec(base);
  return{formato:'simulador-examenes/v1',examen:{codigo:cod?cod[1].toUpperCase():base.slice(0,24),titulo:base,fuente:nombre,puntajeAprobacion:80,tiempoMinutos:90},preguntas:out,avisos}}
}

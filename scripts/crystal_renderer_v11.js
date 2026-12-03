/* Deterministic orthographic rendering shared by the interactive viewer and paper. */
const CrystalScene = (() => {
  const D = CRYSTAL_DATA;
  const E = {B:{color:'#0072B2',r:.215},Li:{color:'#CC79A7',r:.29},Mg:{color:'#009E73',r:.32},Al:{color:'#E69F00',r:.30},O:{color:'#D55E00',r:.235}};
  const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0), sub=(a,b)=>a.map((x,i)=>x-b[i]), add=(a,b)=>a.map((x,i)=>x+b[i]), mul=(a,t)=>a.map(x=>x*t);
  const cart=f=>[0,1,2].map(j=>f.reduce((s,x,i)=>s+x*D.cell_ang[i][j],0));
  const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;');
  const num=x=>Number(x).toFixed(3);
  function rgb(c) {return [1,3,5].map(i=>parseInt(c.slice(i,i+2),16));}
  function tint(c,k) {return 'rgb('+rgb(c).map(x=>Math.round(k>=0?x+(255-x)*k:x*(1+k))).join(',')+')';}
  function defs(prefix) {
    return Object.entries(E).map(([el,e])=>`<radialGradient id="${prefix}${el}" cx="34%" cy="28%" r="72%" fx="28%" fy="23%"><stop offset="0" stop-color="${tint(e.color,.88)}"/><stop offset=".18" stop-color="${tint(e.color,.42)}"/><stop offset=".46" stop-color="${e.color}"/><stop offset="1" stop-color="${tint(e.color,-.58)}"/></radialGradient>`).join('');
  }
  function text(x,y,t,size=16,extra='') {return `<text x="${num(x)}" y="${num(y)}" font-family="Arial,Helvetica,sans-serif" font-size="${size}" fill="#27323c" ${extra}>${esc(t)}</text>`;}
  function line(p,q,color,width=1,extra='') {return `<path d="M${num(p[0])},${num(p[1])}L${num(q[0])},${num(q[1])}" fill="none" stroke="${color}" stroke-width="${width}" ${extra}/>`;}
  function arrow(p,q,color,width=1.8) {
    let v=sub(q,p),l=Math.hypot(...v),u=mul(v,1/l),n=[-u[1],u[0]],b=sub(q,mul(u,8));
    return line(p,q,color,width)+`<path d="M${q}L${add(b,mul(n,3.5))}L${sub(b,mul(n,3.5))}Z" fill="${color}"/>`;
  }
  function camera(az,el) {
    let a=az*Math.PI/180,e=el*Math.PI/180;
    return [[-Math.sin(a),Math.cos(a),0],[-Math.sin(e)*Math.cos(a),-Math.sin(e)*Math.sin(a),Math.cos(e)],[Math.cos(e)*Math.cos(a),Math.cos(e)*Math.sin(a),Math.sin(e)]];
  }
  function view(rect,opt={}) {
    const n=opt.n||2, scene=D.scenes[n], prefix=opt.id||'model',matrix=camera(opt.az??-56,opt.el??13);
    const atoms=scene.atoms.filter(a=>!opt.boronOnly||a.element==='B');
    const center=cart([n/2,n/2,opt.boronOnly ? .69865713 : .5]);
    const cr=p=>matrix.map(row=>dot(row,sub(p,center)));
    const raw=atoms.map(a=>cr(a.xyz));
    let xmin=Math.min(...raw.map(p=>p[0]))-.6,xmax=Math.max(...raw.map(p=>p[0]))+.6,ymin=Math.min(...raw.map(p=>p[1]))-.6,ymax=Math.max(...raw.map(p=>p[1]))+.6;
    if(!opt.boronOnly){for(let i=0;i<8;i++){let p=cr(cart([i&1?n:0,i&2?n:0,i&4?1:0]));xmin=Math.min(xmin,p[0]-.2);xmax=Math.max(xmax,p[0]+.2);ymin=Math.min(ymin,p[1]-.2);ymax=Math.max(ymax,p[1]+.2);}}
    let scale=Math.min(rect.w/(xmax-xmin),rect.h/(ymax-ymin))*(opt.zoom||1);
    const cx=rect.x+rect.w/2-scale*(xmin+xmax)/2,cy=rect.y+rect.h/2+scale*(ymin+ymax)/2;
    const project=p=>{let v=cr(p);return [cx+v[0]*scale,cy-v[1]*scale,v[2]];};
    const pp=new Map(atoms.map(a=>[a.id,project(a.xyz)]));
    let items=[],extraDefs='';
    function stroke3(p,q,c,w,extra='',bias=0) {
      let a=project(p),b=project(q);
      for(let j=0;j<12;j++){let u=add(a,mul(sub(b,a),j/12)),v=add(a,mul(sub(b,a),(j+1)/12));items.push({z:(u[2]+v[2])/2+bias,svg:line(u.slice(0,2),v.slice(0,2),c,w,extra)});}
    }
    if(opt.cell!==false&&!opt.boronOnly) {
      for(let size of n===1?[1]:[n,1]){
        const primary=size===1;
        for(let i=0;i<8;i++)for(let axis=0;axis<3;axis++)if(!(i&(1<<axis))){
          let f=[i&1?size:0,i&2?size:0,i&4?1:0],g=f.slice();g[axis]=axis===2?1:size;
          stroke3(cart(f),cart(g),primary?'#586575':'#c4cdd6',primary?1.45:.95,primary?'':'stroke-dasharray="4 3"',-.02);
        }
      }
    }
    if(opt.poly!==false&&!opt.boronOnly)for(let poly of scene.polyhedra)for(let f of poly.faces){
      const p=f.map(id=>pp.get(id));if(p.some(x=>!x))continue;
      items.push({z:p.reduce((s,x)=>s+x[2],0)/3-.01,svg:`<path d="M${p.map(x=>x.slice(0,2).map(num).join(',')).join('L')}Z" fill="#E69F00" fill-opacity=".13" stroke="#b77b16" stroke-opacity=".43" stroke-width=".65"/>`});
    }
    for(let [index,b] of scene.bonds.entries()) {
      let a=pp.get(b.i),c=pp.get(b.j);if(!a||!c)continue;
      let v=sub(c,a),len=Math.hypot(v[0],v[1]),normal=[-v[1]/(len||1),v[0]/(len||1)];
      let width=scale*(scene.atoms[b.i].element==='B'?.105:.083);
      for(let half=0;half<2;half++){
        const color=E[scene.atoms[half?b.j:b.i].element].color,id=`${prefix}bond${index}_${half}`;
        let mid=add(a,mul(v,.5)),p1=add(mid,mul(normal,width/2)),p2=sub(mid,mul(normal,width/2));
        extraDefs+=`<linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${p1[0]}" y1="${p1[1]}" x2="${p2[0]}" y2="${p2[1]}"><stop stop-color="${tint(color,-.4)}"/><stop offset=".32" stop-color="${tint(color,.25)}"/><stop offset="1" stop-color="${tint(color,-.35)}"/></linearGradient>`;
        for(let j=0;j<8;j++){
          let t=half/2+j/16,u=add(a,mul(v,t)),w=add(a,mul(v,Math.min(1,t+1/16+.004)));
          items.push({z:(u[2]+w[2])/2,svg:line(u.slice(0,2),w.slice(0,2),`url(#${id})`,width,'stroke-linecap="round"')});
        }
      }
    }
    for(let a of atoms){let p=pp.get(a.id),r=E[a.element].r*scale;
      items.push({z:p[2],svg:`<g data-atom="${a.id}" data-base="${a.base}" tabindex="0" role="button" aria-label="${a.element} site ${a.base+1}"><circle cx="${num(p[0])}" cy="${num(p[1])}" r="${num(r)}" fill="url(#${prefix}${a.element})" stroke="${tint(E[a.element].color,-.45)}" stroke-width=".35"/>${opt.labels?text(p[0],p[1]+r*.28,a.element,Math.max(9,r*.85),'text-anchor="middle" style="fill:white;font-weight:600;pointer-events:none"'):''}</g>`});
    }
    items.sort((a,b)=>a.z-b.z);
    let out=`<defs>${defs(prefix)}${extraDefs}</defs>`+items.map(x=>x.svg).join('');
    if(opt.boronOnly&&opt.cell!==false){
      let z=.69865713,vs=[[0,0,z],[1,0,z],[1,1,z],[0,1,z]].map(f=>project(cart(f)));
      out+=`<path d="M${vs.map(p=>p.slice(0,2)).join('L')}Z" fill="none" stroke="#495665" stroke-width="1.65" stroke-dasharray="6 4"/>`;
    }
    return {svg:out,project,scale,atoms,points:pp};
  }
  function axes(x,y,m,scale=27) {
    let s='';for(let [i,l] of ['a','b','c'].entries()){
      let v=i===2?[0,0,1]:mul(D.cell_ang[i],1/D.a_ang),d=[dot(m[0],v)*scale,-dot(m[1],v)*scale];
      s+=arrow([x,y],[x+d[0],y+d[1]],'#65717e',1.6)+text(x+d[0]+(d[0]<0?-10:6),y+d[1]+(d[1]<0?-4:12),i===2?'+c':l,15,'font-style="italic"');
    }return s;
  }
  function bz(rect) {
    let a=D.a_ang/D.c_ang,vertices=[[2/3,0],[1/3,1/Math.sqrt(3)],[-1/3,1/Math.sqrt(3)],[-2/3,0],[-1/3,-1/Math.sqrt(3)],[1/3,-1/Math.sqrt(3)]];
    let m=camera(-45,26),scale=Math.min(rect.w/1.55,rect.h/.92),cx=rect.x+rect.w/2,cy=rect.y+rect.h/2;
    let p=v=>[cx+dot(m[0],v)*scale,cy-dot(m[1],v)*scale],s='';
    for(let z of [-a/2,a/2])for(let i=0;i<6;i++)s+=line(p([...vertices[i],z]),p([...vertices[(i+1)%6],z]),'#7a8590',1.4);
    for(let v of vertices)s+=line(p([...v,-a/2]),p([...v,a/2]),'#7a8590',1.4);
    let nodes=[[0,0,0],[.5,1/(2*Math.sqrt(3)),0],[1/3,1/Math.sqrt(3),0],[0,0,0],[0,0,a/2],[.5,1/(2*Math.sqrt(3)),a/2],[1/3,1/Math.sqrt(3),a/2],[0,0,a/2]];
    for(let i=1;i<nodes.length;i++)s+=line(p(nodes[i-1]),p(nodes[i]),'#D55E00',2.7);
    let labels=['Γ','M','K','','A','L','H',''],offsets=[[-17,18],[8,20],[14,5],[0,0],[-17,-8],[-17,-5],[11,-10],[0,0]];
    for(let i=0;i<nodes.length;i++)if(labels[i]){let q=p(nodes[i]);s+=`<circle cx="${q[0]}" cy="${q[1]}" r="2.5" fill="#D55E00"/>`+text(q[0]+offsets[i][0],q[1]+offsets[i][1],labels[i],17);}
    return s;
  }
  function root(w,h,body,background='#ffffff',physical=false) {
    return `<svg xmlns="http://www.w3.org/2000/svg" width="${physical?'180mm':w}" height="${physical?(180*h/w)+'mm':h}" viewBox="0 0 ${w} ${h}"><rect width="${w}" height="${h}" fill="${background}"/>${body}</svg>`;
  }
  function paperSVG(az=-35,el=16) {
    let s=text(20,25,'a',19,'font-weight="bold"')+text(51,25,'Layered crystal structure',18,'font-weight="600"');
    s+=text(51,49,'P3m1 (No. 156) · 2 × 2 × 1 periodic view',14);
    let v=view({x:25,y:78,w:445,h:440},{n:2,az,el,id:'paperA'});s+=v.svg;
    // Annotate actual layer positions using the rightmost atom of each element.
    for(let [el0,label,shift] of [['Li','Li layer',0],['B','B honeycomb',0],['Mg','Mg layer',0],['Al','Al–O spacer',9]]){
      let atoms=v.atoms.filter(a=>a.element===el0),a=atoms.reduce((b,a)=>v.points.get(a.id)[0]>v.points.get(b.id)[0]?a:b),p=v.points.get(a.id),y=p[1]+shift;
      s+=line([p[0]+E[el0].r*v.scale+3,p[1]],[456,y],'#87929d',.9)+text(463,y+5,label,16,`style="fill:${E[el0].color}"`);
      if(el0==='Al')s+=text(463,y+26,'AlO6 coordination',13)+text(463,y+44,'Al–O: 1.903 / 2.086 Å',13);
    }
    s+=axes(63,502,camera(az,el),31);
    s+=text(51,552,'a = b = 2.983 Å; c = 8.541 Å',16);
    s+=text(51,575,'Solid outline: 7-atom primitive cell',13);
    s+=text(650,25,'b',19,'font-weight="bold"')+text(683,25,'Boron layer · view along c',18,'font-weight="600"');
    let b=view({x:685,y:44,w:345,h:208},{n:2,az:-90,el:90,boronOnly:true,id:'paperB'});s+=b.svg;
    s+=text(682,275,'B–B = 1.722 Å',16)+text(1017,275,'a–b plane',14,'text-anchor="end"');
    s+=text(650,325,'c',19,'font-weight="bold"')+text(683,325,'First Brillouin zone',18,'font-weight="600"');
    s+=bz({x:697,y:340,w:300,h:168});
    s+=text(850,541,'Γ–M–K–Γ–A–L–H–A',16,'text-anchor="middle"');
    s+=text(850,565,'Reciprocal coordinates: 2π/a',14,'text-anchor="middle"');
    let x=285;s+=`<defs>${defs('legend')}</defs>`;for(let [el0,e] of Object.entries(E)){s+=`<circle cx="${x}" cy="615" r="8.8" fill="url(#legend${el0})"/>`+text(x+16,621,el0,16);x+=95;}
    s+=text(20,642,'Selected B–B and Al–O links; atomic radii are illustrative.',12,'style="fill:#65717e"');
    return root(1080,654,s,'#ffffff',true);
  }
  function interactiveSVG(w,h,opt) {
    let v=view({x:w*.10,y:h*.06,w:w*.72,h:h*.83},{...opt,id:'live'}),s=v.svg;
    if(opt.cell!==false&&!opt.boronOnly){s+=axes(w*.12,h*.84,camera(opt.az,opt.el),Math.min(w,h)*.075);let length=Math.cos(opt.el*Math.PI/180)*h*.40,x=w*.87,y1=h*.68,y2=y1-length;if(Math.abs(length)>15)s+=arrow([x,y1],[x,y2],'#3b7eaa',2.3)+text(x+10,y2+5,'+c',19)+text(x+10,y2+26,'polar axis',13);}
    if(opt.dark)s=s.replaceAll('fill="#27323c"','fill="#dbe6f0"').replaceAll('#65717e','#b9c8d6').replaceAll('#586575','#a9bbc9');
    return root(w,h,s,opt.dark?'#15202d':'#f7f9fc');
  }
  return {data:D,elements:E,paperSVG,interactiveSVG,view,root};
})();

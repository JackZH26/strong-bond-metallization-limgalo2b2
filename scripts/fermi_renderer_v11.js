/* Coordinate-preserving WebGL rendering. Shading changes normals, never vertices. */
const FermiScene = (() => {
  const vertex = `
    attribute vec3 position; attribute vec3 normal;
    uniform vec3 right; uniform vec3 up; uniform vec3 eye; uniform vec2 scale;
    varying vec3 n;
    void main(){
      gl_Position=vec4(dot(position,right)*scale.x,dot(position,up)*scale.y,-dot(position,eye)*0.65,1.0);
      n=vec3(dot(normal,right),dot(normal,up),dot(normal,eye));
    }`;
  const surface = `
    precision highp float; varying vec3 n; uniform vec4 color;
    void main(){
      vec3 N=normalize(n); if(!gl_FrontFacing) N=-N;
      vec3 L=normalize(vec3(-0.45,0.65,1.0));
      vec3 F=normalize(vec3(0.8,-0.1,0.4));
      float diffuse=0.30+0.60*max(dot(N,L),0.0)+0.12*max(dot(N,F),0.0);
      float spec=0.24*pow(max(dot(N,normalize(L+vec3(0.0,0.0,1.0))),0.0),42.0);
      vec3 linear=pow(color.rgb,vec3(2.2))*diffuse+vec3(spec);
      gl_FragColor=vec4(pow(clamp(linear,0.0,1.0),vec3(1.0/2.2)),1.0);
    }`;
  const lines = `precision highp float; uniform vec4 color;void main(){gl_FragColor=color;}`;
  const decode = (s, Type) => {
    const b=atob(s), bytes=new Uint8Array(b.length);
    for(let i=0;i<b.length;i++)bytes[i]=b.charCodeAt(i);
    return new Type(bytes.buffer);
  };
  function basis(cam){
    const a=cam.az*Math.PI/180,e=cam.el*Math.PI/180;
    return {right:[-Math.sin(a),Math.cos(a),0],up:[-Math.sin(e)*Math.cos(a),-Math.sin(e)*Math.sin(a),Math.cos(e)],eye:[Math.cos(e)*Math.cos(a),Math.cos(e)*Math.sin(a),Math.sin(e)]};
  }
  function rgb(hex){return [1,3,5].map(i=>parseInt(hex.slice(i,i+2),16)/255);}
  function program(gl, fs){
    const compile=(type,code)=>{const s=gl.createShader(type);gl.shaderSource(s,code);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s;};
    const p=gl.createProgram();gl.attachShader(p,compile(gl.VERTEX_SHADER,vertex));gl.attachShader(p,compile(gl.FRAGMENT_SHADER,fs));gl.linkProgram(p);
    if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
    return {p,position:gl.getAttribLocation(p,'position'),normal:gl.getAttribLocation(p,'normal'),...Object.fromEntries(['right','up','eye','scale','color'].map(k=>[k,gl.getUniformLocation(p,k)]))};
  }
  function zoneLines(ratio){
    const points=[];
    const h=FERMI_DATA.hex_vertices;
    for(let i=0;i<6;i++){let a=h[i],b=h[(i+1)%6];
      for(const z of [-ratio/2,ratio/2])points.push(...a,z,...b,z);
      points.push(...a,-ratio/2,...a,ratio/2);
    }
    return new Float32Array(points);
  }
  function zoneRods(lines){
    // Thin enclosures retain a readable line width in high-dpi captures.
    // Their centerlines are the exact Brillouin-zone edges.
    const out=[],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],unit=a=>{const l=Math.hypot(...a);return a.map(x=>x/l);};
    for(let k=0;k<lines.length;k+=6){
      const a=Array.from(lines.slice(k,k+3)),b=Array.from(lines.slice(k+3,k+6)),d=unit(b.map((x,i)=>x-a[i])),u=unit(cross(d,Math.abs(d[2])>.9?[1,0,0]:[0,0,1])),v=cross(d,u),r=.0024;
      const ring=p=>[[-1,-1],[1,-1],[1,1],[-1,1]].map(([s,t])=>p.map((x,i)=>x+r*(s*u[i]+t*v[i]))),aa=ring(a),bb=ring(b);
      for(let i=0;i<4;i++){const j=(i+1)%4;out.push(...aa[i],...aa[j],...bb[j],...aa[i],...bb[j],...bb[i]);}
    }
    return new Float32Array(out);
  }
  class Renderer {
    constructor(canvas,panel){
      this.canvas=canvas;this.panel=panel;
      const gl=canvas.getContext('webgl',{alpha:false,antialias:true,preserveDrawingBuffer:true});
      if(!gl)throw Error('WebGL is unavailable. Open the publication PNG or enable browser graphics acceleration.');
      this.gl=gl;this.meshProgram=program(gl,surface);this.lineProgram=program(gl,lines);
      this.positions=new Float32Array(decode(panel.positions_f64,Float64Array));
      this.normals=decode(panel.normals_f32,Float32Array);
      const buffer=x=>{const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,x,gl.STATIC_DRAW);return b;};
      this.buffer=buffer;
      this.positionBuffer=buffer(this.positions);this.normalBuffer=buffer(this.normals);
      this.zone=zoneLines(panel.ratio);this.zoneBuffer=buffer(this.zone);
      this.zoneRods=zoneRods(this.zone);this.zoneSolidBuffer=buffer(this.zoneRods);
      this.wireBuffer=null;
    }
    draw(cam,options={},width=this.canvas.clientWidth,height=this.canvas.clientHeight,dpr=Math.min(devicePixelRatio||1,2)){
      const gl=this.gl,w=Math.max(1,Math.round(width*dpr)),h=Math.max(1,Math.round(height*dpr));
      this.canvas.width=w;this.canvas.height=h;gl.viewport(0,0,w,h);
      const dark=options.dark,bg=options.white?[1,1,1]:dark?[.07,.10,.14]:[.972,.980,.988];
      gl.clearColor(...bg,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
      gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.disable(gl.CULL_FACE);
      const b=basis(cam),ppu=Math.min(w/1.42,h/1.30)*.92*cam.zoom;
      const bind=(pr,buf,norm,col)=>{
        gl.useProgram(pr.p);gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.enableVertexAttribArray(pr.position);gl.vertexAttribPointer(pr.position,3,gl.FLOAT,false,0,0);
        if(pr.normal>=0){
          if(norm){gl.bindBuffer(gl.ARRAY_BUFFER,norm);gl.enableVertexAttribArray(pr.normal);gl.vertexAttribPointer(pr.normal,3,gl.FLOAT,false,0,0);}
          else{gl.disableVertexAttribArray(pr.normal);gl.vertexAttrib3f(pr.normal,0,0,1);}
        }
        for(const k of ['right','up','eye'])gl.uniform3fv(pr[k],b[k]);
        gl.uniform2f(pr.scale,2*ppu/w,2*ppu/h);gl.uniform4fv(pr.color,col);
      };
      gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
      if(options.zone!==false){
        gl.disable(gl.DEPTH_TEST);
        bind(this.lineProgram,this.zoneBuffer,null,dark?[.78,.83,.90,.20]:[.24,.31,.38,.15]);gl.drawArrays(gl.LINES,0,this.zone.length/3);
        gl.enable(gl.DEPTH_TEST);
      }
      gl.disable(gl.BLEND);
      if(options.wire){gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1,1);}
      bind(this.meshProgram,this.positionBuffer,this.normalBuffer,[...rgb(this.panel.color),1]);
      gl.drawArrays(gl.TRIANGLES,0,this.positions.length/3);gl.disable(gl.POLYGON_OFFSET_FILL);
      gl.enable(gl.BLEND);
      if(options.zone!==false){bind(this.lineProgram,this.zoneSolidBuffer,null,dark?[.70,.76,.84,.75]:[.29,.36,.42,.56]);gl.drawArrays(gl.TRIANGLES,0,this.zoneRods.length/3);}
      if(options.wire){
        if(!this.wireBuffer){const out=[];for(let k=0;k<this.positions.length;k+=9){const p=this.positions.subarray(k,k+9);for(const [a,c] of [[0,3],[3,6],[6,0]])out.push(...p.subarray(a,a+3),...p.subarray(c,c+3));}this.wireBuffer=this.buffer(new Float32Array(out));}
        bind(this.lineProgram,this.wireBuffer,null,dark?[1,1,1,.16]:[.03,.12,.18,.20]);gl.drawArrays(gl.LINES,0,this.positions.length/3*2);
      }
      gl.finish();
      return this.canvas;
    }
    destroy(){this.gl.getExtension('WEBGL_lose_context')?.loseContext();}
  }
  function axesSVG(cam,x,y,size=28,dark=false,font=12){
    const b=basis(cam),ink=dark?'#d4dfeb':'#617080';
    let s='';
    for(let i=0;i<3;i++){
      const dx=b.right[i]*size,dy=-b.up[i]*size,ang=Math.atan2(dy,dx),len=4;
      const px=x+dx,py=y+dy;
      s+=`<path d="M${x},${y} L${px},${py} M${px-len*Math.cos(ang-.5)},${py-len*Math.sin(ang-.5)} L${px},${py} L${px-len*Math.cos(ang+.5)},${py-len*Math.sin(ang+.5)}" fill="none" stroke="${ink}" stroke-width="1.1"/>`;
      const ox=i===0?-4:i===1?5:0,oy=i===0?7:i===1?-3:0;
      // Separate positioned glyphs keep subscripts stable across SVG/PDF renderers.
      const lx=x+dx*1.25+ox-font*.35,ly=y+dy*1.25+4+oy;
      s+=`<text x="${lx}" y="${ly}" fill="${ink}" font-size="${font}" font-family="Arial,Helvetica,sans-serif">k</text>`;
      s+=`<text x="${lx+font*.5}" y="${ly+font*.24}" fill="${ink}" font-size="${font*.75}" font-family="Arial,Helvetica,sans-serif">${'xyz'[i]}</text>`;
    }
    return s;
  }
  async function paperSVG(cam={az:-35,el:28,zoom:1},density=600){
    // Actual Cartesian units are scaled equally on all three axes.
    const W=1280,H=850,ppx=180/25.4*density/W;
    let body='<rect width="1280" height="850" fill="white"/>';
    const text=(x,y,t,size=21,more='')=>`<text x="${x}" y="${y}" font-family="Arial,Helvetica,sans-serif" font-size="${size}" fill="#243746" ${more}>${t}</text>`;
    const labelContext=document.createElement('canvas').getContext('2d');
    function formulaLabel(x,y,parts){
      let out='';
      for(const [value,sub] of parts){
        const size=sub?18:25;
        out+=text(x,y+(sub?5:0),value,size,'font-weight="600"');
        labelContext.font=`600 ${size}px Arial`;
        x+=labelContext.measureText(value).width;
      }
      return out;
    }
    for(let row=0;row<2;row++){
      const y=row*390;
      body+=formulaLabel(22,y+32,row===0?[
        ['LiMgAlO',false],['2',true],['B',false],['2',true],['–S2',false]
      ]:[['MgB',false],['2',true],['\u00a0reference',false]]);
      body+=text(1258,y+32,row===0?'DFT mesh: 18 × 18 × 8':'DFT mesh: 24 × 24 × 16',18,'text-anchor="end"');
      body+=`<path d="M22 ${y+48}H1258" stroke="#dde5eb" stroke-width="1"/>`;
      for(let col=0;col<3;col++){
        const i=row*3+col,p=FERMI_DATA.panels[i],x=col*426;
        const canvas=document.createElement('canvas');const renderer=new Renderer(canvas,p);
        renderer.draw(cam,{white:true,zone:true},402,296,ppx);
        const png=canvas.toDataURL('image/png');renderer.destroy();
        body+=`<image x="${x+12}" y="${y+90}" width="402" height="296" href="${png}"/>`;
        body+=text(x+22,y+79,p.panel,23,'font-weight="700"');
        body+=`<circle cx="${x+62}" cy="${y+72}" r="5.5" fill="${p.color}"/>`;
        body+=text(x+77,y+79,`Band ${p.band}`,21);
      }
    }
    // A single unbroken text run avoids CairoSVG anchoring each tspan separately.
    // E = E_F is defined in the manuscript caption and the interactive header.
    body+=text(640,810,'First Brillouin zone · Cartesian reciprocal units: 2π/a',18,'text-anchor="middle"');
    body+=text(640,837,'Band colors are categorical. Lighting does not encode energy, orbital character or superconducting gap.',15,'text-anchor="middle"');
    body+=axesSVG(cam,1215,795,27,false,17);
    return `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="180mm" height="${180*H/W}mm" viewBox="0 0 ${W} ${H}">${body}</svg>`;
  }
  return {Renderer,basis,axesSVG,paperSVG};
})();

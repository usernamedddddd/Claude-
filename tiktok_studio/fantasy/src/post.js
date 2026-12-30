// Linear HDR scene -> ambient occlusion, bloom, depth of field, grade, flash and speed lines.
import * as T from 'three';

const VS = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }';
const DEPTH = 'uniform sampler2D tD; uniform float near, far; float lin(vec2 p){ float z=texture2D(tD,p).x*2.-1.; return 2.*near*far/(far+near-z*(far-near)); }';

export class Post {
  constructor(r, w, h) {
    this.r = r; this.w = w; this.h = h;
    const rt = (a, b, o = {}) => new T.WebGLRenderTarget(a, b, { type: T.HalfFloatType, generateMipmaps: false, ...o });
    this.scene = rt(w, h, { samples: 4, depthTexture: new T.DepthTexture(w, h, T.UnsignedIntType) });
    this.ao = [rt(w >> 1, h >> 1, { type: T.UnsignedByteType }), rt(w >> 1, h >> 1, { type: T.UnsignedByteType })];
    this.b = [2, 3, 4].flatMap((k) => [rt(w >> k, h >> k), rt(w >> k, h >> k)]);
    this.cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.quad = new T.Mesh(new T.PlaneGeometry(2, 2)); this.s = new T.Scene(); this.s.add(this.quad);
    const m = (fragmentShader, u) => new T.ShaderMaterial({ vertexShader: VS, fragmentShader, depthTest: false, depthWrite: false, uniforms: Object.fromEntries(Object.entries(u).map(([k, value]) => [k, { value }])) });
    const px = new T.Vector2(1 / w, 1 / h);
    this.mAo = m(`varying vec2 v; ${DEPTH} uniform vec2 tanf; uniform float rad;
vec3 pos(vec2 p){ float d=lin(p); return vec3((p*2.-1.)*tanf*d,-d); }
void main(){ vec3 P=pos(v); if(-P.z>160.){ gl_FragColor=vec4(1.); return; } vec3 n=normalize(cross(dFdx(P),dFdy(P))); float o=0., a0=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*6.283; float R=clamp(rad/(-P.z*tanf.y),.004,.11);
 for(int i=0;i<11;i++){ float k=(float(i)+.6)/11.; float a=a0+float(i)*2.4; vec3 q=pos(v+vec2(cos(a)*tanf.y/tanf.x,sin(a))*k*R)-P; float l=dot(q,q); o+=max(dot(q,n)-.02*-P.z*.06-.012,0.)/(l+.09)*smoothstep(rad*rad*3.,rad*rad*.4,l); }
 gl_FragColor=vec4(clamp(1.-o*.21,0.,1.)); }`, { tD: this.scene.depthTexture, near: 1, far: 1, tanf: new T.Vector2(), rad: 1.25 });
    this.mAoB = m('varying vec2 v; uniform sampler2D t; uniform vec2 px; void main(){ float s=0.; for(int i=-2;i<2;i++) for(int j=-2;j<2;j++) s+=texture2D(t,v+(vec2(i,j)+.5)*px).r; gl_FragColor=vec4(s/16.); }', { t: null, px: px.clone().multiplyScalar(2) });
    this.mPick = m('varying vec2 v; uniform sampler2D t; uniform vec2 px; void main(){ vec3 c=vec3(0.); for(int i=0;i<4;i++){ vec3 s=min(texture2D(t,v+(vec2(i&1,i>>1)*2.-1.)*px).rgb,vec3(9.)); c+=s*smoothstep(.95,1.9,max(s.r,max(s.g,s.b))); } gl_FragColor=vec4(c*.25,1.); }', { t: null, px });
    this.mBlur = m('varying vec2 v; uniform sampler2D t; uniform vec2 d; void main(){ vec3 c=texture2D(t,v).rgb*.227; c+=(texture2D(t,v+d*1.385).rgb+texture2D(t,v-d*1.385).rgb)*.316; c+=(texture2D(t,v+d*3.23).rgb+texture2D(t,v-d*3.23).rgb)*.0703; gl_FragColor=vec4(c,1.); }', { t: null, d: new T.Vector2() });
    this.mOut = m(`varying vec2 v; ${DEPTH} uniform sampler2D tS,tA,b0,b1,b2; uniform vec2 px; uniform float focus, blur, exposure, flash, lines, time, sat, whip, zoomy, wipe, fade, glow; uniform vec3 flashCol;
float coc(float d){ return clamp(abs(d-focus)/d*blur-.0011,0.,.0085); }
vec3 at(vec2 p){ return min(texture2D(tS,p).rgb,vec3(14.)); }
vec3 film(vec3 x){ x*=.62; return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
float h(float n){ return fract(sin(n)*43758.5453); }
void main(){ float d=lin(v), c=coc(d); vec3 col=at(v);
 if(whip>0.||zoomy>0.){ c=0.; col=vec3(0.); float j=h(dot(gl_FragCoord.xy,vec2(12.9,78.2))); for(int i=0;i<22;i++){ float k=(float(i)+j)/22.-.5; vec2 p=whip>0.?v+vec2(k*whip*2.,0.):.5+(v-.5)*(1.+k*zoomy); p=1.-abs(1.-abs(p)); col+=at(p); } col/=22.; }
 if(c>.0007){ float w=1.; float a0=h(dot(gl_FragCoord.xy,vec2(1.3,7.7)))*.8; for(int i=0;i<18;i++){ float k=sqrt((float(i)+.5)/18.), a=a0+float(i)*2.39996; vec2 p=v+vec2(cos(a),sin(a)*px.y/px.x)*k*c; float e=lin(p), q=e<d-.5?smoothstep(0.,1.,coc(e)/c):1.; vec3 s=at(p); q*=1.+dot(s,vec3(.12)); col+=s*q; w+=q; } col/=w; }
 float ao=texture2D(tA,v).r; col*=mix(vec3(.30,.27,.36),vec3(1.),ao);
 col+=(texture2D(b0,v).rgb*.5+texture2D(b1,v).rgb*.4+texture2D(b2,v).rgb*.36)*.62;
 if(glow>0.){ float g=glow*glow; col=col*(1.+g*2.5)+vec3(1.,.78,.5)*g*g*3.2*smoothstep(1.3,.1,length(v-vec2(1.-glow*.5,.62))-glow*.5); }
 col=film(col*exposure); float l=dot(col,vec3(.2126,.7152,.0722)); col=mix(vec3(l),col,sat); col=mix(col,col*col*(3.-2.*col),.22);
 col=pow(col,vec3(1./2.2)); vec2 q=v-.5; col*=1.-dot(q,q)*.24;
 if(lines>0.){ vec2 e=vec2(q.x,q.y*px.x/px.y); float a=atan(e.y,e.x)*26., s=floor(a)+floor(time*15.)*17., f=abs(fract(a)-.5); float k=step(.62,h(s))*smoothstep(.2+.22*h(s+3.),.62,length(e))*smoothstep(.42,.05,f); col=mix(col,vec3(1.),k*lines); }
 if(wipe!=0.){ float e=wipe>0.?1.18-wipe*1.36:-.18+(-wipe)*1.36, w=wipe>0.?smoothstep(e-.16,e+.02,v.x):smoothstep(e+.16,e-.02,v.x); col=mix(col,vec3(.09,.055,.05)*(.7+.6*v.y),w); }
 col*=1.-fade*fade; col=mix(col,flashCol,flash); col+=(h(dot(gl_FragCoord.xy,vec2(12.9,78.2))+time)-.5)*.011; gl_FragColor=vec4(col,1.); }`,
      { tD: this.scene.depthTexture, tS: this.scene.texture, tA: this.ao[1].texture, b0: null, b1: null, b2: null, px, near: 1, far: 1, focus: 10, blur: 0.006, exposure: 1, flash: 0, lines: 0, time: 0, sat: 1.16, whip: 0, zoomy: 0, wipe: 0, fade: 0, glow: 0, flashCol: new T.Color('#fff') });
  }
  pass(m, target) { this.quad.material = m; this.r.setRenderTarget(target); this.r.render(this.s, this.cam); }
  render(scene, cam, o) {
    const { r, b } = this, u = this.mOut.uniforms, t = Math.tan((cam.fov * Math.PI) / 360);
    r.setRenderTarget(this.scene); r.render(scene, cam);
    for (const m of [this.mAo, this.mOut]) { m.uniforms.near.value = cam.near; m.uniforms.far.value = cam.far; }
    const auto = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
    this.mAo.uniforms.tanf.value.set(t * cam.aspect, t); this.pass(this.mAo, this.ao[0]); this.mAoB.uniforms.t.value = this.ao[0].texture; this.pass(this.mAoB, this.ao[1]);
    this.mPick.uniforms.t.value = this.scene.texture; this.pass(this.mPick, b[0]);
    for (let i = 0; i < 3; i++) {
      const [x, y] = [b[2 * i], b[2 * i + 1]], g = this.mBlur.uniforms;
      if (i) { g.t.value = b[2 * i - 2].texture; g.d.value.set(0, 0); this.pass(this.mBlur, x); }
      for (const k of [1, 2]) { g.t.value = x.texture; g.d.value.set(k / x.width, 0); this.pass(this.mBlur, y); g.t.value = y.texture; g.d.value.set(0, k / x.height); this.pass(this.mBlur, x); }
      u['b' + i].value = x.texture;
    }
    for (const [k, v] of Object.entries(o)) u[k].value = v;
    this.pass(this.mOut, null); r.shadowMap.autoUpdate = auto;
  }
}

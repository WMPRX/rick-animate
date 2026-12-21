float edgeGlow(float nv){return pow(1.-nv,3.);}
// Toon stage materials. seedValue holds a packed 24 bit colour.
vec3 lampcol(float s){return vec3(floor(s/65536.),mod(floor(s/256.),256.),mod(s,256.))/255.;}
vec3 lit(vec3 c,float nl){
    float l=smoothstep(-.05,.33,nl)*gsh;
    vec3 sh=mix(vec3(.46,.47,.74),vec3(.60,.42,.62),dawn);
    vec3 li=mix(vec3(1.10,1.07,.99),vec3(1.24,1.02,.76),dawn);
    return c*mix(sh,li,l);
}
vec3 stage(int k,vec3 P,vec3 n,float nl,float nv,float a,float grit,float high){
    vec3 c=lampcol(seedValue);
    float N1=texture(field,P.xz*.031).r,N2=texture(field,P.xz*.21+.3).g,N3=texture(field,P.xz*.9).b;
    vec3 o=c;
    if(k==90){
        float t=texture(field,(Q.xy+Q.zz*.7)*.55).g-.5;
        o=lit(c*(1.+.10*t+.05*grit),nl)+.05*high;
    }
    if(k==91){
        float g=Q.y*.9+Q.x*.35+.12*texture(field,Q.xz*vec2(.35,.05)).g;
        float r=sin(g*34.+3.*texture(field,Q.xy*vec2(.7,.12)).g);
        o=lit(c*(.93+.09*r),nl);
        if(r>.93)o*=.74;
    }
    if(k==92){
        float t=texture(field,(Q.xy+Q.zz)*.30).g-.5;
        o=lit(c*(1.+.12*t),nl);
        float h=dot(normalize(normalize(eye-P)+light),n);
        o+=vec3(.42,.44,.38)*smoothstep(.955,.965,h)*gsh*(1.-.6*storm)*smoothstep(.9,2.6,length(fwidth(n))/max(length(fwidth(P)),1e-4)*3.);
        o+=.14*edgeGlow(nv)*vec3(.8,.95,1.);
    }
    if(k==93)o=c;
    if(k==94){
        float t=texture(field,(P.xy+P.zz*.8)*.30).b;
        float u=texture(field,(P.xz+P.yy*.6)*.12).g;
        c=mix(c*vec3(.72,.80,.78),c*vec3(1.18,1.14,.92),smoothstep(.47,.53,t+.30*(u-.5)+.10*n.y));
        o=lit(c,nl+.10*n.y);
        if(t>.68)o*=1.12;
    }
    if(k==95){
        vec2 id=vec2(mod(seedValue,4.),floor(seedValue/4.));
        vec2 uv=(id+.012+.976*vec2(Q.x,1.-Q.y))/4.;
        o=lit(texture(signs,uv,-.6).rgb,max(nl,.05)+.15);
    }
    if(k==96){
        // helmet with camouflage netting
        float an=atan(Q.x,Q.z);
        float y=Q.y;
        vec2 g=vec2(an*4.6+y*7.,an*4.6-y*7.);
        vec2 d=abs(fract(g)-.5);
        float net=smoothstep(.455,.475,max(d.x,d.y));
        float t=texture(field,vec2(an*.21,y*.5)).g;
        c*=.90+.24*smoothstep(.48,.54,t);
        if(y<.205)c*=.70;
        o=lit(c,nl);
        o=mix(o,o*.52,net*(1.-smoothstep(6.,17.,length(eye-P))));
        float h=dot(normalize(normalize(eye-P)+light),n);
        o+=vec3(.30,.34,.26)*smoothstep(.952,.962,h)*(1.-.5*storm);
    }
    if(k==97){
        // tarpaulin with camouflage blobs
        float t=texture(field,Q.xz*.10+.13).r,u=texture(field,Q.zx*.13+.51).r;
        c=t>.55?c*vec3(.66,.72,.62):c;
        c=u>.60?vec3(.50,.40,.25):c;
        vec2 d=abs(fract(Q.xz*2.6)-.5);
        if(max(d.x,d.y)>.468)c*=.74;
        o=lit(c,abs(nl));
    }
    if(k==98){
        float t=texture(field,(Q.xy+Q.zz)*.4).b-.5;
        o=lit(c*(1.+.10*t),nl);
        float h=dot(normalize(normalize(eye-P)+light),n);
        o+=vec3(.36)*smoothstep(.93,.95,h)*gsh;
        o+=vec3(.10,.12,.16)*smoothstep(.55,.9,n.y);
    }
    if(k==99){
        o=lit(c*mix(.62,1.18,Q.x),.30);
    }
    if(k==100||k==101||k==102){
        vec3 g1=k==100?vec3(.355,.56,.18):k==101?vec3(.86,.67,.25):vec3(.60,.42,.255);
        vec3 g2=k==100?vec3(.48,.66,.21):k==101?vec3(.96,.79,.36):vec3(.72,.535,.33);
        vec3 g3=k==100?vec3(.70,.72,.27):k==101?vec3(.78,.55,.18):vec3(.50,.33,.20);
        c=mix(g1,g2,smoothstep(.47,.52,N2+.5*(N1-.5)));
        c=mix(c,g3,smoothstep(.60,.63,N1)*.8);
        c*=1.+.16*(N3-.5)+.10*grit;
        if(k==101){
            float row=abs(fract(P.x*.42+.10*N2)-.5);
            c*=row>.40?.80:1.;
        }
        if(k==102){
            float s=hash(floor(P.xz*2.3));
            vec2 q=fract(P.xz*2.3)-.5-(vec2(hash(floor(P.xz*2.3)+7.),s)-.5)*.6;
            if(s>.80&&length(q*vec2(1.,1.5))<.13)c=vec3(.44,.34,.28);
        }
        if(N3>.72)c*=.86;
        o=lit(c,nl);
    }
    if(k==103){
        float bw=.62;
        float i=floor(P.x/bw);
        vec2 uv=vec2(fract(P.x/bw),P.z*.16+hash(vec2(i,3.)));
        float g=sin((uv.x*2.+.8*texture(field,vec2(i*.37,P.z*.07)).g)*16.);
        c*=.86+.26*hash(vec2(i,floor(uv.y)));
        c*=.96+.05*g;
        if(uv.x<.035||fract(uv.y)<.008)c*=.42;
        o=lit(c,nl);
    }
    if(k==104){
        // masonry on any wall
        vec2 w=abs(n.x)>.6?P.zy:abs(n.y)>.6?P.xz:P.xy;
        w*=vec2(.95,1.75);
        w.x+=.5*mod(floor(w.y),2.)+.35*hash(vec2(floor(w.y),1.));
        vec2 f=fract(w);
        float s=hash(floor(w));
        c*=.82+.34*s;
        float e=min(min(f.x,1.-f.x),min(f.y,1.-f.y)*.65)+.05*(texture(field,w*.23).b-.5);
        if(e<.045)c*=.56;
        o=lit(c*(1.+.18*(texture(field,w*.31).g-.5)),nl);
    }
    if(k==105){
        float w=texture(field,P.xz*vec2(.06,.16)+vec2(tm*.012,tm*.03)).r;
        float u=texture(field,P.zx*vec2(.21,.07)+vec2(tm*.03,0.)).g;
        c=mix(vec3(.10,.40,.62),vec3(.22,.62,.78),smoothstep(.45,.56,w));
        c=mix(c,vec3(.86,.97,1.),smoothstep(.655,.665,u));
        o=lit(c,.6);
    }
    return o;
}

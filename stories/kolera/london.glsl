uniform vec4 lamp;       // warm point light: position, strength
uniform vec4 pulse;      // map ring: center x,z, radius, strength
uniform vec2 filth;      // underground leak progress, mixing in the well
void deform(inout vec3 p,inout vec3 n){}
const vec3 T[28]=vec3[](
 vec3(.150,.140,.200),vec3(.09,.36,.34),vec3(.92,.62,.20),vec3(1.,.955,.85),vec3(.86,.115,.125),
 vec3(.60,.345,.20),vec3(.330,.185,.150),vec3(.60,.585,.62),vec3(.50,.085,.16),vec3(.10,.50,.52),
 vec3(.40,.215,.52),vec3(.90,.62,.14),vec3(.165,.205,.38),vec3(.24,.70,.95),vec3(.36,.33,.09),
 vec3(.95,.88,.70),vec3(.085,.070,.105),vec3(1.,.975,.93),vec3(.96,.60,.10),vec3(.72,.86,.72),
 vec3(.86,.42,.20),vec3(1.9,1.35,.55),vec3(1.7,.22,.12),vec3(.95,.45,.50),vec3(.62,.74,.26),
 vec3(.80,.72,.62),vec3(.55,.42,.32),vec3(.47,.60,.72));
#ifdef FRAGMENT
float ln(float x,float w){float f=fwidth(x)*1.1+w;return 1.-smoothstep(w*.5,f,abs(x));}
float grid(float x,float w){float f=abs(fract(x+.5)-.5);float q=fwidth(x);return (1.-smoothstep(w*.5,w*.5+q*1.2,f))*(1.-smoothstep(.25,.7,q));}
vec3 toonLight(vec3 c,float nl,vec3 n,vec3 p){
    float key=smoothstep(-.02,.20,nl)*gS;
    vec3 sh=mix(mix(vec3(.47,.43,.69),vec3(.50,.36,.58),dawn),vec3(.44,.44,.70),storm);
    vec3 li=mix(vec3(1.13,1.06,.97),vec3(1.27,1.00,.76),dawn);
    vec3 o=c*mix(sh*(1.02+.16*n.y),li,key);
    vec3 d=lamp.xyz-p;float r=length(d);
    float w=lamp.w/(1.+.16*r*r)*sat(.35+.75*dot(n,d/max(r,.01)));
    return o+c*vec3(1.75,1.02,.42)*w;
}
vec3 plank(vec2 q,float a,float dark){
    float id=floor(q.x),h=hash(vec2(id,3.));
    float y=q.y+h*7.;
    vec3 c=mix(vec3(.62,.37,.22),vec3(.80,.53,.32),h*.7+.3*a)*dark;
    float g=sin((q.x*9.+.35*sin(y*1.7+h*9.)+.2*sin(y*4.3))*3.);
    c*=1.-.13*smoothstep(.55,.95,g);
    float j=grid(q.x,.055)+.85*grid(y*.21,.012);
    return mix(c,ink*.9,sat(j)*.86);
}
vec3 bricks(vec2 q,vec3 a,vec3 b,float g){
    vec2 t=q*vec2(1.9,4.4);t.x+=.5*mod(floor(t.y),2.);
    vec2 id=floor(t);float h=hash(id);
    vec3 c=mix(a,b,h);
    c*=.93+.16*noise(q*.13)+.10*g;
    float j=max(grid(t.x,.10),grid(t.y,.17));
    c=mix(c,mix(c*.42,ink,.35),j*(.35+.55*step(.35,noise(q*.05+.3))));
    if(h>.93)c*=1.18;
    return c;
}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){
    if(k<80)return;
    if(k>=200)k-=120;
    vec2 wall=abs(n.x)>abs(n.z)?vec2(p.z,p.y):vec2(p.x,p.y);
    if(abs(n.y)>.7)wall=p.xz;
    vec3 c=vec3(.5);
    bool raw=false;
    vec3 V=normalize(eye-p);
    if(k==80){                        // toon props, seed selects a tone
        int i=int(gV+.5);c=T[i];
        raw=i==21||i==22;
        if(i==24){float f=noise(p.xy*.06+vec2(tm*.02,-tm*.03));float sh2=smoothstep(-.35,.45,nl);col=mix(vec3(.33,.45,.13),vec3(.86,.95,.38),sat(sh2*.75+.5*(f-.35)))+.10*pow(1.-sat(dot(n,V)),2.);return;}
        if(!raw){
            c*=.96+.10*(a-.5)+.05*grit;
            float hi=pow(sat(dot(normalize(V+light),n)),i==2||i==20||i<2?22.:40.);
            float rm=pow(1.-sat(dot(n,V)),3.);
            c=toonLight(c,nl,n,p);
            c+=(i==2||i==20?.55:i<2||i==18||i==13?.32:.06)*smoothstep(.45,.6,hi)*gS+rm*.16*mix(vec3(.6,.7,1.),vec3(1.2,.75,.4),dawn);
            col=c;return;
        }
        col=c;return;
    }
    if(k==90){                        // cobbles with ink joints and a wet sheen
        vec2 q=p.xz*vec2(1.35,1.9);q.x+=.5*mod(floor(q.y),2.);
        q+=.10*vec2(noise(p.xz*.11),noise(p.zx*.12));
        vec2 id=floor(q),f=fract(q)-.5;
        float h=hash(id);
        float d=max(abs(f.x)*1.0,abs(f.y)*1.02);d=mix(d,length(f)*.86,.35);
        c=mix(vec3(.36,.33,.42),vec3(.56,.51,.55),h);
        c*=.86+.3*noise(p.xz*.018);
        float w=fwidth(q.y);
        float j=smoothstep(.40-w,.47,d)*(1.-smoothstep(.5,1.4,w));
        float bev=smoothstep(.40,.26,d)*smoothstep(-.1,.4,f.y-f.x*.4);
        c+=.055*bev;
        c=toonLight(c,nl,n,p);
        float wet=smoothstep(.50,.62,noise(p.xz*.021+.37));
        vec3 r=reflect(-V,normalize(n+vec3(.10*(h-.5),0.,.10*(hash(id+7.)-.5))));
        float sp=pow(sat(dot(r,light)),9.);
        c+=(sp*vec3(1.3,.62,.30)*mix(.25,1.,dawn)*(1.-storm)+sp*vec3(.35,.55,1.1)*storm)*(.18+.75*wet)*gS;
        vec3 dl=normalize(lamp.xyz-p);c+=lamp.w*vec3(1.4,.72,.22)*pow(sat(dot(r,dl)),14.)*(.2+wet)*.8;
        c=mix(c,ink*.8,j*.84);
        col=c;return;
    }
    if(k==91){
        int s=int(gV+.01);
        vec3 A=s==0?vec3(.66,.44,.27):s==1?vec3(.62,.23,.19):s==2?vec3(.36,.30,.38):s==3?vec3(.74,.52,.36):vec3(.50,.24,.27);
        c=bricks(wall,A*.82,A*1.12,grit);
        c*=mix(.72,1.,smoothstep(0.,3.4,mod(p.y+400.,200.)));
    }
    if(k==92){                        // dressed stone
        vec2 t=wall*vec2(.62,1.25);t.x+=.5*mod(floor(t.y),2.);
        float h=hash(floor(t));
        c=mix(vec3(.62,.60,.66),vec3(.80,.76,.76),h)*(.92+.2*(a-.5)+.12*grit);
        c=mix(c,ink,max(grid(t.x,.035),grid(t.y,.05))*.75);
    }
    if(k==93)c=plank(gV<.5?wall*vec2(1.7,1.):wall.yx*vec2(1.7,1.),a,gV==.25||gV==.75?.62:1.);
    if(k==94){                        // glass: 0 night-dark, 1 lamp lit
        float s=smoothstep(.02,.0,abs(fract((wall.x+wall.y*.8)*.55)-.5)-.10);
        if(gV>.5){col=mix(vec3(1.35,.72,.20),vec3(1.75,1.25,.60),sat(.5+gQ.y*.6))*(.85+.2*noise(wall*.2));return;}
        c=mix(vec3(.13,.17,.29),vec3(.30,.40,.55),s*.5)+.25*dawn*vec3(.9,.42,.25)*sat(p.y*.06);
        col=c*mix(1.,.72,storm);return;
    }
    if(k==95){                        // art atlas
        c=texture(art,gQ.xy,-.7).rgb;c=pow(c,vec3(1.45))*1.12+.015;
        if(gQ.z>0.){                   // the map answers to the pulse uniform
            float d=length(p.xz-pulse.xy);
            float ring=smoothstep(.05,.0,abs(d-pulse.z)-.018*pulse.z)+.35*smoothstep(pulse.z,pulse.z*.2,d);
            c=toonLight(c,nl,n,p);
            c=mix(c,vec3(1.35,.13,.09),sat(ring*pulse.w)*.72);
            col=c;return;
        }
    }
    if(k==96){                        // damask wallpaper over a wood dado
        vec2 q=wall*vec2(1.25,.9);q.x+=.5*mod(floor(q.y),2.);vec2 f=fract(q)-.5;
        float s=int(gV)==0?0.:1.;
        vec3 A=s<.5?vec3(.14,.34,.36):vec3(.56,.13,.17),B=s<.5?vec3(.22,.46,.44):vec3(.70,.22,.21);
        float m=length(f*vec2(1.3,.9))+.09*sin(atan(f.x,f.y)*6.);
        c=mix(A,B,1.-smoothstep(.27,.29,m));c=mix(c,A,1.-smoothstep(.13,.15,m));
        c*=.92+.2*a;
    }
    if(k==97){                        // chequered floor
        vec2 q=p.xz*.62;float h=mod(floor(q.x)+floor(q.y),2.);
        c=mix(vec3(.20,.29,.36),vec3(.86,.80,.70),h)*(.9+.2*a);
        c=mix(c,ink,max(grid(q.x,.022),grid(q.y,.022))*.8);
        c=toonLight(c,nl,n,p);
        vec3 r=reflect(-V,n);c+=.20*pow(sat(dot(r,light)),18.)*vec3(1.2,.9,.55)*gS;
        col=c;return;
    }
    if(k==98){                        // earth section: pebbled strata, inked
        float y=mod(p.y+400.,200.);if(y>100.)y-=200.;
        float wv=.22*sin(p.x*.7)+.12*sin(p.x*1.9+1.);
        float yy=y+wv;
        c=yy>-1.1?vec3(.46,.31,.25):yy>-3.2?vec3(.60,.37,.22):yy>-5.4?vec3(.70,.48,.28):yy>-7.6?vec3(.44,.32,.30):vec3(.34,.27,.33);
        float e=min(min(abs(yy+1.1),abs(yy+3.2)),min(abs(yy+5.4),abs(yy+7.6)));
        c*=.90+.24*(noise(p.xy*.09)-.3)+.16*grit;
        vec2 q=p.xy*1.25+3.*vec2(noise(floor(p.xy)*.03),noise(p.yx*.02));vec2 id=floor(q);
        vec2 f=fract(q)-.5-.28*vec2(hash(id)-.5,hash(id+3.)-.5);float h=hash(id+9.);
        float r=length(f*vec2(1.,1.35))-.10-.16*h;
        if(h>.52){c=mix(c,c*1.32+.05,1.-smoothstep(-.02,.0,r));c=mix(c,ink,smoothstep(.028,.012,abs(r)));}
        c=mix(c,ink,.8*smoothstep(.055,.025,e));
        // the leak: filth creeps from the cesspit wall to the well shaft
        float u=(p.x+3.1)/3.9;                         // 0 at the pit, 1 at the well
        float path=-4.55-1.25*u+.20*sin(p.x*3.1)+.09*sin(p.x*7.3+1.);
        float wide=.34+.13*sin(p.x*4.1)+.10*noise(p.xy*.1+tm*.02);
        float inside=smoothstep(wide,wide-.10,abs(y-path));
        if(p.z>-3.&&u>-.06&&u<filth.x*1.12){
            float fl=noise(vec2(p.x*.13-tm*.085,p.y*.35));
            vec3 g=mix(vec3(.17,.15,.03),vec3(.48,.50,.10),smoothstep(.40,.62,fl));
            c=mix(c,g*1.25,inside);c=mix(c,ink,.7*smoothstep(.05,.0,abs(abs(y-path)-wide)));
        }
    }
    if(k==99){                        // liquid: seed 0 clean, 1 filth, 2 well that turns
        float mx=gV<.5?0.:gV<1.5?1.:filth.y*smoothstep(1.4,-.6,p.x-.9+1.2*(noise(p.xy*.08+tm*.03)-.5)-2.4*(filth.y-.5));
        vec2 q=abs(n.y)>.6?p.xz:p.xy;
        float f=noise(q*.10+vec2(tm*.03,-tm*.05)),g=sin((q.y+.10*sin(q.x*3.+tm*2.)+f)*9.);
        vec3 A=mix(vec3(.05,.36,.62),vec3(.22,.74,.95),f+.12*g);
        vec3 B=mix(vec3(.15,.13,.03),vec3(.47,.46,.10),smoothstep(.35,.7,f+.10*g));
        c=mix(A,B,sat(mx));c+=.35*smoothstep(.90,.97,g)*(1.-.6*mx);
        col=c*mix(.92,1.1,gS)*mix(1.,.72,storm)+c*lamp.w*.25;return;
    }
    if(k==100){                       // slate roof
        vec2 q=vec2(abs(n.x)>abs(n.z)?p.z:p.x,p.y)*vec2(1.6,2.6);q.x+=.5*mod(floor(q.y),2.);
        c=mix(vec3(.24,.23,.34),vec3(.36,.33,.45),hash(floor(q)));
        c=mix(c,ink,max(grid(q.x,.05),grid(q.y,.12))*.7);
    }
    if(k==101){                       // copper vat with rivets
        float y=gQ.y;c=mix(vec3(.62,.27,.13),vec3(.95,.52,.25),.5+.5*sat(nl));
        float b=abs(fract(y*.55)-.5);if(b<.07)c=vec3(.95,.66,.26);
        float hi=pow(sat(dot(normalize(V+light),n)),14.);c+=.55*smoothstep(.4,.6,hi);
    }
    if(k==102){                       // flames
        float f=noise(vec2(p.x*.3+p.z*.2,p.y*.22-tm*.42));
        col=mix(vec3(1.9,.55,.07),vec3(2.3,1.75,.60),smoothstep(.35,.65,f));return;
    }
    if(k==103){                       // carved panelling
        vec2 q=wall*vec2(.55,.42);vec2 f=abs(fract(q)-.5);
        c=vec3(.42,.215,.145)*(.85+.3*a)*(1.+.08*sin(wall.y*21.+3.*sin(wall.x*2.)));
        float m=max(f.x,f.y*1.02);
        c=mix(c,c*1.35,smoothstep(.34,.33,m));
        c=mix(c,ink,.8*(smoothstep(.022,.008,abs(m-.34))+smoothstep(.022,.008,abs(m-.40))+smoothstep(.485,.495,m)));
    }
    if(k==104){c=vec3(.50,.45,.46)*(.85+.3*noise(p.xz*.1))+.03*grit;c=mix(c,ink,max(grid(p.z*.55,.03),grid(p.x*.7,.0))*.7);}
    col=toonLight(c,nl,n,p);
}
#else
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){}
#endif

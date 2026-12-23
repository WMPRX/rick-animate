    // --- El Arabasi: story surfaces. season: 0 spring 1 summer 2 autumn 3 winter
    int S=int(season+.5);
    float f1=texture(field,p.xz*.045+p.y*.03).g,f2=texture(field,p.xz*.21).b,f3=texture(field,p.zx*.9).b;
    if(k==120){                       // sand. seed 1 uses the prop's own coordinates
        vec3 q=gV>.5?gQ:p;
        float w=texture(field,q.xz*.05+q.y*.04).g,g=texture(field,q.xz*1.5+q.y*1.1).b-.5,g2=texture(field,q.zx*.42).b-.5;
        float rip=sin((q.x*.8+q.z*1.7+q.y*2.2)*(gV>.5?26.:7.)+w*22.);
        c=mix(vec3(.80,.56,.30),vec3(1.02,.80,.47),sat(.5+1.6*g2+.8*(w-.5)))*(1.+.055*rip+.42*g);
        vec2 cell=q.xz*(gV>.5?95.:46.)+q.y*31.;float h=hash(floor(cell));
        float fw=max(fwidth(cell.x),fwidth(cell.y)),near2=1.-smoothstep(.5,1.6,fw);
        c*=1.-.34*near2*step(.90,h);c+=near2*step(.965,h)*vec3(.34,.29,.18);
        if(S==3&&gV<.5)c=mix(c,vec3(.90,.94,1.06),smoothstep(.50,.62,n.y*.6+w*.55));
    }
    if(k==121){                       // packed road with ruts and pebbles
        c=mix(vec3(.58,.45,.36),vec3(.74,.60,.47),sat(.5+2.2*(f1-.5)+1.3*(f2-.5)));
        float rut=exp(-sq((p.z+.02+.05*sin(p.x*.7))*7.));
        c*=1.-.30*rut*(.7+.6*f2);
        vec2 q=p.xz*vec2(3.1,3.4),id=floor(q),r=vec2(hash(id),hash(id+17.))*.6-.3;
        float d=length((fract(q)-.5-r)*vec2(1.,1.35)),sz=.07+.12*hash(id+5.),fw=fwidth(q.x)+fwidth(q.y);
        if(hash(id+3.)>.60){float e=smoothstep(sz+.05+fw,sz+.03,d),b=smoothstep(sz+fw*.5,sz-.02,d);c=mix(c,ink,.62*e*(1.-smoothstep(.5,1.5,fw)));c=mix(c,mix(vec3(.56,.52,.54),vec3(.80,.74,.70),hash(id+9.)),b);}
        float crack=abs(texture(field,p.xz*.032+.6).g-.5);c=mix(c,ink,.45*smoothstep(.0065,.001,crack));
        c*=1.+.30*(f3-.5);
        if(S==3){float sn=smoothstep(.40,.50,f1+.25*(f2-.5)+.10*sat(abs(p.z)-.8)-.22*rut);c=mix(c,vec3(.86,.90,1.04),sn);}
        if(S==2){vec2 u=p.xz*2.1,j=floor(u);vec2 o2=vec2(hash(j+2.),hash(j+8.))*.7-.35;float l=length((fract(u)-.5-o2)*vec2(1.,1.9));if(hash(j)>.62&&l<.13)c=l>.10?ink*1.2:mix(vec3(.86,.32,.10),vec3(.98,.68,.14),hash(j+4.));}
    }
    if(k==122||k==123){               // painted grass and foliage
        vec3 A=S==0?vec3(.30,.52,.20):S==1?vec3(.55,.56,.18):S==2?vec3(.62,.42,.16):vec3(.74,.80,.93);
        vec3 B=S==0?vec3(.58,.78,.30):S==1?vec3(.86,.80,.34):S==2?vec3(.88,.62,.24):vec3(.98,1.,1.06);
        if(k==123){
            A=S==0?vec3(.17,.42,.20):S==1?vec3(.16,.38,.16):S==2?vec3(.70,.24,.09):vec3(.62,.70,.86);
            B=S==0?vec3(.50,.76,.30):S==1?vec3(.42,.62,.22):S==2?vec3(1.,.62,.16):vec3(.98,1.,1.06);
            vec2 q=vec2(p.x+p.z,p.y)*2.3;float l=texture(field,q*.045).b,l2=texture(field,q*.16+.4).b;
            float t2=smoothstep(.44,.56,l+.35*(l2-.5)+.10*n.y);
            c=mix(A,B,t2);c=mix(c,ink,.42*smoothstep(.035,.008,abs(l+.35*(l2-.5)+.10*n.y-.47)));
            if(S==0&&hash(floor(q*4.))>.955)c=vec3(1.,.80,.86);
        }else{
            float br=texture(field,p.xz*vec2(.34,.07)+p.y*.2).b;
            c=mix(A,B,sat(.45+1.9*(f1-.5)+1.7*(br-.5)));
            c*=.90+.22*f3;
            float edge=abs(texture(field,p.xz*.026).g-.5);c=mix(c,A*.55,.35*smoothstep(.012,.003,edge));
        }
    }
    if(k==124){                       // old plaster with bricks showing through
        float w=texture(field,wall*.052+.2).g,g=texture(field,wall*.33).b;
        c=mix(vec3(.88,.76,.55),vec3(.99,.91,.72),sat(.5+2.*(w-.5)+1.1*(g-.5)));
        float gap=w+.20*(g-.5);
        if(gap<.375){c=bricks(wall*1.05,vec3(.56,.22,.16),vec3(.80,.40,.27),grit);}
        c=mix(c,ink,.8*smoothstep(.012,.004,abs(gap-.375)));
        float cr=abs(texture(field,wall*.045+.71).g-.5);c=mix(c,ink,.38*smoothstep(.005,.001,cr));
        c*=mix(.70,1.,smoothstep(0.,1.6,mod(p.y+800.,200.)));
        float drip=texture(field,vec2(wall.x*.5,.3)).b;c*=1.-.16*smoothstep(.52,.62,drip)*smoothstep(1.4,3.6,mod(p.y+800.,200.));
    }
    if(k==125){                       // enamelled metal: scratches, chips and rust in the prop's own space
        c=T[int(gV+.5)];
        vec2 q=vec2(gQ.x+gQ.z*.8,gQ.y);
        float w=texture(field,q*.13+.15).g,g=texture(field,q*.95).b,s2=texture(field,q*vec2(.16,2.3)+.37).b;
        c*=.90+.34*(w-.5)+.26*(g-.5)+.10;
        c=mix(c,c*1.5+.10,.55*smoothstep(.635,.66,s2));
        float chip=w*.55+g*.45;
        float rust=smoothstep(.600,.612,chip);
        c=mix(c,mix(vec3(.42,.19,.10),vec3(.70,.36,.16),g),rust);
        c=mix(c,ink,.55*smoothstep(.010,.003,abs(chip-.600)));
        vec3 col0=toonLight(c,nl,n,p);
        float hi=pow(sat(dot(normalize(V+light),n)),26.),rm=pow(1.-sat(dot(n,V)),3.);
        col=col0+.55*smoothstep(.40,.55,hi)*gS*(1.-rust)+rm*.22*mix(vec3(.7,.8,1.),vec3(1.3,.8,.4),dawn)+shine*T[int(gV+.5)];
        return;
    }
    if(k==126){                       // burlap
        vec2 q=vec2(gQ.x+gQ.z,gQ.y)*vec2(15.,17.),f=abs(fract(q)-.5),id=floor(q);
        float over=mod(id.x+id.y,2.),fw=max(fwidth(q.x),fwidth(q.y)),keep=1.-smoothstep(.25,.9,fw);
        c=mix(vec3(.66,.47,.27),vec3(.84,.66,.42),texture(field,gQ.xy*.2).g);
        c*=1.+keep*(.20*(over-.5)-.42*smoothstep(.36,.5,max(f.x,f.y)))+.22*(texture(field,gQ.xy*1.3).b-.5);
    }
    if(k==127){                       // far mountains
        float w=texture(field,wall*.016).g,h=p.y+7.*(w-.5);
        c=mix(vec3(.38,.42,.64),vec3(.56,.60,.80),sat(.5+3.*(w-.5)));
        c=mix(c,vec3(.95,.97,1.08),smoothstep(S==3?6.:15.5,S==3?7.:16.3,h));
    }
    if(k==128){                       // cut through the ground, seed darkens the back of the pit
        float y=mod(p.y+1000.,200.)-200.,w=texture(field,wall*.028).g-.5,g=texture(field,wall*.45).b-.5;
        float yy=y+1.1*w;
        c=yy>-1.0?vec3(.36,.24,.17):yy>-3.4?vec3(.66,.42,.25):yy>-6.2?vec3(.78,.55,.33):vec3(.52,.36,.34);
        float ed=min(min(abs(yy+1.),abs(yy+3.4)),abs(yy+6.2));c=mix(c,ink,.7*smoothstep(.06,.02,ed));
        c*=1.+.5*g+.045*sin(yy*17.);
        vec2 q=wall*1.15,id=floor(q),o2=vec2(hash(id),hash(id+11.))*.5-.25;float d=length((fract(q)-.5-o2)*vec2(1.,1.4)),sz=.08+.13*hash(id+4.);
        if(hash(id+2.)>.66){if(d<sz+.035)c=ink;if(d<sz)c=mix(vec3(.50,.47,.52),vec3(.76,.72,.72),hash(id+6.))*(1.+.7*g);}
        c*=mix(1.,.50,gV);
    }
    if(k==129){                       // stage for the explanation
        float r=length(p.xz);
        if(gV>.5){col=mix(vec3(.045,.022,.085),vec3(.16,.07,.26),sat(.5-.04*mod(p.y+1000.,200.)+.5*(noise(wall*.02)-.5)))+.02*grit;return;}
        c=mix(vec3(.30,.17,.44),vec3(.13,.07,.22),smoothstep(1.,9.,r));
        c*=1.+.35*(f2-.5)+.25*(f3-.5);
        c=mix(c,ink*.6,.6*smoothstep(.05,.02,abs(fract(r*.5)-.5)*2.));
        c+=vec3(1.,.72,.34)*.42*exp(-sq(r/3.1));
    }
    if(k==130){                       // barrier stripes along the prop's own length, chipped paint
        float s=step(.5,fract(gQ.z*.62));c=mix(vec3(.86,.10,.12),vec3(.98,.94,.86),s);
        float g=texture(field,gQ.zy*.8).b;c*=.88+.26*g;c=mix(c,vec3(.44,.30,.24),smoothstep(.60,.62,g));
    }
    if(k==132){                       // clay roof tiles
        vec2 q=vec2(abs(n.x)>abs(n.z)?p.z:p.x,p.y)*vec2(2.6,3.4);q.x+=.5*mod(floor(q.y),2.);
        vec2 f=fract(q)-.5;c=mix(vec3(.62,.22,.14),vec3(.92,.42,.24),hash(floor(q)))*(.78+.5*sqrt(sat(.25-f.x*f.x))*1.6);
        c*=1.+.3*(texture(field,wall*.4).b-.5);
        c=mix(c,ink,.75*smoothstep(.38,.48,max(abs(f.x),f.y*-1.)));
        if(S==3)c=mix(c,vec3(.92,.95,1.06),smoothstep(.36,.44,texture(field,wall*.05).g+.10*f.y));
    }
    if(k==133){                       // bark and rough timber
        vec2 q=vec2(gQ.x*1.0+gQ.z,gQ.y);float g=texture(field,vec2(q.x*1.3,q.y*.10)).b,w=texture(field,q*.12).g;
        c=mix(vec3(.36,.22,.15),vec3(.66,.44,.27),sat(.5+2.4*(g-.5)+(w-.5)));c=mix(c,ink,.6*smoothstep(.05,.01,abs(g-.42)));
    }
    if(k==134){                       // polished floor for the party room
        c=plank(p.xz*vec2(1.5,1.),a,1.);c=toonLight(c,nl,n,p);col=c;return;
    }
    if(k!=120&&k!=121&&k!=122&&k!=123&&k!=132&&S==3&&n.y>.6&&k>=90&&k<128)c=mix(c,vec3(.92,.95,1.06),smoothstep(.34,.42,f1+.1*f2));

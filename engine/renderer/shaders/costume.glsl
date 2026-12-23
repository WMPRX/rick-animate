vec3 expression(vec2 p,vec3 c,float who){
    vec2 q=vec2(abs(p.x),p.y);
    bool mayor=who==4.;
    bool scared=mood==2;
    bool squint=mood==3;
    bool shut=mood==5;
    float side=sign(p.x);
    vec2 delta=q-vec2(.136,-.057);
    float brow=scared?.104:.077;
    float slant=(who==5.||mayor||who==3.)?.025:-.015;
    if(bar(q,vec2(.082,brow-slant),vec2(.207,brow+slant-.016*side))<.016)c=ink;
    if(squint){
        if(abs(abs(delta.y)-(.038-.47*delta.x))<.018&&abs(delta.x)<.074)c=ink;
    }else if(shut){
        if(abs(delta.y+.02-2.*sq(delta.x))<.015&&abs(delta.x)<.07)c=ink;
    }else if(scared||who==6.){
        float r=length(delta);
        if(r<.092)c=ink;
        if(r<.071)c=vec3(1.);
        if(length(delta+vec2(.025*side,-.013))<.028)c=ink;
    }else{
        float y=delta.y+.019*side*delta.x;
        if((length(delta*vec2(1.,.64))<.039&&y<.014)||bar(delta,vec2(-.067,.006),vec2(.067,.016))<.014)c=ink;
    }
    if(squint){
        if(length((p+vec2(0.,.268))*vec2(.72,1.))<.073)c=ink;
        if(length((p+vec2(0.,.268))*vec2(.72,1.))<.055&&abs(p.y+.268)>.009&&mod(q.x+.026,.059)>.012)c=vec3(.99);
    }else if(scared||who==5.){
        float talk=mayor?.026*cos(sec*32.):0.;
        vec2 d=(p+vec2(0.,.273))*vec2(mayor?.67:1.04,1.);
        float r=(who==5.?.04:.08)+talk;
        if(length(d)<r)c=ink;
        if(length(d)<r*.86&&length(d-vec2(0.,-.039))<r*.57)c=vec3(.88,.24,.31);
    }else{
        float h=p.y+(mayor||who==10.?.267:.222)-.179*p.x;
        if(who==3.||who==8.||who==9.){
            if(q.x<.067&&abs(h+2.7*sq(q.x))<.015)c=ink;
        }else{
        if(q.x<.107&&h<.014&&h>3.8*sq(p.x)-.049)c=ink;
        if(q.x<.068&&h<-.003&&h>3.8*sq(p.x)-.029)c=vec3(1.);
    }
    }
    if(mayor||who==5.||who==10.){
        vec2 d=q-vec2(.076,-.169);
        float must=length(vec2(d.x*.61,d.y+.25*d.x+.018*sin(q.x*20.)));
        if(must<(mayor?.043:.036))c=ink+vec3(.112,.051,.035)*smoothstep(.72,.88,fract(q.x*28.));
    }
    if((mayor||who==8.)&&scared&&p.x>.241){
        vec2 d=p-vec2(.302,.019+.046*sin(sec*8.));
        float r=length(d*vec2(1.,.58))+.24*d.y;
        if(r<.047)c=ink;
        if(r<.036)c=vec3(.34,.79,1.);
        if(length(d-vec2(-.008,-.019))<.012)c=vec3(1.);
    }
    return c;
}
vec3 clothes(float who){
    vec3 coal=vec3(.123,.125,.246),blue=vec3(.194,.62,.919),milk=vec3(1.,.964,.886);
    vec3 red=vec3(.959,.109,.145);
    vec3 c=who==3.?vec3(.047,.543,.538):who==4.?blue:who==5.?coal:who==6.||who==7.?milk:
        who==8.?red:who==9.?vec3(.974,.57,.058):who==10.?vec3(.05,.655,.568):vec3(.641,.244,.735);
    if(k==5){
        if(who==4.){
            c=mix(blue,milk,smoothstep(.04,.08,sin(39.*Q.x+3.*Q.z)));
            if(Q.y<.084||abs(Q.y-.89+.46*abs(Q.x))<.029)c=coal;
        }
        else{
            if(Q.y<.129)c=coal;
            if(who==5.||who==6.){
                if(Q.y>.38+2.01*abs(Q.x)&&Q.z>0.)c=who==6.?coal:milk;
                if(abs(Q.x)<.032&&Q.y>.45)c=red;
            }
            if(who==3.&&abs(Q.x)>.188)c=vec3(.18,.216,.349);
            if(who==3.&&abs(abs(Q.x)-.21)<.008&&fract(Q.y*13.)>.28)c=gold;
            if(Q.y>.83&&who>=9.)c=milk;
            if(who==7.&&abs(Q.x)<.175&&abs(Q.y-.35)<.136)c=vec3(.774,.834,.948);
        }
        if(who>=9.)c*=1.+.065*sin(44.*Q.x)*sin(44.*Q.y)+.046*cos(22.*Q.y);
        if(abs(Q.y-.108)<.006&&fract(Q.x*24.)>.29)c=milk;
        if(Q.z>0.){
            if(abs(Q.x)<.015)c=coal;
            if(length(vec2(Q.x-.049,mod(Q.y+.014,.211)-.105))<.032)c=gold;
            if(abs(abs(Q.x)-.212)<.083&&abs(Q.y-.392)<.015)c=ink;
        }
    }else if(k==6){
        if(who==4.)c=mix(blue,milk,step(0.,sin(38.*Q.x+3.*Q.y)));
        if(who==3.){
            c=vec3(.411,.147,.084)+.048*sin(atan(Q.x,Q.z)*18.);
            if(Q.z>.42)c=vec3(.324,.114,.068);
            if(abs(Q.y-.29)<.012)c=gold;
        }
        if(who==12.)c=red+.06*sin(Q.y*86.);
        if(who==10.)c=Q.y<.269?vec3(.88,.514,.119):coal;
        if(who==11.&&Q.y<.34)c=coal;
        if(who==9.)c=vec3(.758,.342,.101);
        if(who==7.)c=milk+.031*sin(81.*Q.x);
    }else if(k==7){
        c=(who==3.)?vec3(.976,.698,.373):milk;
        if(who==4.&&length(Q)<.84&&abs(Q.y-.21)<.018)c=blue;
        if(who==9.)c=vec3(.353,.135,.081);
        if(who==10.)c=coal;
        if(who==11.)c=vec3(.418,.163,.505);
    }
    return c;
}


// --- Victorian cast: solid ink eyes, heavy brows, lid lines. Styles coat, apron and gown.
vec3 sohoFace(vec2 p,vec3 c){
    vec3 I=palette[slot+7],L=palette[slot+8];
    float side=sign(p.x);
    float fr=fract(palette[slot].y);
    vec2 gz=fr>.05?vec2(floor(fr*10.)-5.,floor(mod(fr*100.,10.))-5.)*vec2(.0105,.0095):vec2(0.);
    vec2 q=vec2(abs(p.x),p.y);
    vec2 e=q-vec2(.150,-.012);
    vec2 g=vec2(gz.x*side,gz.y);
    if(mood==13)mood=side>0.?5:1;                 // wink: one closed lid, same smile
    bool big=mood==2||mood==8||mood==12;
    // brows
    float by=.128,sl=.0,cv=1.1;
    if(mood==1){by=.142;sl=-.04;}
    if(mood==2){by=.178;sl=-.10;}
    if(mood==3){by=.128;sl=-.16;}
    if(mood==4){by=.096;sl=.42;cv=.2;}
    if(mood==6||mood==10){by=.128;sl=-.46;cv=.1;}
    if(mood==7){by=side>0.?.158:.098;sl=side>0.?-.08:.22;}
    if(mood==8){by=.192;sl=-.34;}
    if(mood==11){by=.092;sl=.34;cv=.1;}
    if(mood==12){by=.172;sl=-.44;cv=.1;}
    float yb=e.y-by-sl*e.x+cv*sq(e.x);
    float th=.024*(1.-3.6*sq(e.x/.17));
    if(abs(e.x)<.085&&abs(yb)<th)c=I;
    // eyes
    if(mood==3||mood==5){
        float s3=mood==3?-1.:1.;
        if(abs(e.y+.004+s3*(4.2*sq(e.x)-.016))<.0125&&abs(e.x)<.068)c=I;
    }else if(mood==11){
        if(abs(abs(e.y+.004)-.52*(e.x+.052))<.013&&abs(e.x)<.058)c=I;
    }else if(big){
        float r=length(e*vec2(1.,.94)),R=mood==8?.104:.088;
        if(r<R)c=I;
        if(r<R-.0165)c=vec3(1.);
        if(length(e-g*1.25)<(mood==8?.021:.032))c=I;
    }else{
        vec2 u=(e-g)*vec2(1.,.80);
        float lid=mood==4?.012-.30*e.x*1.:mood==7?.010:mood==10?.004:.047;
        if(mood==4)lid=.020+.34*e.x;
        if(length(u)<.0415&&e.y-g.y*.3<lid)c=I;
        if(length(u-vec2(-.012*side,.014))<.0105&&e.y<lid-.008)c=vec3(1.);
        if(mood!=1&&abs(e.y-g.y*.3-lid)<.0095&&abs(e.x)<.071)c=I;
        if(mood==10&&abs(e.y+.056-2.2*sq(e.x))<.006&&abs(e.x)<.052)c=mix(c,I,.6);
    }
    // nose hint
    if(abs(p.x-.012-.10*(p.y+.075))<.0075&&abs(p.y+.082)<.026)c=mix(c,I,.75);
    // mouth
    vec2 u=p+vec2(0.,.205);
    if(mood==3){
        float top=u.y-.052-.5*sq(u.x);
        float low=length(u*vec2(.86,1.)-vec2(0.,.03));
        if(top<0.&&low<.128)c=L;
        if(top<-.014&&low<.112){c=vec3(.42,.06,.12);if(length(u+vec2(0.,.078))<.060)c=vec3(.95,.40,.44);if(top>-.042)c=vec3(1.);}
    }else if(mood==2){
        float r=length((u+vec2(0.,.016))*vec2(1.12,1.));
        if(r<.052)c=L; if(r<.037)c=vec3(.42,.06,.12);
    }else if(mood==8){
        float r=length((u+vec2(0.,.040))*vec2(1.,.80));
        if(r<.086)c=L; if(r<.070){c=vec3(.36,.05,.11);if(u.y<-.078)c=vec3(.93,.38,.43);}
    }else if(mood==9){
        float o=.012+.040*abs(sin(sec*13.)*sin(sec*7.7+1.));
        float r=length(u*vec2(.052/.074,.052/o));
        if(r<.052)c=L; if(r<.034&&o>.026)c=vec3(.42,.06,.12);
    }else if(mood==1||mood==5){
        if(abs(u.y+.020-4.*sq(u.x))<.0105&&abs(u.x)<.092)c=L;
    }else if(mood==7){
        if(abs(u.y+.004-.32*u.x-2.*sq(u.x))<.0105&&u.x>-.06&&u.x<.096)c=L;
    }else if(mood==6){
        if(abs(u.y-.006+4.6*sq(u.x))<.0105&&abs(u.x)<.074)c=L;
    }else if(mood==12){
        if(abs(u.y+.012-.019*sin(u.x*74.+sec*5.))<.0115&&abs(u.x)<.086)c=L;
    }else if(mood==10||mood==11){
        if(abs(u.y+.004-.013*sin(u.x*62.))<.0105&&abs(u.x)<.084)c=L;
    }else if(abs(u.y+.004*cos(u.x*30.))<.0105&&abs(u.x)<(mood==4?.056:.047))c=L;
    // sweat and sickness
    if(mood==8||mood==10||mood==12){
        for(int i=0;i<3;i++){
            float f=float(i),ph=fract(sec*.55+f*.37);
            vec2 d=p-vec2(i==1?-.315:.27+.05*f,.23-.09*f-.12*ph);
            float r=length(d*vec2(1.,.72))+.30*d.y;
            if(r<.031)c=ink; if(r<.021)c=vec3(.55,.86,1.02);
        }
    }
    return c;
}
vec3 sohoClothes(float who){
    vec3 base=palette[slot+2],trim=palette[slot+3],tie=palette[slot+6];
    if(k==6){
        float str=sin(atan(Q.x,Q.z)*17.+7.*Q.y);
        return palette[slot+4]*(1.+.22*smoothstep(.72,.96,str))+vec3(.05,.04,.06)*smoothstep(.72,.96,str);
    }
    if(k==7)return Q.z>8.?trim:base;
    vec3 c=base;
    float ax=abs(Q.x),front=step(0.,Q.z);
    if(who==17.){
        float open=.055+.30*sat(Q.y-.36);
        if(front>0.){
            if(ax<open&&Q.y>.30){
                c=trim;                                  // waistcoat
                if(ax<.23*(Q.y-.64)/.4)c=vec3(1.,.985,.94);
                if(ax<.009&&Q.y<.66)c*=.45;
                if(length(vec2(Q.x,mod(Q.y,.105)-.052))<.017&&Q.y<.66)c=gold;
            }
            float lap=ax-open;
            if(lap>-.012&&lap<.010&&Q.y>.28)c=ink;
            if(lap>=.010&&lap<.085*sat((Q.y-.30)*4.)){c=base*.74;}
            if(abs(lap-.085*sat((Q.y-.30)*4.))<.006&&Q.y>.33)c=ink;
            if(ax<.008&&Q.y<.30)c=ink;
            if(length(vec2(ax-.10,mod(Q.y+.02,.16)-.08))<.020&&Q.y<.27&&Q.y>-.1)c=gold;
            if(abs(Q.y-.22-.2*(ax-.24))<.010&&ax>.17&&ax<.31)c=ink;
            vec2 b=vec2(ax,Q.y-.955);                    // bow tie
            if(b.x<.125&&abs(b.y)<.020+.34*b.x)c=ink;
            if(b.x<.112&&abs(b.y)<.008+.32*b.x)c=tie;
            if(length(b)<.031)c=tie*.7;
        }
        if(front<1.&&ax<.007&&Q.y<.45)c=ink;
    }else if(who==18.){
        if(Q.y>.10&&Q.y<.84&&ax<.245&&front>0.)c=trim;    // leather apron
        if(front>0.&&abs(max(ax/.245,abs(Q.y-.47)/.37)-1.)<.035)c=ink;
        if(front>0.&&Q.y>.80&&abs(ax-.17)<.026)c=trim*.8;
        if(abs(Q.y-.36)<.022)c=trim*.55;
        if(front>0.&&abs(Q.y-.24)<.008&&ax<.15)c=ink;
        if(front>0.&&ax<.008&&Q.y>.84)c=ink;
        if(Q.y<.075)c*=.6;
    }else{
        if(front>0.&&ax<.19+.10*sat(.5-Q.y)&&Q.y<.66)c=trim; // white apron
        if(front>0.&&abs(ax-.19-.10*sat(.5-Q.y))<.007&&Q.y<.66)c=ink;
        if(abs(Q.y-.44)<.030)c=trim*.92;
        if(abs(abs(Q.y-.44)-.034)<.006)c=ink;
        if(Q.y>.90-.35*ax)c=tie;
        if(abs(Q.y-.90+.35*ax)<.009)c=ink;
        c*=1.-.10*smoothstep(.75,.95,sin(atan(Q.x,Q.z)*15.))*step(Q.y,.40);
    }
    return c;
}
vec3 beanFace(vec2 p,vec3 c,float who){
    float side=sign(p.x);
    vec2 q=vec2(abs(p.x),p.y);
    vec3 eyeInk=palette[slot+7], lips=palette[slot+8];
    vec2 e=q-vec2(.148,-.014);
    bool worried=mood==2||mood==6;
    float slope=worried?-.38:mood==4?.43:.19;
    if(bar(e,vec2(-.076,.125-.076*slope),vec2(.074,.125+.074*slope))<.015)c=eyeInk;
    if(mood==5||mood==3){
        if(abs((mood==3?abs(e.y):e.y)-.018+.46*e.x)<.014&&abs(e.x)<.07)c=eyeInk;
    }else{
        float d=length(e*vec2(1.,.91));
        if(worried||who==14.||who==15.){
            if(d<.094)c=eyeInk;
            if(d<.071)c=vec3(1.);
        }
        vec2 pupil=e+vec2(.011*side,.008);
        if(length(pupil*vec2(1.,.78))<.047)c=eyeInk;
        if(length(pupil-vec2(-.009*side,.024))<.014)c=vec3(1.);
        if(mood==4||(!worried&&who!=16.&&mood!=1)){
            float y=e.y-.018-slope*e.x;
            if(y>0.&&d<.103)c=palette[slot+1];
            if(abs(y)<.014&&abs(e.x)<.093)c=eyeInk;
        }
    }
    if(who==14.){
        if(length((p+vec2(0.,.079))*vec2(.8,1.))<.032)c=lips;
        if(length((p+vec2(0.,.079))*vec2(.8,1.))<.021)c=vec3(.93,.52,.27);
        if(length(vec2(mod(q.x-.007,.038)-.019,q.y+.108+.011*cos(85.*q.x)))<.009&&abs(q.x-.268)<.054)c=vec3(.71,.248,.126);
    }
    if(who==15.&&bar(p,vec2(.005,-.044),vec2(-.013,-.106))<.009)c=lips;
    if(mood==2||mood==3){
        if(length((p+vec2(0.,.199))*vec2(1.,.84))<.061)c=lips;
    }else if(mood==1||mood==5){
        float y=p.y+.17-.065*p.x;
        if(who==14.){
            if(abs(y+.044-4.*q.x*q.x)<.013&&q.x<.108)c=lips;
        }else{
            if(q.x<.143&&y<.014&&y>4.65*q.x*q.x-.084)c=lips;
            if(y<-.009&&y>4.65*q.x*q.x-.059)c=vec3(1.);
        }
    }else if(q.x<.087&&abs(p.y+.195+(mood==6?3.:0.)*q.x*q.x)<.012)c=lips;
    return c;
}
vec3 beanClothes(float who){
    if(who>=17.)return sohoClothes(who);
    vec3 base=palette[slot+2],trim=palette[slot+3];
    if(k==6){
        if(who==14.)return palette[slot+5]*(.7+.3*smoothstep(.03,.07,abs(sin(atan(Q.x,Q.z)*9.))));
        return palette[slot+4]+vec3(.24,.16,.13)*smoothstep(.15,.43,Q.y)*smoothstep(.13,.5,Q.z);
    }
    if(k==7){
        vec3 c=palette[slot+5]+.16*smoothstep(.05,.4,Q.x);
        if(abs(Q.x+.161)<.06&&Q.z>.27)c=abs(Q.x+.161)>.045?ink:vec3(1.,.94,.76);
        if(abs(Q.y-.288)<.005)c+=.25;
        return c;
    }
    if(who==13.){
        if(Q.z>0.){
            vec2 d=Q.xy-vec2(0.,.701);
            if(length(d)<.145)base=vec3(1.,.92,.74);
            if(length(d)<.124&&abs(d.y+.031)>.012&&abs(d.y+.081)>.008)base=trim;
        }
        if(Q.y<.122)base*=.54;
        if(Q.y>.87&&abs(Q.x)>.21)base=vec3(1.,.89,.69);
    }else if(who==14.){
        base*=.94+.06*smoothstep(.015,.042,abs(sin(Q.y*16.)));
        if(Q.y>.85||Q.y<.10)base=trim;
        if(Q.z>0.&&abs(Q.x)<.014)base=ink;
        if(Q.z>0.&&abs(abs(Q.x)-.222)<.077 && abs(Q.y-.40-.75*(abs(Q.x)-.22))<.017)base=ink;
        if(Q.z>.2&&length(vec2(Q.x-.149,Q.y-.688))<.052)base=trim;
    }else if(who==15.){
        if(abs(Q.x+.68*(Q.y-.88))<.061)base=vec3(.98,.874,.691);
        float sash=abs(Q.x-.52*(Q.y-.55));
        if(sash<.102)base=sash<.079?trim:ink;
        if(Q.y<.175)base=vec3(.708,.255,.128);
        if(Q.y<.15&&abs(Q.x)<.084&&Q.z>0.)base=trim;
    }
    if(who==16.&&(Q.y<.122||Q.y>.9))base=trim;
    return base;
}

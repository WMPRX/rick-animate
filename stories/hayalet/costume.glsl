// Faces and uniforms for the Hayalet Ordu cast.
vec3 expression(vec2 p,vec3 c,float who){return c;}
vec3 clothes(float who){return palette[slot+2];}
vec3 heroFace(vec2 p,vec3 c){
    // 0 neutral 1 smile 2 surprised 3 squint 4 determined 5 blink 6 sad 7 talk 8 grit 9 wink 10 laugh 11 deadpan
    float s=p.x<0.?-1.:1.;
    vec2 q=vec2(abs(p.x),p.y);
    vec3 I=ink;
    vec2 e=q-vec2(.158,-.015);
    bool shut=fract(tm*.29+float(slot)*.0173)<.03&&mood!=2&&mood!=8;
    bool arc=mood==5||mood==10||(mood==9&&s>0.);
    float by=.135,sl=0.;
    if(mood==1){by=.15;sl=-.05;}
    if(mood==2){by=.215;sl=-.16;}
    if(mood==3){by=.10;sl=.42;}
    if(mood==4){by=.105;sl=.40;}
    if(mood==6){by=.15;sl=-.42;}
    if(mood==8){by=.15;sl=-.34;}
    if(mood==7){by=.14;sl=-.14;}
    if(mood==9){by=s>0.?.115:.19;}
    if(mood==10){by=.16;sl=-.12;}
    if(mood==11){by=s>0.?.125:.108;sl=.05;}
    if(bar(e,vec2(-.082,by-.082*sl),vec2(.082,by+.082*sl))<.0185)c=I;
    if(mood==3){
        if(abs(abs(e.y)-.052*(1.-(e.x+.07)/.14)*1.)<.016&&abs(e.x)<.075)c=I;
    }else if(arc){
        if(abs(e.y-.03+7.*e.x*e.x)<.017&&abs(e.x)<.075)c=I;
    }else if(shut){
        if(abs(e.y+3.*e.x*e.x-.01)<.014&&abs(e.x)<.07)c=I;
    }else if(mood==2||mood==8){
        float r=length(e);
        if(r<.108)c=I;
        if(r<.087)c=vec3(1.);
        vec2 j=vec2(.006*sin(tm*31.),.005*cos(tm*27.));
        if(length(e+j)<.034)c=I;
    }else{
        float r=length(e*vec2(1.28,1.));
        if(r<.068)c=I;
        if(length(e-vec2(-.016*s,.028))<.0155)c=vec3(1.);
        if(mood==4||mood==11||mood==0){
            float lid=mood==4?.022+.35*e.x:.016;
            if(e.y>lid&&r<.075)c=palette[slot+1];
            if(abs(e.y-lid)<.0125&&abs(e.x)<.077)c=I;
        }
    }
    // mouths
    float x=p.x,y=p.y+.215;
    if(mood==1||mood==9){
        float m=y+.012-1.9*x*x-.10*x;
        if(abs(m)<.0155&&abs(x-.015)<.115)c=I;
    }else if(mood==2){
        if(length(vec2(x,y+.035)*vec2(1.1,.85))<.062)c=I;
        if(length(vec2(x,y+.063)*vec2(1.1,1.3))<.036)c=vec3(.86,.29,.31);
    }else if(mood==7){
        float o=.022+.026*abs(sin(tm*13.)*cos(tm*7.3));
        if(length(vec2(x*.62,y+.01))<o+.014)c=I;
        if(length(vec2(x*.62,y+.02))<o-.006)c=vec3(.86,.29,.31);
    }else if(mood==3||mood==8){
        vec2 d=abs(vec2(x,y+.012));
        float b=max(d.x-.098,d.y-.041);
        if(b<.016)c=I;
        if(b<0.&&abs(y+.012)>.007&&mod(x+.12,.049)>.010)c=vec3(1.);
    }else if(mood==10||mood==5){
        float m=y+.0-3.2*x*x;
        if(y<.035&&m>-.105&&abs(x)<.155)c=I;
        if(y<.012&&m>-.080&&abs(x)<.135)c=y>-.018?vec3(1.):vec3(.86,.29,.31);
    }else if(mood==6){
        if(abs(y+.015+2.4*x*x)<.015&&abs(x)<.09)c=I;
    }else{
        if(abs(y+.004-.10*x)<.0145&&abs(x)<.062)c=I;
    }
    return c;
}
vec3 beanClothes(float who){
    vec3 base=palette[slot+2],trim=palette[slot+3];
    if(k!=5)return palette[slot+4];
    float X=Q.x,Y=Q.y,A=abs(X);
    bool f=Q.z>0.;
    vec3 dark=base*.62;
    if(who==17.){
        // US field jacket: collar, shoulder straps, belt, buckle, pockets, buttons
        if(f&&A<.012&&Y<.9)base=dark;
        if(f&&Y>.86-.0*A&&Y>1.02-.75*A&&A<.24)base=palette[slot+1]*vec3(.90,.88,.80);
        if(f&&abs(Y-(1.02-.75*A))<.014&&A<.25)base=ink;
        if(abs(A-.215)<.030&&Y>.26)base=abs(A-.215)>.021?ink:trim*vec3(.80,.78,.66);
        if(f&&A<.21&&Y<.70){
            if(abs(A-.112)<.066&&abs(Y-.585)<.062){base=dark*1.18;if(abs(abs(A-.112)-.060)<.007||abs(Y-.533)<.007||abs(Y-.606)<.006)base=ink;}
        }
        if(f&&length(vec2(X,mod(Y+.02,.155)-.078))<.017&&Y>.30&&Y<.86)base=vec3(.95,.82,.45);
        if(abs(Y-.235)<.050)base=abs(Y-.235)>.040?ink:trim*vec3(.86,.82,.66);
        if(f&&A<.060&&abs(Y-.235)<.055)base=(A<.036&&abs(Y-.235)<.030)?trim*.6:vec3(.93,.90,.80);
        if(A>.10&&A<.19&&f&&abs(Y-.17)<.075)base=abs(Y-.17)>.064||A<.108||A>.182?ink:trim*vec3(.70,.70,.52);
        if(Y<.035)base=dark;
    }else if(who==18.){
        if(f&&A<.012)base=dark;
        if(f&&Y>.80&&A<.24&&Y>1.04-.95*A&&Y<1.2)base=A<.13?dark:trim;
        if(f&&length(vec2(A-.085,mod(Y+.01,.14)-.07))<.017&&Y>.30&&Y<.80)base=vec3(.95,.80,.36);
        if(abs(Y-.225)<.048)base=abs(Y-.225)>.039?ink:vec3(.17,.14,.17);
        if(f&&A<.056&&abs(Y-.225)<.050)base=A<.034&&abs(Y-.225)<.028?vec3(.3,.25,.2):vec3(.93,.80,.42);
        if(f&&palette[slot].z==8.){
            if(length(vec2(X,Y-.82))<.045)base=vec3(.10,.10,.12);
            if(abs(X-.20)<.065&&abs(Y-.62)<.022)base=mod(X*40.,2.)<1.?vec3(.86,.2,.2):vec3(.95,.8,.36);
        }
    }else if(who==19.){
        if(f&&Y>.62&&A<.10)base=trim;
        if(f&&abs(A-.10)<.008&&Y>.62)base=ink;
        if(Y<.30)base=vec3(.36,.28,.24);
        if(abs(Y-.30)<.012)base=ink;
        if(abs(A-.20)<.024&&Y>.29)base=abs(A-.20)>.016?ink:vec3(.42,.29,.19);
    }else if(who==20.){
        if(f&&A<.17&&Y<.80)base=trim;
        if(f&&abs(A-.17)<.008&&Y<.80)base=ink;
        if(f&&abs(Y-.80)<.008&&A<.17)base=ink;
        if(length(fract(vec2(X,Y)*9.)-.5)<.13&&!(f&&A<.18&&Y<.81))base=vec3(1.,.93,.80);
    }
    // the glossy vertical streak from the reference look
    if(f&&abs(X+.245)<.011&&Y>.42&&Y<.86)base=mix(base,vec3(1.),.62);
    if(f&&abs(X+.245)<.011&&Y>.33&&Y<.385)base=mix(base,vec3(1.),.62);
    return base;
}

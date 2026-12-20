uniform vec4 fracture;
uniform vec3 pressure;
void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){
 if(k==40){
    float sh=clamp((col.r-.19)*1.55,0.,1.);
    vec2 st=p.xz;
    vec3 F=texture(field,st*vec2(.037,.12)).rgb;
    float mist=smoothstep(.52,.86,F.x+.14*F.y);
    vec3 ice=mix(vec3(.26,.65,.84),vec3(.74,.93,1.08),.14+.77*mist);
    float gl=pow(max(0.,dot(reflect(normalize(p-eye),n),light)),14.);
    ice+=vec3(1.,.60,.27)*gl*(.37+.42*F.y);
    ice+=.072*(F.z-.5)+.095*(a-.5);
    ice+=.14*pow(1.-abs(dot(normalize(eye-p),n)),3.);
    col=ice*mix(vec3(.41,.49,.78),vec3(1.),sh);
    vec2 z=st-fracture.xy;
    float l=length(z);
    if(l<4.75 && fracture.z>0.){
        float ang=atan(z.y,z.x);
        float phi=ang*1.75+.35*sin(ang*4.)+.115*abs(fract(l*2.)-.5)+.08*sin(l*7.+ang*3.)+.13*sin(l*3.);
        float edge=abs(fract(phi)-.5)*l;
        float ray=fracture.z*(3.3+.65*sin(ang*7.)+.23*sin(ang*3.));
        float thin=.013+.016*(1.-l/4.);
        if(l<ray){
           if(edge<thin*2.3)col=vec3(.85,1.1,1.14);
           if(edge<thin)col=vec3(.016,.137,.255);
           if(abs(fract(phi*2.+l*.49)-.5)*l<.015&&edge<.15)col=vec3(.07,.28,.46);
        }
        float d=l-fracture.w*(1.+.082*cos(7.*ang)+.05*sin(13.*ang)+.037*sin(17.*ang));
        if(fracture.w>0. && d<.105){
            float wave=sin(18.*l+3.*sin(5.*ang)-sec*7.+3.*F.y+1.4*sin(z.x*12.+z.y*17.-sec*2.)+.5*grit);
            col=vec3(.89,1.18,1.24);
            if(d<0.)col=vec3(.18,.61,.84);
            if(d<-.09)col=mix(vec3(.014,.075,.184),vec3(.02,.45,.63),.13+.49*F.y+.175*wave)+.24*smoothstep(.94,1.,wave)*F.x;
        }
    }
    if(pressure.x>0.){
       float d=length(vec2(abs(st.x)-.22,(st.y-.11)*.54));
       if(pressure.y>0.)d=length(vec2(st.x,st.y*.46))*.41;
       vec3 c=pressure.y>0.?vec3(.07,1.3,.75):vec3(1.55,.19,.02);
       col=mix(col,c,pressure.x*(1.-smoothstep(.116,.42,d))*.91);
       if(abs(d-.34-.04*sin(6.*tm))<.014)col=mix(col,c,pressure.x);
    }
 }
 if(k==80)col=vec3(1.16,.51,.068)*(.72+.26*nl+.13*sin(135.*(p.x+p.y+p.z)));
 if(k==81)col=mix(vec3(.19,.66,.87),vec3(1.,1.1,1.24),smoothstep(-.15,.9,n.y));
 if(k==82)col=vec3(.96,1.01,1.12)*(.85+.17*nl);
 if(k==83)col=vec3(1.15,.63,.06)*(.82+.21*nl);
 if(k==84)col=vec3(1.38,.14,.04);
 if(k==85)col=vec3(.08,1.1,.66);
}

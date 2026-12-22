in vec2 uv;
out vec4 color;
uniform sampler2D source;
uniform float focus,blur,weight;
uniform vec2 texel;
uniform float mipOffset;
void main(){
    vec4 center=textureLod(source,uv,0.);
    vec3 c=center.rgb;
    float R=blur*min(.02,.0063*abs(1.-focus/max(.02,center.a)));
    vec2 bokeh=vec2(1.777778,1.)*R;

    if(R>.0016){
        vec2 a=bokeh*.51;
        vec2 b=vec2(a.x,-a.y);
        float lv=max(0.,log2(R/texel.y*.62+.01));
        c=mix(c,(textureLod(source,uv+a,lv).rgb+textureLod(source,uv-a,lv).rgb+textureLod(source,uv+b,lv).rgb+textureLod(source,uv-b,lv).rgb)*.25,.85);
    }
    if(inkLines>0.){
        // Inverse view depth is linear across a plane, so only true silhouettes respond.
        vec3 f0=-basis[2];
        float d0=1./max(.05,center.a*dot(ray(uv),f0));
        float s=0.;
        for(int i=0;i<4;i++){
            float an=.785398*float(i);
            vec2 o=vec2(cos(an),sin(an))*texel*inkLines;
            vec2 u1=uv+o,u2=uv-o;
            float a1=1./max(.05,textureLod(source,u1,0.).a*dot(ray(u1),f0));
            float a2=1./max(.05,textureLod(source,u2,0.).a*dot(ray(u2),f0));
            s=max(s,(a1+a2-2.*d0)/d0);
            s=max(s,-(a1+a2-2.*d0)/d0*.8);
        }
        float e=smoothstep(.035,.10,s)*(1.-smoothstep(16.,58.,center.a))*(1.-smoothstep(.0016,.0060,R));
        c=mix(c,ink*mix(vec3(1.),grade.rgb,.5*grade.a),e*.86);
    }
    vec3 glow=textureLod(source,uv,4.).rgb;
    c+=.26*max(vec3(0.),glow-.85)+vec3(.52,.19,.04)*max(0.,glow.r-1.1);
    vec3 d=ray(uv);
    float l=length(d-sun);
    c+=gold*(.122*exp(-l*5.)+.093*exp(-abs(d.y-sun.y)*98.-l*4.));
    c+=flash*gold*.047;
    c+=dawn*vec3(1.,.456,.117)*.115*exp(-abs(d.y-.05)*4.);
    c=(c-.43)*1.063+.429;
    c+=vec3(.014,.019,.042)*(1.-smoothstep(.11,.42,c.r));
    c=mix(c,(c*.72+.28*dot(c,vec3(.3,.55,.15)))*grade.rgb,grade.a);
    c=min(c,vec3(.891))+.126*(1.-exp(-max(c-.891,0.)*7.98));
    vec2 m=(uv-.5)*vec2(1.24,1.);
    c*=1.-.33*pow(dot(m,m),1.52);
    c+=(hash(gl_FragCoord.xy+fract(tm)*111.)-.5)*.014;
    color=vec4(c,1.)*weight;
}

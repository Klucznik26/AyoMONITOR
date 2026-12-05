#version 440
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float grainStrength;
    float chaos;
    float curvature;
    float roughness;
    float anisotropy;
    float lightX;
    float lightY;
    float lightPower;
    vec2 panelSize;
    vec4 metalColor;
    float materialMode;
} ubuf;


float lambert(vec3 n, vec3 l) { return max(dot(n,l),0.0); }
float gloss(vec3 n, vec3 l, float exponent) {
    return pow(max(dot(n,normalize(l+vec3(0,0,1))),0.0),exponent);
}
float hash(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}
float noise2(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f*f*(3.0-2.0*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
               mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
float fbm(vec2 p) {
    return 0.53*noise2(p)+0.27*noise2(p*2.03+17.0)
         +0.13*noise2(p*4.11+31.0)+0.07*noise2(p*8.17+53.0);
}

vec3 reliefNormal(vec3 n, float height, float strength) {
    return normalize(n + vec3(-dFdx(height)*strength,-dFdy(height)*strength,0.0));
}

vec3 mineralCell(vec2 p) {
    vec2 cell=floor(p), f=fract(p);
    float first=10.0, second=10.0, mineral=0.0;
    for(int y=-1;y<=1;++y) {
        for(int x=-1;x<=1;++x) {
            vec2 k=vec2(float(x),float(y));
            vec2 id=cell+k;
            vec2 seed=vec2(hash(id+9.0),hash(id+37.0));
            vec2 r=k+mix(vec2(0.5),seed,0.83)-f;
            float d=dot(r,r);
            if(d<first) { second=first; first=d; mineral=hash(id+71.0); }
            else if(d<second) { second=d; }
        }
    }
    return vec3(sqrt(first),sqrt(second)-sqrt(first),mineral);
}

vec3 roughTitanium(vec2 uv, vec2 size, vec3 l, vec3 n) {
    vec2 p=uv*size;
    float pits=1.0-smoothstep(0.1,0.42,mineralCell(p/5.5).x);
    float noise=fbm(p/3.1);
    float relief=noise*0.85-pits*0.65;
    vec3 fn=reliefNormal(n,relief,2.1*ubuf.grainStrength);
    vec3 c=mix(vec3(0.27,0.30,0.34),vec3(0.60,0.63,0.66),noise);
    c*=1.0-0.25*pits;
    return c*(0.38+0.65*lambert(fn,l)*ubuf.lightPower)
        +vec3(0.36,0.39,0.43)*gloss(fn,l,mix(34.0,5.0,ubuf.roughness))*ubuf.lightPower;
}

void main() {
    vec2 uv = qt_TexCoord0;
    vec2 size = max(ubuf.panelSize, vec2(1));
    float radius = min(14.0, min(size.x,size.y)*0.45);
    vec2 q = abs((uv-0.5)*size) - size*0.5 + radius;
    float sdf = length(max(q,0.0)) + min(max(q.x,q.y),0.0)-radius;
    float coverage = 1.0-smoothstep(-0.7,0.7,sdf);
    float angle = (uv.x*2.0-1.0)*ubuf.curvature*1.35;
    vec3 n = normalize(vec3(sin(angle),0.0,cos(angle)));
    vec3 l = normalize(vec3((ubuf.lightX-uv.x)*1.8,
                           (ubuf.lightY-uv.y)*0.85,0.95));
    vec3 col = roughTitanium(uv,size,l,n);
    col *= 1.0 - 0.14*pow(abs(uv.x*2.0-1.0),5.0)*ubuf.curvature;
    float alpha = coverage*ubuf.qt_Opacity;
    fragColor = vec4(clamp(col,0.0,1.0)*alpha,alpha);
}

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
vec3 carbon(vec2 uv, vec2 size, vec3 l, vec3 n) {
    // 2x2 twill weave with directional filament reflections.
    vec2 p=uv*size/(mix(8.0,15.0,ubuf.chaos)*0.90);
    vec2 cell=floor(p), f=fract(p);
    float vertical=step(2.0,mod(cell.x+cell.y,4.0));
    float crosswise=mix(f.y,f.x,vertical);
    float along=mix(f.x,f.y,vertical);
    float x=crosswise*2.0-1.0;
    float z=sqrt(max(0.0,1.0-x*x));
    float gap=smoothstep(0.025,0.10,min(crosswise,1.0-crosswise));
    float fibers=0.5+0.5*cos(crosswise*6.283185*7.0);
    float joints=smoothstep(0.0,0.09,min(along,1.0-along));
    vec3 fn=normalize(n+vec3(vertical*x*0.85,(1.0-vertical)*x*0.85,0.0));
    float refl=gloss(fn,l,mix(45.0,7.0,ubuf.roughness));
    vec3 c=vec3(0.095,0.103,0.115)*(0.55+0.45*z)
          *(0.55+0.6*lambert(fn,l)*ubuf.lightPower);
    c+=vec3(0.34,0.37,0.40)*refl*ubuf.lightPower*(0.45+0.55*fibers);
    c+=vec3((fibers-0.5)*0.035)*ubuf.grainStrength;
    return mix(vec3(0.025),c,gap*(0.76+0.24*joints));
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
    vec3 col = carbon(uv,size,l,n)*0.85;
    col *= 1.0 - 0.14*pow(abs(uv.x*2.0-1.0),5.0)*ubuf.curvature;
    float alpha = coverage*ubuf.qt_Opacity;
    fragColor = vec4(clamp(col,0.0,1.0)*alpha,alpha);
}

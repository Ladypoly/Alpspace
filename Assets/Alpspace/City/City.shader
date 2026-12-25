// Everything built in the buried city, in one material. The third UV says what a face is: x -1 a piece of the trim sheet, -2 snow, -3 a picture (alpha: how much it glows),
// 0 to 5 a house front in one of six styles. A front is one flat face: this shader cuts its windows, sets them back into the wall, hangs blinds in them and
// looks through the glass into furnished rooms, all by following the eye's line through the wall. Its UV are metres along the house and metres up from a floor line,
// third UV y: how far the front is rolled against upright; vertex alpha: how much snow the wind has thrown at it.
Shader "Alpspace/City" {
Properties {
    [NoScaleOffset] _MainTex ("Trim sheet, own light in alpha", 2D) = "white" {} [NoScaleOffset] _Walls ("Walls: brick, stone, concrete, metal", 2D) = "gray" {}
    [NoScaleOffset] _Pictures ("Rooms above, signs below", 2D) = "gray" {} [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {} _Lit ("Share of lit windows", Range(0,1)) = .34
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "../Shaders/Alp.hlsl"
        float _CityClock; // stays 0 in the game: only the tool that takes stills of the motion sets it
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Walls); SAMPLER(sampler_Walls); TEXTURE2D(_Pictures); SAMPLER(sampler_Pictures); TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        CBUFFER_START(UnityPerMaterial) half _Lit; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float2 light : TEXCOORD1; float2 kind : TEXCOORD2; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; /* xy, zw light */ half4 col : TEXCOORD1; half4 fog : TEXCOORD2; float3 ws : TEXCOORD3; half3 n : TEXCOORD4; float3 eye : TEXCOORD5; /* the eye's line in the wall's own axes */ nointerpolation half kind : TEXCOORD6; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz), n = TransformObjectToWorldNormal(i.normal); half k = i.kind.x; o.kind = k;
            half4 col = i.color; float roll = i.kind.y, now = _Time.y + _CityClock; float3 eye = _WorldSpaceCameraPos;
            #if defined(USING_STEREO_MATRICES)
            eye = (unity_StereoWorldSpaceCameraPos[0].xyz + unity_StereoWorldSpaceCameraPos[1].xyz) * .5; // both eyes see one and the same slide
            #endif
            UNITY_BRANCH if (k < -.5 && k > -2.5 && roll > 9) { // what moves: 20 hangs and swings, 30 blinks, 100 and more is snow that lets go as someone comes near and falls that far
                float own = frac(roll) * 6.28;
                if (roll < 25) ws.xz += float2(sin(now * 1.5 + own), .6 * sin(now * 1.1 + own * 2)) * col.a * .42;
                else if (roll < 35) col.rgb *= step(.5, frac(now * 1.25 + own));
                else { float near = 1 - smoothstep(9, 40, distance(ws.xz, eye.xz) + col.a * 2.5); ws.y -= near * near * (roll - 100); ws.xz += normalize(n.xz + 1e-3) * sin(near * 3.14) * .9; }
                col.a = 0;
            }
            else if (k > -1.5 && k < -.5 && col.a > .5) { ws.z += sin(now * 7 + i.vertex.y * 2.2 + i.vertex.x) * .16; }
            o.ws = ws; o.n = n; o.pos = TransformWorldToHClip(ws); o.uv = float4(i.uv, AlpLightUV(i.light)); o.col = col; o.fog = AlpFog(ws);
            float3 r = abs(n.y) > .8 ? float3(0, 0, 1) : float3(0, 1, 0), t = normalize(cross(n, r)), b = cross(t, n), v = ws - _WorldSpaceCameraPos; float s, c; sincos(i.kind.y, s, c);
            o.eye = float3(dot(v, t * c + b * s), dot(v, b * c - t * s), -dot(v, n)); return o;
        }
        half h1(float2 p) { p = frac(p * float2(.1031, .1130)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x * 7.13); }
        // bay, floor, half a window's width, how deep it sits
        static const float4 ShapeA[6] = { float4(2.8, 3.3, .64, .26), float4(2.4, 3.5, .74, .50), float4(3.6, 3.2, 1.58, .75), float4(1.5, 3.6, .715, .07), float4(4.2, 4.2, 1.60, .32), float4(3.0, 3.1, .56, .22) };
        // sill, lintel, bays to a room, panes across + panes up / 10
        static const float4 ShapeB[6] = { float4(.85, 2.62, 1, 1.2), float4(.55, 3.0, 2, 2.2), float4(.18, 2.92, 1, 3.1), float4(.80, 3.55, 3, 1.1), float4(.95, 3.65, 1, 4.3), float4(.70, 2.45, 1, 2.1) };
        static const half4 Wall[6] = { half4(1, 0, 0, 0), half4(0, 1, 0, 0), half4(0, 0, 1, 0), half4(0, 0, 0, 1), half4(1, 0, 0, 0), half4(0, 0, 1, 0) };
        static const half3 Frame[6] = { half3(.80, .78, .72), half3(.20, .17, .13), half3(.16, .17, .19), half3(.34, .37, .41), half3(.10, .13, .13), half3(.86, .86, .84) };
        half3 Mirror(float3 r) { // the sky over there, with the city's own outline in it
            half3 c = lerp(half3(.80, .76, .80), half3(.24, .42, .80), saturate(r.y * 2.2)); float a = atan2(r.x, r.z) * 9; half town = .10 + .22 * h1(float2(floor(a), 3)) + .10 * h1(float2(floor(a * 2.7), 7));
            c = lerp(half3(.30, .35, .50), c, smoothstep(town - .02, town + .02, r.y)); half s = saturate(dot(r, ALP_SUN)); s *= s; s *= s; s *= s; return c + half3(1.1, .72, .38) * s * s;
        }
        half4 House(V i, half3 lit) {
            int k = (int)(i.kind + .5); float4 a = ShapeA[k], b = ShapeB[k]; float2 uv = i.uv.xy, fw = max(fwidth(uv), 1e-4); float2 s = i.eye.xy / max(i.eye.z, .02 * length(i.eye)); // metres aside for every metre in
            float2 id = floor(uv / a.xy), p = uv - id * a.xy; p.x -= a.x * .5; half wide = max(fw.x, fw.y), blur = smoothstep(.22, .75, wide);
            half2 e2 = saturate((half2(a.z - abs(p.x), min(p.y - b.x, b.y - p.y))) / fw + .5); half hole = e2.x * e2.y;
            half3 lw = lit; half wall = dot(SAMPLE_TEXTURE2D(_Walls, sampler_Walls, uv * .25), Wall[k]); half3 base = i.col.rgb;
            half3 c = base * (wall * 1.55 + .22) * lit;
            // what stands between the windows of one column, and the stains under a sill
            half under = saturate((b.x - p.y) / 1.2) * saturate((p.y) * 3) * saturate((a.z - abs(p.x)) * 6); c *= 1 - .22 * under * (k != 3) * h1(id + 3);
            half band = saturate((a.z + .05 - abs(p.x)) / fw.x + .5) * (1 - e2.y); if (k == 1) c = lerp(c, half3(.17, .21, .20) * (.7 + .6 * wall) * lit * (abs(frac(p.x * 2.7) - .5) > .36 ? .6 : 1), band * (1 - blur));
            if (k == 3) c = lerp(c, half3(.10, .15, .20) * lit * 1.3 + Mirror(normalize(reflect(i.ws - _WorldSpaceCameraPos, i.n))) * .16, saturate(abs(p.x) < a.z ? 1 : 0) * (1 - e2.y));
            // a course of brighter stone over and under each window
            half trim = saturate((a.z + .16 - abs(p.x)) / fw.x + .5) * (saturate((p.y - b.x + .16) / fw.y + .5) * saturate((b.x - p.y) / fw.y + .5) + saturate((b.y + .24 - p.y) / fw.y + .5) * saturate((p.y - b.y) / fw.y + .5)); if (k == 0 || k == 4 || k == 5) c = lerp(c, half3(.66, .62, .56) * lit, trim * .8 * (1 - blur));
            UNITY_BRANCH if (hole > .004) {
                // through the opening: first the wall's own thickness, then the glass
                float2 room = float2(1 / 1e3, 0); float tx = (s.x > 0 ? a.z - p.x : a.z + p.x) / max(abs(s.x), 1e-3), ty = (s.y > 0 ? b.y - p.y : p.y - b.x) / max(abs(s.y), 1e-3); half3 g;
                half warm = h1(id * 1.7 + 11), hang = h1(id + 5.3); float room0 = floor(id.x / b.z); half on = step(1 - _Lit * (.35 + 1.3 * h1(float2(4.7, id.y))), h1(float2(room0, id.y) + 1.9)), cave = step(.93 - i.col.a * .45, h1(id + 17.1)) * (k != 3);
                if (min(tx, ty) < a.w) { half d = min(tx, ty) / a.w; half3 r = base * (.45 + .4 * wall) * lit; g = ty < tx ? (s.y > 0 ? r * (.62 - .25 * d) : half3(.86, .90, .97) * lit * (1 - .3 * d)) : r * (.95 - .45 * d); }
                else {
                    float2 q = p + s * a.w; float2 w = float2(q.x + a.z, q.y - b.x); half2 panes = half2(floor(b.w), frac(b.w) * 10); half2 gap = float2(2 * a.z, b.y - b.x) / panes; half2 near_ = abs(frac(w / gap + .5) - .5) * gap; half3 frame = Frame[k];
                    half bar = 1 - saturate((min(near_.x, near_.y) - .035) / max(wide, .004) + .5); bar = lerp(bar, .10, smoothstep(.02, .10, wide));
                    half3 view = normalize(i.ws - _WorldSpaceCameraPos); half fres = 1 - saturate(-dot(view, i.n)); fres = fres * fres * fres;
                    // the room behind it: a box as wide as its bays; the picture was taken from one width before the window, so it fits every eye
                    float rw = a.x * b.z; float3 o3 = float3((uv.x + s.x * a.w - room0 * rw) / rw * 2 - 1, (q.y / a.y) * 2 - 1, -1), d3 = float3(s.x / rw, s.y / a.y, 1 / 4.6) * 2; float3 inv = 1 / (abs(d3) < 1e-4 ? 1e-4 : d3); float3 t3 = abs(inv) - o3 * inv; float t = min(min(t3.x, t3.y), t3.z);
                    float3 hit = o3 + d3 * t; half deep = saturate(hit.z * .5 + .5); float2 at = clamp(hit.xy / (1 + deep), -.985, .985) * .5 + .5; half pick = floor(h1(float2(room0, id.y) + 8.8) * 3.99);
                    half flat_ = (k == 0 || k == 4 || k == 5); half sort_ = cave > 0 ? 6 : flat_ ? (pick < 3 ? (pick == 0 ? 1 : pick == 1 ? 2 : 4) : 7) : (pick == 1 ? 3 : pick == 2 ? 5 : 0);
                    if (h1(float2(room0, id.y) + 2.2) > .5) at.x = 1 - at.x; float2 atlas = float2((fmod(sort_, 4) + at.x) * .25, 1 - (floor(sort_ / 4) + 1 - at.y) * .25);
                    half3 inside = SAMPLE_TEXTURE2D_LOD(_Pictures, sampler_Pictures, atlas, clamp(log2(wide * 128) , 0, 4.5)).rgb; half dayin = 1 - .75 * deep;
                    inside *= on > .5 ? lerp(half3(1.30, 1.06, .74), half3(1.02, 1.08, 1.12), step(.78, warm)) * 1.12 : half3(.17, .21, .29) * (.35 + dayin) ;
                    float3 tilt = float3(h1(id + 21) - .5, h1(id + 27) - .5, h1(id + 31) - .5) * .05; half3 sky = Mirror(normalize(reflect(view, normalize(i.n + tilt))));
                    half shine = k == 3 ? .30 + .60 * fres : .10 + .75 * fres; shine *= 1 - .45 * on; half open_ = saturate(dot(lit, .5) + .35); g = cave > .5 ? inside : lerp(inside, sky * open_, shine);
                    // blinds and curtains
                    half low = b.y - (b.y - b.x) * hang * 1.15; half hung = (warm < .55) * saturate((q.y - low) / max(fw.y, .004) + .5) * (1 - cave); half slat = lerp(.80 + .20 * saturate(abs(frac(q.y * 11) - .5) * 4 - .4), .88, saturate(wide * 12)); half3 cloth = lerp(half3(.80, .76, .68), half3(.62, .68, .72), h1(id + 41)) * slat; g = lerp(g, cloth * (lit * .75 + on * half3(.85, .58, .28)), hung * .94);
                    g = lerp(g, frame * lit, bar * (1 - cave * .75));
                    half pile = b.x + (.05 + .22 * hang + i.col.a * .5) * (1 + .5 * abs(q.x) / a.z) - .02; g = lerp(g, half3(.88, .92, .98) * lit, saturate((pile - q.y) / max(fw.y, .006) + .5)); // snow against the glass
                    g *= .72 + .28 * saturate(min(a.z - abs(q.x), b.y - q.y) * 5);
                }
                half3 far_ = lerp(Mirror(normalize(reflect(i.ws - _WorldSpaceCameraPos, i.n))) * .30 + half3(.05, .07, .11), half3(1.25, .92, .55), on * .8); c = lerp(c, lerp(g, far_, blur), hole);
            }
            half4 n1 = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, uv * .11); half snow = smoothstep(.62, .80, i.col.a * 1.05 + (n1.r - .5) * .9 + (n1.b - .5) * .4) * (1 - hole * .85); c = lerp(c, half3(.90, .93, .98) * lit, snow);
            return half4(c, 0);
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            #if defined(LIGHTMAP_ON)
            half3 lit = AlpBakedLight(i.uv.zw);
            #else
            half3 lit = ALP_SHADELIGHT * (1.15 + .45 * i.n.y) + ALP_SUNLIGHT * saturate(dot(normalize(i.n), ALP_SUN));
            #endif
            half4 c; float2 dx = ddx(i.uv.xy), dy = ddy(i.uv.xy);
            UNITY_BRANCH if (i.kind > -.5) c = House(i, lit);
            else { UNITY_BRANCH if (i.kind < -2.5) { half4 t = SAMPLE_TEXTURE2D_GRAD(_Pictures, sampler_Pictures, i.uv.xy, dx, dy); c = half4(t.rgb * i.col.rgb * lerp(lit, 1.18, i.col.a), i.col.a); }
            else { UNITY_BRANCH if (i.kind < -1.5) { // the same snow as on the ground
                float2 p = abs(i.n.y) > .6 ? i.ws.xz : abs(i.n.x) > abs(i.n.z) ? i.ws.zy : i.ws.xy; half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .21), e = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, p * .037 + .31); half3 b = i.col.rgb * lit; half lum = dot(b, half3(.3, .5, .2)); float3 v = normalize(_WorldSpaceCameraPos - i.ws);
                half g = saturate(.60 + ((d.r - .5) * 1.15 + (e.r - .5)) * (.35 + lum * .8)); b *= lerp(half3(.62, .74, 1.0), half3(1.12, 1.07, 1.0), g); half back = saturate(dot(-v, ALP_SUN)); back *= back; back *= back;
                c = half4(b + half3(1, .86, .66) * d.a * smoothstep(.86, 1, frac(d.a * 7 + dot(v, half3(31, 17, 23)))) * lum * 2.2 + half3(1, .62, .34) * back * lum * .10, 0); }
            else { half4 t = SAMPLE_TEXTURE2D_GRAD(_MainTex, sampler_MainTex, i.uv.xy, dx, dy); t.rgb = lerp(t.rgb, half3(1, .97, .92), saturate(t.a * 8 - 7)); /* a lamp has its own colour, not the clock's */ half ice = saturate(1 - abs(i.col.a - .3) * 10) > 0 ? .62 : 0; c = half4(t.rgb * lerp(i.col.rgb * 1.08 * (lit + ice), half3(1.28, 1.22, 1.16) * lerp(1, i.col.rgb, .92), t.a), t.a); } } }
            return half4(lerp(c.rgb, i.fog.rgb, i.fog.a * (1 - c.a * .5)), 1);
        }
        ENDHLSL
    }
    Pass {
        Name "META"
        Tags { "LightMode"="Meta" }
        Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #include "../Shaders/Alp.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/MetaInput.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        CBUFFER_START(UnityPerMaterial) half _Lit; CBUFFER_END
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; float2 light : TEXCOORD1; float2 kind : TEXCOORD2; half4 color : COLOR; };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : TEXCOORD1; half kind : TEXCOORD2; };
        V vert(A i) { V o; o.pos = UnityMetaVertexPosition(i.vertex.xyz, i.light, i.light); o.uv = i.uv; o.col = i.color; o.kind = i.kind.x; return o; }
        half4 frag(V i) : SV_Target { half3 t = SAMPLE_TEXTURE2D_LOD(_MainTex, sampler_MainTex, i.uv, 2).rgb; UnityMetaInput m; m.Albedo = i.kind > -.5 ? i.col.rgb * .55 : i.kind < -2.5 ? .4 : i.kind < -1.5 ? half3(.86, .88, .92) : t * i.col.rgb; m.Emission = 0; return UnityMetaFragment(m); }
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }

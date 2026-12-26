// Snow, steam, fire and light of an act: up to sixty cards in one mesh that turn to the eye. Each flies by itself from _T, the seconds since it was set off.
// vertex: where from, normal: how fast, uv: corner, cell, spin; uv2: when, how long, size, size in the end; uv3: drag, fall, stretch, light of its own; uv4: lit from below, lies on the snow (1 to 4: AlpActFlat). Colour: tint, how thick.
Shader "Alpspace/ActSoft" {
Properties { [NoScaleOffset] _MainTex ("Puffs: lit from the right, above, the left; how thick", 2D) = "white" {} _T ("Seconds", Float) = 0 [KeywordEnum(None, Rails, Wave, Abyss)] _Air ("Air of", Float) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" "DisableBatching"="True" "IgnoreProjector"="True" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma shader_feature_local _AIR_NONE _AIR_RAILS _AIR_WAVE _AIR_ABYSS
        #include "AlpActAir.hlsl"
        #include "AlpActFlat.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        CBUFFER_START(UnityPerMaterial) float _T; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 v : NORMAL; float4 uv : TEXCOORD0; float4 life : TEXCOORD1; float4 fly : TEXCOORD2; float2 hot : TEXCOORD3; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 sun : TEXCOORD2; half4 own : TEXCOORD3; half4 fog : TEXCOORD4; half4 lies : TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o = (V)0; UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float a = _T - i.life.x, u = a / i.life.y; if (u <= 0 || u >= 1) { o.pos = float4(0, 0, -10, 1); return o; }
            UNITY_BRANCH if (i.hot.y > .5) { // lies on the snow (AlpActFlat): a hand's width nearer to the eye than the ground it was laid on
                float3 g = TransformObjectToWorld(i.vertex.xyz), eye = _WorldSpaceCameraPos - g; float far = max(length(eye), .01); g += eye / far * min(.10 + far * .010, 1.2); o.pos = TransformWorldToHClip(g); o.uv = i.uv.xy;
                o.lies = half4(i.hot.y, u, i.fly.x, i.uv.w); o.col = half4(i.color.rgb, i.color.a * min(1, a / .18)); o.fog = ActFog(g); return o;
            }
            float e = exp(-i.fly.x * a); float3 p = i.vertex.xyz + i.v * ((1 - e) / i.fly.x), w = i.v * e; p.y -= .5 * i.fly.y * a * a; w.y -= i.fly.y * a;
            float s = i.life.z + (i.life.w - i.life.z) * (1 - pow(1 - u, 2.2)), fade = min(1, a / min(.25, i.life.y * .2)) * (1 - smoothstep(.35, 1, u));
            float3 ws = TransformObjectToWorld(p), to = ws - _WorldSpaceCameraPos; float l = max(length(to), .01); to /= l; float3 right = normalize(cross(float3(0, 1, 0), to) + 1e-5), up = cross(to, right);
            float2 c = i.uv.xy; float2 k = c * s * .5, r; w = TransformObjectToWorldDir(w, false); float2 along = float2(dot(w, right), dot(w, up)); float q = length(along);
            if (i.fly.z > 0 && q > .01) { along /= q; k.y += c.y * i.fly.z * q * .5; r = along.yx * float2(1, -1) * k.x + along * k.y; } else { float g = i.uv.w * u * 3, si = sin(g), co = cos(g); r = float2(k.x * co - k.y * si, k.x * si + k.y * co); }
            ws += right * r.x + up * r.y; o.pos = TransformWorldToHClip(ws); float n = i.uv.z; o.uv = (float2(fmod(n, 2), floor(n * .5)) + c * .492 + .5) * .5;
            float near = smoothstep(4, 16, l) * smoothstep(s * .35, s * .85, l); // never a wall before the eyes
            o.col = half4(i.color.rgb, i.color.a * fade * near); half3 d = half3(dot(ACT_SUN, right), dot(ACT_SUN, up), saturate(-dot(ACT_SUN, to) * .5 + .5)); o.sun = half4(saturate(d.x), saturate(d.y * .6 + .5), saturate(-d.x), .35 + .65 * d.z);
            o.own = half4(i.fly.w, i.hot.x * (1 - u), 0, 0); o.fog = ActFog(ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            UNITY_BRANCH if (i.lies.x > .5) { half4 q = ActFlat(i.uv, i.lies, i.col, i.fog); return half4(ActOut(q.rgb), q.a); }
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv); half a = t.a * i.col.a, g = i.own.x;
            half sun = (t.r * i.sun.x + t.g * i.sun.y * .8 + t.b * i.sun.z) * i.sun.w; half3 c = i.col.rgb * (ACT_SHADE * (1.0 + .7 * t.g) + ACT_SUNLIGHT * sun) + half3(1.5, .38, .05) * (i.own.y * (1 - t.g) * .8);
            half3 fire = i.col.rgb * (1.75 * (.45 + .75 * t.g)); c = lerp(lerp(c, i.fog.rgb, i.fog.a), fire * (1 - .5 * i.fog.a), g);
            return half4(ActOut(c) * a, a * (1 - g * .55));
        }
        ENDHLSL
    }
} }

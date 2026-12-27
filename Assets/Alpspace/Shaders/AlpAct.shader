// The big things riders set off, and what sets them off. Every piece hangs on a bone (or between two); where the bones are stands frame by frame in a picture made by tools/ActBuild.cs:
// two rows a bone, one column a frame: place and size, then the turn, whose length is how bright its own light is. _T, the seconds since it was set off, is driven by an animation clip.
// uv2: bone, second bone, how much of it, more own light; -1 there: it is loose snow, and has lumps and grain of its own (ActGrain.png); -2: its outline crumbles as well. uv3: middle and size of a loose piece (0: none): it folds up before it can fill a rider's view. Sheet: colour, own light in alpha.
Shader "Alpspace/Act" {
Properties { [NoScaleOffset] _MainTex ("Sheet, own light in alpha", 2D) = "white" {} [NoScaleOffset] _Bones ("Bones, frame by frame", 2D) = "black" {} [NoScaleOffset] _Grain ("Lumps and grain of loose snow", 2D) = "gray" {} _T ("Seconds", Float) = 0 _Fps ("Frames a second", Float) = 20 _Frames ("Frames", Float) = 1 _Idle ("Its light breathes", Range(0,1)) = 0 _Wrap ("Sun soaks round it, as in snow", Range(0,1)) = 0
    [Toggle(_SNOW)] _Snow ("Loose snow in it", Float) = 0 [KeywordEnum(None, Rails, Wave, Abyss)] _Air ("Air of", Float) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" "DisableBatching"="True" }
    HLSLINCLUDE
        #pragma target 3.5
        #pragma multi_compile_instancing
        #pragma shader_feature_local _AIR_NONE _AIR_RAILS _AIR_WAVE _AIR_ABYSS
        #include "AlpActAir.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Grain); SAMPLER(sampler_Grain); TEXTURE2D_FLOAT(_Bones);
        CBUFFER_START(UnityPerMaterial) float _T, _Fps, _Frames; half _Idle, _Wrap; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float4 bone : TEXCOORD1; float4 part : TEXCOORD2; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        float3 Turned(float4 q, float3 v) { return v + 2 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
        // v: the point, n: the way it looks; gives how bright its own light is
        float Bone(float b, float f, inout float3 v, inout float3 n, inout float4 part) {
            int i = (int)f, j = min(i + 1, (int)_Frames - 1), r = (int)(b + .5) * 2; float w = f - i;
            float4 p = lerp(LOAD_TEXTURE2D_LOD(_Bones, int2(i, r), 0), LOAD_TEXTURE2D_LOD(_Bones, int2(j, r), 0), w), q = lerp(LOAD_TEXTURE2D_LOD(_Bones, int2(i, r + 1), 0), LOAD_TEXTURE2D_LOD(_Bones, int2(j, r + 1), 0), w);
            float l = max(length(q), 1e-4); q /= l; v = Turned(q, v) * p.w + p.xyz; part = float4(Turned(q, part.xyz) * p.w + p.xyz, part.w * p.w); n = Turned(q, n); return l;
        }
        float Move(A i, out float3 ws, out float3 n) {
            float f = clamp(_T * _Fps, 0, _Frames - 1.001); float3 v = i.vertex.xyz; n = i.normal; float4 part = i.part, none = 0; float l = Bone(i.bone.x, f, v, n, part);
            UNITY_BRANCH if (i.bone.z > .001) { float3 u = i.vertex.xyz, m = i.normal; Bone(i.bone.y, f, u, m, none); v = lerp(v, u, i.bone.z); n = lerp(n, m, i.bone.z); }
            ws = TransformObjectToWorld(v); if (part.w > .01) { float3 c = TransformObjectToWorld(part.xyz); ws = lerp(c, ws, smoothstep(1.15, 1.75, length(c - _WorldSpaceCameraPos) / part.w)); }
            else if (i.part.w < -.5) { float3 to = ws - _WorldSpaceCameraPos; ws.y = lerp(min(ws.y, _WorldSpaceCameraPos.y - 1.3), ws.y, saturate(smoothstep(2, 5, length(to.xz)) + smoothstep(2.5, 4.5, to.y))); } // a tail or an arm gives way under whoever rides over it
            n = normalize(TransformObjectToWorldDir(n, false) + 1e-5); return l;
        }
    ENDHLSL
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma shader_feature_local _SNOW
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 lit : TEXCOORD1; half4 fog : TEXCOORD2; half4 shine : TEXCOORD3; half3 tint : TEXCOORD4;
            #if defined(_SNOW)
            float4 ws : TEXCOORD5; half3 n : TEXCOORD6; float3 at : TEXCOORD7; half3 m : TEXCOORD8; nointerpolation float4 q : TEXCOORD9;
            #endif
            UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws, n; float own = Move(i, ws, n); o.pos = TransformWorldToHClip(ws); o.uv = i.uv; o.fog = ActFog(ws); o.tint = i.color.rgb;
            float3 v = normalize(_WorldSpaceCameraPos - ws); half f = 1 - saturate(dot(n, v)); f *= f * f;
            half3 sky = ACT_SHADE * (1.10 + .50 * n.y) + ACT_SUNLIGHT * (.14 * saturate(.35 - n.y)); // the snow throws light back from below
            o.lit = half4(ACT_SUNLIGHT * saturate((dot(n, ACT_SUN) * 1.08 - .04 + _Wrap) / (1 + _Wrap)) + sky * (1 + _Wrap * .35), max(own * (1 + _Idle * .22 * sin(_Time.y * 2.4)), 0) + max(i.bone.w, 0));
            #if defined(_SNOW)
            float f_ = clamp(_T * _Fps, 0, _Frames - 1.001); int c_ = (int)f_, r_ = (int)(i.bone.x + .5) * 2 + 1; o.ws = float4(ws, step(i.bone.w, -.5) + step(i.bone.w, -1.5)); o.n = n; o.at = i.vertex.xyz; o.m = i.normal; o.q = lerp(LOAD_TEXTURE2D_LOD(_Bones, int2(c_, r_), 0), LOAD_TEXTURE2D_LOD(_Bones, int2(min(c_ + 1, (int)_Frames - 1), r_), 0), f_ - c_);
            #endif
            o.shine = half4(ACT_SHADE * (.9 * f), pow(saturate(dot(n, normalize(v + ACT_SUN))), 30) * .55); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv); half l = dot(t.rgb, .333), g = t.a * i.lit.a; half3 base = t.rgb * i.tint;
            #if defined(_SNOW)
            UNITY_BRANCH if (i.ws.w > .5) { // great lumps in the piece's own metres, from three sides; crumbs a quarter as strong, gone 15 m away. In the shade snow is still bright, and at a thin edge the sun comes through
                half3 m = normalize(i.m), k3 = m * m; k3 *= k3; k3 /= k3.x + k3.y + k3.z; float3 q = i.at.xyz * .105; half3 a = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, q.zy).rgb - .5, b = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, q.xz + .3).rgb - .5, d = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, q.xy + .6).rgb - .5;
                half3 g = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, (k3.y > .5 ? q.xz : k3.x > .5 ? q.zy : q.xy) * 4.3).rgb - .5; half away = length(_WorldSpaceCameraPos - i.ws.xyz), close = saturate(1.25 - away * .075);
                half3 lean = half3(0, a.y, a.x) * k3.x + half3(b.x, 0, b.y) * k3.y + half3(d.x, d.y, 0) * k3.z, fine = (k3.y > .5 ? half3(g.x, 0, g.y) : k3.x > .5 ? half3(0, g.y, g.x) : half3(g.x, g.y, 0)) * close; half high = a.z * k3.x + b.z * k3.y + d.z * k3.z;
                if (i.ws.w > 1.5) clip(dot(normalize(i.n), normalize(_WorldSpaceCameraPos - i.ws.xyz)) - .40 + high * .95 + g.z * .55); // no smooth line round it: it ends in lumps and crumbs
                half3 n = normalize(i.n + TransformObjectToWorldDir(Turned(i.q / max(length(i.q), 1e-4), lean * 1.75 + fine * .55), false)), v = normalize(_WorldSpaceCameraPos - i.ws.xyz);
                half sun = saturate((dot(n, ACT_SUN) + .38) * .725), deep = saturate(.74 + high * 1.15 + g.z * .18 * close), thin = saturate(dot(-v, ACT_SUN)) * (.25 + .75 * pow(saturate(1 - dot(n, v)), 2));
                half3 w = half3(.95, .97, 1), c2 = w * (ACT_SUNLIGHT * (sun + thin * .45) + lerp(ACT_SHADE, dot(ACT_SHADE, .3333) * half3(1.02, 1, .99), .45) * (1.75 + .60 * n.y)) * lerp(half3(.70, .77, .88), 1, deep); c2 += ACT_SUNLIGHT * (step(.40, g.z) * close * pow(saturate(dot(n, normalize(v + ACT_SUN))), 8) * .7);
                return half4(ActOut(lerp(c2, i.fog.rgb, i.fog.a)), 1);
            }
            #endif
            half3 c = base * i.lit.rgb * (1 - .75 * saturate(g)) + (i.shine.rgb + ACT_SUNLIGHT * i.shine.w) * (.30 + l) * (1 - t.a);
            half3 e = base * (2.3 * g); e *= min(1, 1.35 / max(max(e.r, e.g), max(e.b, .01))) * (.72 + .42 * saturate(l + i.lit.g * .5)); c += e; // bright, and still in its own colour
            return half4(ActOut(lerp(c, i.fog.rgb, i.fog.a * (1 - .45 * saturate(g)))), 1);
        }
        ENDHLSL
    }
    Pass {
        Tags { "LightMode"="DepthOnly" } ZWrite On ColorMask R
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        struct V { float4 pos : SV_POSITION; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 ws, n; Move(i, ws, n); o.pos = TransformWorldToHClip(ws); return o; }
        half4 frag(V i) : SV_Target { return 0; }
        ENDHLSL
    }
} }

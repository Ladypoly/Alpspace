// The cable car's room. Its baked light is a picture of its own (square root, 4 is full), so the room needs no lightmap slot of the scene.
// Varnish and brass mirror the row of windows: the ray is cut with the room's walls, so it moves rightly with the head.
Shader "Alpspace/Cabin" {
Properties { [NoScaleOffset] _MainTex ("Picture, shine in alpha", 2D) = "white" {} [NoScaleOffset] _Light ("Baked light", 2D) = "gray" {} _Size ("Metres of one mesh unit", Float) = 1 _Wrap ("Picture across: from, width", Vector) = (0, 1, 0, 0) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "AlpMist.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Light); SAMPLER(sampler_Light);
        CBUFFER_START(UnityPerMaterial) float _Size; float4 _Wrap; CBUFFER_END // the mesh is packed into 16 bit steps; these two undo it
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half3 col : TEXCOORD1; float3 at : TEXCOORD2; half3 n : TEXCOORD3; float3 eye : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 p = i.vertex.xyz * _Size; float t = _Time.y; half w = i.color.a;
            p.z += w * (sin(t * 1.25 + p.x * 3 + floor(p.z * 2) * .8) * .024 + sin(t * 2.1 + p.z * 5) * .006); p.x += w * sin(t * .9 + floor(p.z * 2)) * .012; // the straps swing, the floor never does
            float3 ws = TransformObjectToWorld(p / _Size); o.pos = TransformWorldToHClip(ws); o.uv = float4(_Wrap.x + i.uv.x * _Wrap.y, i.uv.y, i.light); o.col = i.color.rgb * 1.35;
            o.at = p; o.n = i.normal; o.eye = TransformWorldToObject(_WorldSpaceCameraPos) * _Size; return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy); half3 l = SAMPLE_TEXTURE2D(_Light, sampler_Light, i.uv.zw).rgb; l *= l * 4;
            half3 c = t.rgb * i.col, n = normalize(i.n); float3 v = normalize(i.at - i.eye); float3 r = reflect(v, n);
            half metal = step(.5, i.uv.y) * step(i.uv.y, .75), glow = step(.97, i.uv.y);
            float2 k = (sign(r.xz) * float2(1.5, 2.25) - i.at.xz) / (abs(r.xz) > 1e-3 ? r.xz : 1e-3); float y = i.at.y + r.y * max(min(k.x, k.y), 0);
            half pane = smoothstep(.66, .92, y) * smoothstep(2.2, 1.96, y); half f = 1 - saturate(dot(-v, n)); f *= f; f *= f;
            half3 room = lerp(half3(.10, .065, .045), half3(.42, .30, .20), smoothstep(2.0, 2.6, y)), mirror = lerp(room, AlpMist(r) * 1.1, pane);
            half much = t.a * lerp(.045 + .55 * f, .75, metal) * (1 - glow) * saturate(dot(l, .5) + .25);
            half3 o = c * l * lerp(1, .45, metal) + mirror * lerp(1, c * 1.6, metal) * much; o = lerp(o, t.rgb * half3(1.9, 1.75, 1.5) * (.62 + .5 * saturate(-n.y)), glow);
            return half4(o, 1);
        }
        ENDHLSL
    }
    Pass {
        Name "META"
        Tags { "LightMode"="Meta" }
        Cull Off
        HLSLPROGRAM
        #pragma vertex metaVert
        #pragma fragment metaFrag
        #define ALP_META_COLOR(t, c) t.rgb * c.rgb * 1.35
        #include "AlpMeta.hlsl"
        ENDHLSL
    }
} }

// The cable car's room. Its baked light is a picture of its own (square root, 4 is full), so the room needs no lightmap slot of the scene.
// Varnish and brass mirror the row of windows: the ray is cut with the room's walls, so it moves rightly with the head. All of it lives in the room's own axes:
// the cabin may stand anywhere and turn as it likes.
Shader "Alpspace/Cabin" {
Properties { [NoScaleOffset] _MainTex ("Picture", 2D) = "white" {} [NoScaleOffset] _Surface ("Roughness, slope, metal", 2D) = "gray" {} [NoScaleOffset] _Light ("Baked light", 2D) = "gray" {} _Size ("Metres of one mesh unit", Float) = 1 _Wrap ("Picture across: from, width", Vector) = (0, 1, 0, 0) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "AlpMist.hlsl"
        #include "AlpSheet.hlsl"
        TEXTURE2D(_Light); SAMPLER(sampler_Light);
        CBUFFER_START(UnityPerMaterial) float _Size; float4 _Wrap; CBUFFER_END // the mesh is packed into 16 bit steps; these two undo it
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half3 col : TEXCOORD1; float3 at : TEXCOORD2; half3 n : TEXCOORD3; float3 eye : TEXCOORD4; nointerpolation half4 out_ : TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 p = i.vertex.xyz * _Size; float t = _Time.y; half w = i.color.a;
            p.z += w * (sin(t * 1.25 + p.x * 3 + floor(p.z * 2) * .8) * .024 + sin(t * 2.1 + p.z * 5) * .006); p.z += w * _AlpSway * sin(t * 5.3 + floor(p.z * 2) * .5) * .085; p.x += w * sin(t * .9 + floor(p.z * 2)) * .012; // the straps swing, the floor never does
            float3 ws = TransformObjectToWorld(p / _Size); o.pos = TransformWorldToHClip(ws); o.uv = float4(_Wrap.x + i.uv.x * _Wrap.y, i.uv.y, i.light); o.col = i.color.rgb * 1.35;
            o.at = p; o.n = i.normal; o.eye = TransformWorldToObject(_WorldSpaceCameraPos) * _Size;
            o.out_ = half4(lerp(lerp(half3(.60, .68, .80), half3(.42, .60, .90), AlpSpring() * step(ws.y, 1500)), AlpWhite, _AlpMist), 0); return o; // what the windows show: the storm, or the day at the hut
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 g = normalize(i.n); AlpSurface s = AlpSheet(i.uv.xy, i.at, g); half3 l = SAMPLE_TEXTURE2D(_Light, sampler_Light, i.uv.zw).rgb; l *= l * 4;
            half3 c = s.color * i.col, n = s.n; half3 v = normalize(i.eye - i.at); float3 r = reflect(-v, n); half nv = saturate(dot(n, v)), bright = dot(l, .3333);
            // the picture holds the light, not where it comes from: mostly from the lamps and windows above the middle of the room
            half3 from = normalize(half3(-i.at.x * .7, 1.9 - i.at.y * .8, -i.at.z * .25)); l *= clamp((dot(n, from) + 1.25) / (dot(g, from) + 1.25), .4, 1.7);
            float2 way = r.xz < 0 ? -1 : 1, k = (way * float2(1.5, 2.25) - i.at.xz) / (way * max(abs(r.xz), 1e-3)); float t = max(min(k.x, k.y), 0), y = i.at.y + r.y * t, z = i.at.z + r.z * t; half soft = s.rough * s.rough * (.25 + t * .5);
            half pane = smoothstep(.86 - soft, .90 + soft, y) * smoothstep(2.05 + soft, 2.01 - soft, y); half bar = abs(frac(z / 1.133 + .5) - .5) * 1.133; pane *= lerp(1, smoothstep(.05 - soft, .09 + soft, bar), step(k.x, k.y)); // the posts between the side windows
            half3 room = lerp(half3(.11, .065, .038), half3(.46, .33, .21), smoothstep(2.0, 2.6, y)), mirror = lerp(room, i.out_.rgb, pane);
            half3 f0 = lerp(.04, c, s.metal), o = c * l * (1 - s.metal) + mirror * AlpMirror(f0, s.rough, nv) * saturate(bright * 1.6 + .2);
            half3 a = half3(0, 2.36, clamp(i.at.z * 1.2, -.75, .75)) - i.at; o += f0 * half3(1, .70, .40) * AlpGlint(n, v, normalize(a), max(s.rough, .22)) * saturate(dot(n, normalize(a))) * saturate(1.3 - length(a) * .4) * saturate(bright) * .8; // the nearer lamp; between the two it glides across: a change at one line showed as a break in the red band
            half glow = step(ALP_GLOW, i.uv.y); o = lerp(o, s.color * i.col * half3(1.9, 1.75, 1.5) * (.55 + .55 * nv), glow);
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

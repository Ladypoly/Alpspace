// The cable car from outside, its doors and its platform. A corner whose position ends in 0 instead of 1 is a door's inner side and has the room's light. It moves and turns, so sun and sky are worked out here; the hollows' shade lies in the colour's alpha.
Shader "Alpspace/Gondola" {
Properties { [NoScaleOffset] _MainTex ("Picture", 2D) = "white" {} [NoScaleOffset] _Surface ("Roughness, slope, metal", 2D) = "gray" {} _Grow ("Mesh steps to mesh units", Float) = 1 _Wrap ("Picture across: from, width", Vector) = (0, 1, 0, 0) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "AlpMist.hlsl"
        #include "AlpSheet.hlsl"
        CBUFFER_START(UnityPerMaterial) float _Grow; float4 _Wrap; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : TEXCOORD1; float3 ws : TEXCOORD2; half4 n : TEXCOORD3; half4 fog : TEXCOORD4; nointerpolation half3 high : TEXCOORD5; nointerpolation half3 low : TEXCOORD6; nointerpolation half3 sun : TEXCOORD7; nointerpolation half3 shade : TEXCOORD8; nointerpolation half3 to : TEXCOORD9; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz * _Grow); o.n = half4(TransformObjectToWorldNormal(i.normal), (1 - i.vertex.w) * lerp(.52, .92, saturate(i.vertex.y * 2.2))); o.pos = TransformWorldToHClip(o.ws); o.uv = float2(_Wrap.x + i.uv.x * _Wrap.y, i.uv.y);
            o.col = half4(i.color.rgb * 1.35, i.color.a); o.fog = AlpFog(o.ws); o.to = ALP_SUN; o.sun = ALP_SUNLIGHT; o.shade = ALP_SHADELIGHT;
            o.high = AlpSky(float3(0, 1, 0)); o.low = AlpSky(normalize(float3(-o.to.x, .12, o.to.z))); half storm = max(step(1500, o.ws.y), _AlpMist); // up where the car travels, and wherever the fog has closed in, there is no sun: both cars look the same then
            o.sun *= 1 - storm; o.shade = lerp(o.shade, half3(.50, .57, .68), storm); o.high = lerp(o.high, half3(.64, .71, .82), storm); o.low = lerp(o.low, half3(.55, .63, .75), storm); return o; // two tastes of the sky are enough for a mirror this small
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 g = normalize(i.n.xyz); AlpSurface s = AlpSheet(i.uv, i.ws, g); half3 n = s.n, v = normalize(_WorldSpaceCameraPos - i.ws), r = reflect(-v, n), c = s.color * i.col.rgb; half nv = saturate(dot(n, v)), hollow = i.col.a;
            half open = smoothstep(.22, .62, hollow), sun = saturate(dot(n, i.to)) * saturate(dot(g, i.to) * 6 + .3) * open;
            half3 white = i.sun * .55 + i.shade; // what the snow all round throws back
            half3 fill = i.shade * (1.45 + .35 * n.y) + white * saturate(.45 - n.y * .55) * .6;
            half soft = .06 + s.rough * .5; half3 sky = lerp(i.low, i.high, smoothstep(-.02, .85, r.y)), mirror = lerp(white * .85, sky, smoothstep(-soft, soft, r.y + .02));
            half3 f0 = lerp(.04, c, s.metal), o = c * (1 - s.metal) * (i.sun * sun + fill * hollow) + mirror * AlpMirror(f0, s.rough, nv) * saturate(hollow * 1.25 - .1);
            o += f0 * i.sun * (AlpGlint(n, v, i.to, max(s.rough, .16)) * sun);
            half3 lamp = half3(.72, .50, .36) * (i.n.w * hollow); o = lerp(o, c * (1 - s.metal) * lamp + lerp(half3(.20, .13, .08), half3(.60, .68, .80), smoothstep(-soft, soft, r.y - .05)) * AlpMirror(f0, s.rough, nv) * hollow, step(.1, i.n.w)); // a door's inner side belongs to the room
            half glow = step(ALP_GLOW, i.uv.y); o = lerp(o, c * half3(1.5, 1.35, 1.1), glow);
            return half4(lerp(o, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
} }

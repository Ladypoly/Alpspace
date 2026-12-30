// The heart: crystal with light in it. It still beats, twelve times a minute. Colour: r how much it glows, g hollows, b how much it moves, a how far along a sinew.
Shader "Alpspace/DragonHeart" {
Properties { _Rush ("The dragon breathes", Float) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "DragonKit.hlsl"
        CBUFFER_START(UnityPerMaterial) half _Rush; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; half4 col : TEXCOORD1; half4 fog : TEXCOORD2; half3 n : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); half beat = DragonBeat(_Time.y - i.color.a * .5); float3 ws = TransformObjectToWorld(i.vertex.xyz); o.n = TransformObjectToWorldNormal(i.normal);
            ws += o.n * (i.color.b * (beat * .42 + .06 * sin(_Time.y * .9))); o.ws = ws; o.pos = TransformWorldToHClip(DragonReach(ws)); o.col = half4(i.color.rg, beat, i.color.a); o.fog = DragonFog(ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 v = normalize(_WorldSpaceCameraPos - i.ws), n = normalize(cross(ddy(i.ws), ddx(i.ws))), s = normalize(i.n); n *= dot(n, v) < 0 ? -1 : 1; n = normalize(lerp(s, n, .04));
            half f = 1 - saturate(dot(n, v)), core = saturate(dot(s, v)); half own = .5 + .5 * sin(dot(s, half3(3.1, 4.7, 2.3)) + 1.3 * sin(dot(i.ws, float3(.9, .5, .7)))); half beat = i.col.b * .85 + _Rush;
            half3 in_ = refract(-v, n, .72); float3 q = i.ws + in_ * 2.6; half veins = abs(sin(dot(q, float3(1.1, .55, .8)) + 1.7 * sin(dot(q, float3(-.5, .9, .6))))); veins = 1 - smoothstep(0, .16, veins); // threads of light deep in the crystal
            half3 deep = lerp(half3(.002, .045, .055), half3(.02, .34, .27), own * own * .7 + core * .3);
            half3 c = deep * (.35 + .5 * i.col.g) + DR_GREEN * (i.col.r * core * core * (.05 + own * .16 + beat * 1.2)) + half3(.75, 1, .85) * (i.col.r * (pow(core, 9) * (.20 + beat * 1.1) + veins * core * (.22 + beat * .9)));
            half3 r = reflect(-v, n); half g = saturate(dot(r, DR_SUN)); g *= g; g *= g; g *= g; c += DragonSkyColour(r) * (.16 + .30 * own * f + .55 * f * f * f) + DR_SUNLIGHT * (g * (.5 + own)) + half3(.35, .30, .55) * (saturate(r.y) * .10 * own);
            c = lerp(half3(.20, .15, .13) * (.5 + i.col.g) + DR_GREEN * (i.col.r * (.10 + beat * .9)), c, saturate(i.col.r * 1.6 - .2));
            return half4(lerp(c, i.fog.rgb, i.fog.a * .7), 1);
        }
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }

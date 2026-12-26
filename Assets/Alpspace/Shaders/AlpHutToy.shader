// Loose things of the hut: mug, stones, snowballs, bell. Same sheets and mirror as Alpspace/Hut, but no lightmap: two colours, light from
// above and from below, stand in for it. The material values stand outside UnityPerMaterial on purpose: that keeps the SRP Batcher off, so
// GPU instancing (tick it on the material) draws pieces that share a mesh in one go. _SKY mirrors the sky instead of the room.
Shader "Alpspace/HutToy" {
Properties {
    [NoScaleOffset] _MainTex ("Sheet: colour, smoothness in alpha", 2D) = "white" {}
    [NoScaleOffset] _Cube ("Room cube", Cube) = "black" {}
    _CubePos ("Cube taken from (world)", Vector) = (-3.2,1.7,-8.1,0)
    _BoxMin ("Room box min (world)", Vector) = (-9,0,-14.6,0)
    _BoxMax ("Room box max (world)", Vector) = (9,5.6,-1.5,0)
    [Toggle(_SKY)] _Sky ("Outdoors: mirrors the sky", Float) = 0
    _LightUp ("Light from above (linear)", Vector) = (.46,.36,.29,0)
    _LightDown ("Light from below (linear)", Vector) = (.14,.11,.09,0)
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma shader_feature_local_fragment _SKY
        #include "Alp.hlsl"
        #include "AlpShine.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURECUBE(_Cube); SAMPLER(sampler_Cube);
        half4 _Cube_HDR, _LightUp, _LightDown; float4 _CubePos, _BoxMin, _BoxMax;
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 fog : TEXCOORD2; float3 ws : TEXCOORD3; half3 n : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(i.normal);
            o.uv = i.uv; o.col = i.color; o.fog = AlpFog(o.ws); return o;
        }
        half3 Shoulder(half3 x) { return lerp(x, 1 - .5 * exp((.5 - x) * 1.3333), step(.5, x)); }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv);
            half3 alb = t.rgb * i.col.rgb * 2, n = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.ws);
            half3 light = lerp(_LightDown.rgb, _LightUp.rgb, n.y * .5 + .5);
            half metal = saturate(i.col.a * 2 - 1), gloss = t.a * saturate(i.col.a * 2), polish, rough = AlpRough(gloss, polish), lit = dot(light, half3(.3, .59, .11)); float3 r = reflect(-v, n);
            #if defined(_SKY)
            half3 room = lerp(lerp(half3(.55, .56, .62), AlpSky(r), saturate(r.y * 8 + .5)), half3(.52, .56, .66), rough * rough); // snow below, sky above
            #else
            float3 k = max((_BoxMax.xyz - i.ws) / r, (_BoxMin.xyz - i.ws) / r);
            half3 sun = AlpLampOn(r, i.ws, _BoxMin.xyz, _BoxMax.xyz, alb, metal, rough, gloss);
            r = i.ws + r * min(k.x, min(k.y, k.z)) - _CubePos.xyz;
            half3 room = DecodeHDREnvironment(SAMPLE_TEXTURECUBE_LOD(_Cube, sampler_Cube, r, rough * (1.7 - .7 * rough) * 6), _Cube_HDR); room = AlpRoomFor(room, metal);
            #endif
            half3 c = AlpBody(alb, light, metal) + AlpShineOn(alb, metal, gloss, polish, saturate(dot(n, v)), room) * saturate(.15 + lit * 1.6);
            #if defined(_SKY)
            c += AlpSunOn(r, alb, metal, rough, gloss);
            #else
            c += sun;
            #endif
            c = Shoulder(c);
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }

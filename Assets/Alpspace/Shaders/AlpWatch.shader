// The flying lift chair and its cat (tools/watch/chair.py, tools/WatchBuild.cs). One mesh, one sheet, one draw. The mesh holds the cat twice: full in position and normal, breathed out in uv1 and uv2. How full it is right
// now is the object's height less one, how far the bell swings its width less one: both are taken out again here, so nothing is really stretched. Only cloth, ears, tail and bell stir; the seat never does.
Shader "Alpspace/Watch" {
Properties { [NoScaleOffset] _MainTex ("Sheet", 2D) = "white" {} _Probe ("Lit by the probes round it", Range(0,1)) = 1 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Cull Off
    HLSLINCLUDE
    #include "Alp.hlsl"
    CBUFFER_START(UnityPerMaterial) half _Probe; CBUFFER_END
    struct A { float4 vertex : POSITION; float3 normal : NORMAL; half4 color : COLOR; float2 uv : TEXCOORD0; float3 flat_ : TEXCOORD1; float3 flatN : TEXCOORD2; float2 more : TEXCOORD3; UNITY_VERTEX_INPUT_INSTANCE_ID };
    void Breathe(A i, out float3 ws, out float3 n) {
        float4x4 m = GetObjectToWorldMatrix(); float3 X = float3(m._m00, m._m10, m._m20), Y = float3(m._m01, m._m11, m._m21), Z = float3(m._m02, m._m12, m._m22), at = float3(m._m03, m._m13, m._m23);
        float full = saturate(length(Y) - 1), swing = saturate(length(X) - 1); X = normalize(X); Y = normalize(Y); Z = normalize(Z);
        float t = _Time.y; // in full precision: in a half it would stutter after an hour
        float3 p = lerp(i.flat_, i.vertex.xyz, full); n = lerp(i.flatN, i.normal, full); half3 w = i.color.rgb;
        float ruffle = sin(t * 2.6 + p.x * 3.1 + p.z * 2.3) * .6 + sin(t * 4.1 - p.y * 4.3) * .4; // over the cloth
        p += n * (ruffle * .010 + sin(t * 1.1) * .012) * w.x; p.xz += float2(sin(t * .8), sin(t * .63 + 1)) * .018 * w.x * full; // it breathes, and leans a little in the wind
        float flick = pow(saturate(sin(t * .9) * .5 + .5), 12) * sin(t * 17); p.xz += float2(flick * .016 + sin(t * 1.3) * .010, sin(t * 1.7) * .012) * w.y * (full * .6 + .4); // an ear twitches, the tail's tip moves
        if (w.z > .001) { float a = sin(t * 11) * swing * swing * .6; p.x += sin(a) * w.z * .2; p.y += (1 - cos(a)) * w.z * .2; }
        ws = at + X * p.x + Y * p.y + Z * p.z; n = normalize(X * n.x + Y * n.y + Z * n.z);
    }
    ENDHLSL
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/AmbientProbe.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half3 lit : TEXCOORD1; half4 fog : TEXCOORD2; half3 n : TEXCOORD3; half3 view : TEXCOORD4; half3 what : TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 ws, n; Breathe(i, ws, n);
            o.pos = TransformWorldToHClip(ws); o.uv = i.uv; o.n = n; o.view = GetCameraPositionWS() - ws; half cloth = i.color.r;
            half3 day = ALP_SUNLIGHT * 1.1 * lerp(saturate(dot(n, ALP_SUN)), saturate(dot(n, ALP_SUN) * .7 + .3), cloth) + lerp(half3(.46, .48, .56), ALP_SHADELIGHT * 1.9, n.y * .5 + .5); // the sun comes through cloth a little
            o.lit = lerp(day, SampleSH(n) * 1.25, _Probe * .82) + i.more.y * 2.2; o.what = half3(i.color.a, i.more.x, 1 - i.more.y); o.fog = AlpFog(ws); return o;
        }
        half4 frag(V i, half face : VFACE) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 art = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv).rgb, n = normalize(i.n), v = normalize(i.view), r = reflect(-v, n); half edge = pow(1 - saturate(dot(n, v)), 4), gloss = i.what.x, metal = i.what.y; art += half3(.62, .36, .10) * saturate(metal * 8 - 7); /* pure metal is black in a baked sheet: here that is the brass */
            half3 sky = DecodeHDREnvironment(SAMPLE_TEXTURECUBE_LOD(unity_SpecCube0, samplerunity_SpecCube0, r, (1 - gloss) * 6), unity_SpecCube0_HDR);
            half3 c = art * i.lit * (1 - metal * .6) + sky * lerp(half3(.04, .04, .04) + edge * .5, art * 2, metal) * gloss * i.what.z + ALP_SUNLIGHT * pow(saturate(dot(r, ALP_SUN)), 10 + gloss * 60) * gloss * .8 * lerp(1, .4, _Probe) * i.what.z;
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
    Pass {
        Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ZWrite On ColorMask R
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        struct V { float4 pos : SV_POSITION; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 ws, n; Breathe(i, ws, n); o.pos = TransformWorldToHClip(ws); return o; }
        half4 frag(V i) : SV_Target { return 0; }
        ENDHLSL
    }
} }

// Window glass: frost growing in from the edges and a faint mirror of the room. Not lightmapped, casts nothing in the bake.
Shader "Alpspace/HutGlass" {
Properties {
    [NoScaleOffset] _MainTex ("Frost in alpha", 2D) = "black" {}
    _Frost ("Frost colour", Color) = (.68,.75,.85,.92)
    [NoScaleOffset] _Cube ("Room cube", Cube) = "black" {}
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURECUBE(_Cube); SAMPLER(sampler_Cube);
        CBUFFER_START(UnityPerMaterial) half4 _Frost, _Cube_HDR; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 v : TEXCOORD1; half3 n : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(ws); o.uv = i.uv; o.v = _WorldSpaceCameraPos - ws; o.n = TransformObjectToWorldNormal(i.normal);
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half a = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv).a * _Frost.a; half3 v = normalize(i.v), n = normalize(i.n); n *= sign(dot(n, v));
            half f = 1 - saturate(dot(n, v)); f = .04 + .7 * f * f * f * f * f;
            half3 room = DecodeHDREnvironment(SAMPLE_TEXTURECUBE_LOD(_Cube, sampler_Cube, reflect(-v, n), 1), _Cube_HDR);
            return half4(_Frost.rgb * a + room * f * (1 - a), a);
        }
        ENDHLSL
    }
} }

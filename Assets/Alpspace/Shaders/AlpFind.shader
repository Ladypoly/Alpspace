// The light round a special board that waits on its mountain (AL_Find, tools/SpecialScene.cs): a round glow behind it and a thin light standing over it. Both sheets turn to the eye in here and breathe slowly.
// UV: x, y the corner (-1 to 1), z 0 the glow, 1 the standing light.
Shader "Alpspace/Find" {
Properties { [HDR] _Tint ("Colour", Color) = (1.0,.78,.34,1) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" "DisableBatching"="True" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        CBUFFER_START(UnityPerMaterial) half4 _Tint; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 at = TransformObjectToWorld(float3(0, 0, 0)), e = GetCameraPositionWS() - at; float d = length(e); e /= max(d, .01);
            float3 side = normalize(cross(float3(0, 1, 0), e) + float3(1e-4, 0, 0)), up = cross(e, side); float wide = clamp(d * .012, .35, 1.6);
            float3 ws = i.uv.z < .5 ? at + (side * i.uv.x + up * i.uv.y) * 2.2 - e * .5 : at + side * i.uv.x * wide + float3(0, (i.uv.y * .5 + .5) * 18, 0);
            o.pos = TransformWorldToHClip(ws); o.uv = float4(i.uv.xy, i.uv.z, (.82 + .18 * sin(_Time.y * 1.6)) * saturate((d - 1.5) * .5) * saturate((500 - d) * .01)); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half a;
            if (i.uv.z < .5) { half r = saturate(1 - length(i.uv.xy)); half ring = saturate(1 - abs(r - .28) * 9); a = r * r * .75 + ring * ring * .35; }
            else { half x = 1 - abs(i.uv.x), y = 1 - (i.uv.y * .5 + .5); a = x * x * y * y * .55; }
            a = saturate(a * i.uv.w); return half4(_Tint.rgb * a, a * .45);
        }
        ENDHLSL
    }
} }

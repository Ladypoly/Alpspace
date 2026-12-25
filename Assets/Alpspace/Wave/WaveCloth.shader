// Frozen sails, shrouds, nets and the lace a thrown lip tears into. Cut out; both sides seen. Colour: rgb the light (baked by our own script), a how much sun soaks through.
Shader "Alpspace/WaveCloth" {
Properties { [NoScaleOffset] _MainTex ("Cloth", 2D) = "white" {} _Lace ("1: the lip of a wave", Float) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="TransparentCutout" "Queue"="AlphaTest" }
    Pass {
        Cull Off AlphaToMask On
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "WaveKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        CBUFFER_START(UnityPerMaterial) half _Lace; CBUFFER_END
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 fog : TEXCOORD2; half3 n : TEXCOORD3; float3 ws : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(o.ws); o.uv = i.uv; o.col = i.color; o.n = TransformObjectToWorldNormal(i.normal); o.fog = WaveFog(o.ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv); half3 n = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.ws); half side = dot(n, v) > 0 ? 1 : -1; n *= side;
            half front = saturate(dot(n, WAVE_SUN)), back = saturate(dot(-n, WAVE_SUN)), to = saturate(dot(-v, WAVE_SUN)); half3 c; half a;
            UNITY_BRANCH if (_Lace > .5) { // colour: r how far out, g the crest's shade. The further out, the more holes
                half web = t.g * .8 + t.r * .35; a = web - i.col.r * 1.02 + .12; 
                c = lerp(half3(.12, .55, .46), half3(.80, .93, .90), saturate(t.g * .8 + i.col.r * .7)) * (WAVE_SHADELIGHT * 1.25 + WAVE_SUNLIGHT * i.col.g * (front * .8 + back * .55 + to * to * .6));
            } else { a = t.a - .42; c = t.rgb * (WAVE_SHADELIGHT * 1.25 * (.8 + .3 * n.y) + WAVE_SUNLIGHT * i.col.r * (front + back * i.col.a * half3(.75, .55, .36))); }
            a = saturate(a / max(fwidth(a), .0001) + .5); clip(a - .05);
            return half4(lerp(c, i.fog.rgb, i.fog.a), a);
        }
        ENDHLSL
    }
} }

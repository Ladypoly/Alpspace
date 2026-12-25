#include "RailsKit.hlsl"
// What a bake sees of a material: its colour. Set ALP_META_COLOR(uv, color) before including.
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/MetaInput.hlsl"
TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
struct MetaV { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : TEXCOORD1; };
MetaV metaVert(AlpIn i) { MetaV o; o.pos = UnityMetaVertexPosition(i.vertex.xyz, i.light, i.light); o.uv = i.uv; o.col = i.color; return o; }
half4 metaFrag(MetaV i) : SV_Target { half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv); UnityMetaInput m; m.Albedo = ALP_META_COLOR(t, i.col); m.Emission = 0; return UnityMetaFragment(m); }

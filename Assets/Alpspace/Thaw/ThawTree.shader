// Spruce and larch. Near: a mesh of 12 x 12 trees that is laid over the land round the eye again and again; a small picture says which of them stand and what they are.
// Far (_Far 1): one upright picture for each tree. Both know the same distance to change over.
// near vertex: metres of a tree one metre high; colour: shade, sway, -, heart; uv2: slot. far vertex: foot of the tree; uv: corner; uv2: height, kind + variant; colour r: light
Shader "Alpspace/ThawTree" {
Properties {
    [NoScaleOffset] _MainTex ("Boughs and whole trees", 2D) = "white" {} [NoScaleOffset] _Trees ("What stands where", 2D) = "black" {} [NoScaleOffset] _Height ("Height", 2D) = "black" {}
    _Far ("Far trees", Float) = 0 _Switch ("Changes at", Float) = 51
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="TransparentCutout" "Queue"="AlphaTest" }
    Pass {
        Cull Off
        AlphaToMask On
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "ThawKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); float4 _MainTex_TexelSize; TEXTURE2D(_Trees);
        CBUFFER_START(UnityPerMaterial) float _Far, _Switch; CBUFFER_END
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; float2 slot : TEXCOORD1; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half3 lit : TEXCOORD1; half4 fog : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        #define WOOD float2(-1100, 2300)
        half3 Tint(float2 xz) { float2 h = Hash2(floor(xz * 7)); return half3(.98 + h.x * .34, .90 + h.y * .20, 1.02 + h.x * .10); }
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 at = ThawAt(), head = ThawHead(), ws; float2 eye = head.xz - at.xz; float3 shine; float sunny;
            if (_Far > .5) {
                float3 foot = i.vertex.xyz + at; float high = i.slot.x; float2 to = head.xz - foot.xz; float d = length(to); to /= max(d, .01);
                float2 side = float2(-to.y, to.x);
                ws = foot + float3(side.x, 0, side.y) * ((i.uv.x - .5) * .54 * high); ws.y += (i.uv.y * 1.05 - .05) * high;
                if (d < _Switch) ws = foot - float3(0, 30, 0);
                o.uv = float2((i.slot.y + lerp(.004, .996, i.uv.x)) / 8, lerp(.002, .498, i.uv.y)); sunny = i.color.r;
                float facing = dot(to, normalize(ALP_SUN.xz)) * .5 + .5; // sunlit from the front, dark against the light
                shine = ALP_SUNLIGHT * sunny * lerp(.75, 1.75, facing) * (.75 + .35 * i.uv.y) + ALP_SHADELIGHT * 1.9; shine *= Tint(foot.xz - at.xz);
            } else {
                float2 cell = floor(eye / 10), at0 = (cell - 6 - i.slot); cell = i.slot + ceil(at0 / 12) * 12; // the one place this tree may stand in within 60 m
                int2 p = (int2)round(cell - WOOD / 10); float4 k = 0; if (all(p >= 0) && p.x < 220 && p.y < 310) k = _Trees.Load(int3(p, 0));
                float2 xz = (cell + .5) * 10 + (k.xy - .5) * 10; float high = k.z * 24 + 4; float a = round(k.w * 255) - 1, larch = step(119.5, a); sunny = saturate((a - larch * 120) / 118);
                float3 q = i.vertex.xyz, l = q; float bough = i.uv.x < .97 && i.color.a < .5; float r = length(q.xz);
                l.y += .30 * r * bough; l.xz *= bough > .5 ? .84 : 1; if (larch > .5) q = l; o.uv = i.uv; o.uv.x += .5 * larch * (i.uv.x < .97);
                float turn = Hash2(cell).x * 6.2832, s = sin(turn), c = cos(turn); q.xz = float2(q.x * c - q.z * s, q.x * s + q.z * c);
                float y = Field(xz) - .25; ws = float3(xz.x, y, xz.y) + at + q * high;
                if (a < -.5 || distance(xz, eye) >= _Switch) ws = float3(xz.x, y - 40, xz.y) + at;
                ws = AlpSway(ws, i.color.g * i.color.g * high * .012, 1.1);
                float3 out_ = normalize(float3(q.x, .10 + .22 * r, q.z) + 1e-4);
                float sun = saturate(dot(out_, ALP_SUN) * .62 + .42), through = saturate(dot(normalize(ws - _WorldSpaceCameraPos), ALP_SUN)); through *= through * through;
                shine = (ALP_SUNLIGHT * sunny * (sun * 1.55 + through * .55) + ALP_SHADELIGHT * 1.7) * i.color.r * (i.color.a > .5 ? .80 : 1); shine *= Tint(xz);
            }
            o.lit = shine; o.pos = TransformWorldToHClip(ThawReach(ws)); o.fog = ThawFog(ws);
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv);
            float2 dx = ddx(i.uv * _MainTex_TexelSize.zw), dy = ddy(i.uv * _MainTex_TexelSize.zw); half mip = max(0, .5 * log2(max(dot(dx, dx), dot(dy, dy))));
            c.a *= 1 + mip * .22; // smaller pictures lose their fine needles: keep the tree as full
            half a = saturate((c.a - .42) / max(fwidth(c.a), .02) + .5); clip(a - .1);
            return half4(lerp(c.rgb * i.lit, i.fog.rgb, i.fog.a), a);
        }
        ENDHLSL
    }
} }

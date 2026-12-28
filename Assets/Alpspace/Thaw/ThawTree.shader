// Spruce and larch. Near: a mesh of 12 x 12 trees that is laid over the land round the eye again and again; a small picture says which of them stand and what they are.
// Far (_Far 1): one upright picture for each tree. Both know the same distance to change over.
// near vertex: metres of a tree one metre high; colour: shade, sway, -, heart; uv2: slot. far vertex: foot of the tree; uv: corner; uv2: height, kind + variant; colour r: light
Shader "Alpspace/ThawTree" {
Properties {
    [NoScaleOffset] _MainTex ("Boughs and whole trees", 2D) = "white" {} [NoScaleOffset] _Trees ("What stands where", 2D) = "black" {} [NoScaleOffset] _Height ("Height", 2D) = "black" {}
    _Far ("Far trees", Float) = 0 _Switch ("Changes at", Float) = 51 _Wood ("Where the picture lies: x, z, cells", Vector) = (-1100, 2300, 220, 310) _Cell ("Metres a tree has", Float) = 10 _Snow ("Snowed picture", Range(0,1)) = 0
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
        CBUFFER_START(UnityPerMaterial) float _Far, _Switch, _Cell, _Snow; float4 _Wood; CBUFFER_END
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; float2 slot : TEXCOORD1; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half3 lit : TEXCOORD1; half4 fog : TEXCOORD2; half3 sun : TEXCOORD3; half4 side : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        #define UNDER true
        half3 Tint(float2 xz) { float2 h = Hash2(floor(xz * 7)); return lerp(half3(.98 + h.x * .34, .90 + h.y * .20, 1.02 + h.x * .10), (.92 + h.y * .12).xxx, _Snow); }
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 at = ThawAt(), head = ThawHead(), ws; float2 eye = head.xz - at.xz; float3 shine; float sunny, warm = lerp(1.75, 1.45, _Snow), cool = lerp(1.35, 1.38, _Snow);
            if (_Far > .5) {
                float3 foot = i.vertex.xyz + at; float high = i.slot.x; float2 to = head.xz - foot.xz; float d = length(to); to /= max(d, .01);
                float2 side = float2(-to.y, to.x);
                ws = foot + float3(side.x, 0, side.y) * ((i.uv.x - .5) * .54 * high); ws.y += (i.uv.y * 1.05 - .05) * high;
                if (d < _Switch) ws = foot - float3(0, 30, 0);
                o.uv = float2((i.slot.y + lerp(.004, .996, i.uv.x)) / 8, lerp(.002, .498, i.uv.y)); sunny = lerp(i.color.r, 1, .45 * _Snow);
                half3 tint = Tint(foot.xz - at.xz) * (.80 + .30 * i.uv.y); shine = ALP_SHADELIGHT * cool * tint; o.sun = ALP_SUNLIGHT * sunny * warm * tint;
                o.side = half4(i.uv.x * 2 - 1, .06 + .94 * (1 - i.uv.y), dot(side, ALP_SUN.xz), dot(to, ALP_SUN.xz)); // a picture of a cone: frag finds which way each part of it faces
            } else {
                float2 cell = floor(eye / _Cell), at0 = (cell - 6 - i.slot); cell = i.slot + ceil(at0 / 12) * 12; // the one place this tree may stand in within 60 m
                int2 p = (int2)round(cell - _Wood.xy / _Cell); float4 k = 0; if (all(p >= 0) && p.x < _Wood.z && p.y < _Wood.w) k = _Trees.Load(int3(p, 0));
                float2 xz = (cell + .5) * _Cell + (k.xy - .5) * _Cell; float high = k.z * 24 + 4; float a = round(k.w * 255) - 1, larch = step(119.5, a); sunny = lerp(saturate((a - larch * 120) / 118), 1, .45 * _Snow);
                float3 q = i.vertex.xyz, l = q; float bough = i.uv.x < .97 && i.color.a < .5; float r = length(q.xz);
                l.y += .30 * r * bough; l.xz *= bough > .5 ? .84 : 1; if (larch > .5) q = l; o.uv = i.uv; o.uv.x += .5 * larch * (i.uv.x < .97);
                float turn = Hash2(cell).x * 6.2832, s = sin(turn), c = cos(turn); q.xz = float2(q.x * c - q.z * s, q.x * s + q.z * c);
                float y = Field(xz) - .25; ws = float3(xz.x, y, xz.y) + at + q * high;
                if (a < -.5 || distance(xz, eye) >= _Switch) ws = float3(xz.x, y - 40, xz.y) + at;
                ws = AlpSway(ws, i.color.g * i.color.g * high * .012, 1.1);
                float3 out_ = normalize(float3(q.x, .10 + .22 * r, q.z) + 1e-4);
                float through = saturate(dot(normalize(ws - _WorldSpaceCameraPos), ALP_SUN)); through *= through * through;
                half3 tint = Tint(xz) * lerp(i.color.r, sqrt(i.color.r), _Snow) * (i.color.a > .5 ? .80 : 1);
                shine = (ALP_SHADELIGHT * cool + ALP_SUNLIGHT * sunny * through * .5) * tint; o.sun = ALP_SUNLIGHT * sunny * warm * tint; o.side = half4(0, 1, 0, dot(out_, ALP_SUN) - ALP_SUN.y * .3);
            }
            o.lit = shine; o.pos = TransformWorldToHClip(ThawReach(ws)); o.fog = ThawFog(ws);
            return o;
        }
        half4 frag(V i, bool front : SV_IsFrontFace) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv);
            float2 dx = ddx(i.uv * _MainTex_TexelSize.zw), dy = ddy(i.uv * _MainTex_TexelSize.zw); half mip = max(0, .5 * log2(max(dot(dx, dx), dot(dy, dy))));
            c.a *= 1 + mip * .22; // smaller pictures lose their fine needles: keep the tree as full
            if (_Snow > .5 && _Far < .5 && front == UNDER && i.uv.x < .97) c.rgb = c.rgb * .30 + half3(.03, .06, .04); // no snow under a bough
            half t = clamp(i.side.x / max(i.side.y, .06), -1, 1), to = t * i.side.z + sqrt(1 - t * t) * i.side.w + ALP_SUN.y * .3; // one side of a tree in the sun, the other in blue shade
            half3 lit = i.lit + i.sun * smoothstep(-.25, .80, to);
            half a = saturate((c.a - .42) / max(fwidth(c.a), .02) + .5); clip(a - .1);
            return half4(lerp(c.rgb * lit, i.fog.rgb, i.fog.a), a);
        }
        ENDHLSL
    }
} }

// Rolling stock. A train (_Travel above 0) runs along its own x axis from _Lo to _Hi; its wheels roll as far as it goes, rods and crossheads follow the cranks, the two sides a quarter turn apart.
// uv2: the middle it turns about; uv3: how it moves (tools/slopes/rails_train.py) and by how much. Standing stock has sunlight per corner in the colour's alpha.
Shader "Alpspace/Rails/Train" {
Properties { [NoScaleOffset] _MainTex ("Picture, own light in alpha", 2D) = "white" {} _Travel ("Metres per round, 0 stands", Float) = 0 _Period ("Seconds per round", Float) = 24 _Phase ("Start", Float) = 0 _Lo ("From", Float) = -50 _Hi ("To", Float) = 50 _SunY ("The sun reaches down to", Float) = -9 _Dim ("Metres of tunnel", Float) = 9 _Hang ("Hangs on a rope", Float) = 0 _CurveY ("How the track rises off its chord", Vector) = (0,0,0,0) _CurveZ ("How it bends off it", Vector) = (0,0,0,0) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "RailsKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        CBUFFER_START(UnityPerMaterial) float _Travel, _Period, _Phase, _Lo, _Hi, _SunY, _Dim, _Hang; float4 _CurveY, _CurveZ; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float2 turn : TEXCOORD1; float2 kind : TEXCOORD2; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 lit : TEXCOORD1; half4 fog : TEXCOORD2; half4 shine : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 p = i.vertex.xyz, n = i.normal; half seen = 1, sunlit = i.color.a;
            if (_Travel > 0) {
                float head = _Lo + frac(RailTime() / _Period + _Phase) * _Travel; int k = (int)round(i.kind.x);
                if (k == 1 || k == 4) { float a = -head / max(i.kind.y, .05) + (k == 4 && p.z < 0 ? 1.5708 : 0), c = cos(a), s = sin(a); float2 q = p.xy - i.turn; p.xy = i.turn + float2(q.x * c - q.y * s, q.x * s + q.y * c); n.xy = float2(n.x * c - n.y * s, n.x * s + n.y * c); }
                else if (k > 1) { float a = -head / .92 + (p.z < 0 ? 1.5708 : 0); float2 off = float2(cos(a), sin(a)) * i.kind.y; p.x += off.x; p.y += k == 2 ? off.y : k == 5 ? off.y * saturate((i.turn.x + 3.27 - i.vertex.x) / 3.27) : 0; }
                else p.y += sin(RailTime() * 9 + i.vertex.x * .4) * .010 * saturate(p.y - 1);
                float s = p.x + head; p.x = clamp(s, _Lo, _Hi); seen = saturate(min(s - _Lo, _Hi - s) / _Dim); seen *= seen;
                sunlit = smoothstep(_SunY - .7, _SunY + .7, p.y); float X = p.x; float t_ = X / max(_Lo + _Hi, 1); p.y += dot(_CurveY, float4(1, t_, t_ * t_, t_ * t_ * t_)); p.z += dot(_CurveZ, float4(1, t_, t_ * t_, t_ * t_ * t_));
            }
            float3 ws = TransformObjectToWorld(p); n = TransformObjectToWorldNormal(n); o.pos = TransformWorldToHClip(RailReach(ws)); o.uv = i.uv; o.fog = AlpFog(ws);
            float3 v = normalize(_WorldSpaceCameraPos - ws), r = reflect(-v, n); half f = 1 - saturate(dot(n, v)); f *= f * f;
            half open = _Travel > 0 ? saturate(.35 + i.vertex.y * .25 + _Hang) : saturate(.80 + .35 * n.y); // under the frames it is dark
            half3 sky = ALP_SHADELIGHT * (1.05 + .55 * n.y) + half3(.16, .10, .06) * saturate(.4 - n.y); // blue from above, warm light thrown back by the snow from below
            o.lit = half4(i.color.rgb * (ALP_SUNLIGHT * (saturate(dot(n, ALP_SUN)) * sunlit) + sky * open) * seen, seen);
            r.y = abs(r.y); o.shine = half4(AlpSky(r) * (.05 + .55 * f) * open * seen, pow(saturate(dot(n, normalize(v + ALP_SUN))), 32) * sunlit * seen); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv); half l = dot(t.rgb, .333);
            half3 c = t.rgb * lerp(i.lit.rgb * 1.15, half3(2.7, 2.05, 1.35) * max(i.lit.a, .0), t.a) + (i.shine.rgb + ALP_SUNLIGHT * i.shine.w * .9) * (.35 + l) * (1 - t.a);
            i.fog.a *= (1 - t.a * .5) * saturate(i.lit.a * 4 + .0); return RailOut(c, i.fog);
        }
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }

// What a running train throws into the air. Every card belongs to a puff that left the train a while ago and stays where it was made, so the plume hangs along the line behind the engine.
// Place: where on the train it leaves. uv: corner. uv1: its turn among the others, kind (0 smoke and steam from the chimney, 1 steam from a cylinder, 2 snow from the plough, 3 the lamp's glow, 4 snow whirled up by the wheels, 6 the bow a rotary plough throws: _Travel far, _Period down, _Phase high). uv2: two numbers of its own.
// Picture: 2 x 2 puffs; r lit from the right, g lit from above, b lit from behind, a thick.
Shader "Alpspace/Rails/Steam" {
Properties { [NoScaleOffset] _MainTex ("Puffs", 2D) = "gray" {} _Travel ("Metres per round", Float) = 200 _Period ("Seconds per round", Float) = 10 _Phase ("Start", Float) = 0 _Stand ("Waits", Float) = 0 _Lo ("From", Float) = -50 _Hi ("To", Float) = 50 _SunY ("The sun reaches down to", Float) = -9 _CurveY ("How the track rises off its chord", Vector) = (0,0,0,0) _CurveZ ("How it bends off it", Vector) = (0,0,0,0) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-10" }
    Pass {
        Blend One OneMinusSrcAlpha
        ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "RailsKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        CBUFFER_START(UnityPerMaterial) float _Travel, _Period, _Phase, _Lo, _Hi, _SunY, _Stand; float4 _CurveY, _CurveZ; CBUFFER_END
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; float2 turn : TEXCOORD1; float2 own : TEXCOORD2; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 sun : TEXCOORD2; half4 at : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            int k = (int)round(i.turn.y); float t = RailTime(), life = k == 0 ? 4.4 : k == 1 ? 1.5 : k == 2 ? 1.5 : k == 5 ? 1.1 : k == 6 ? 2.7 : 1.3, age = k == 3 ? 0 : frac(t / life + i.turn.x) * life, v = _Travel / _Period;
            float head = _Stand > .5 ? 0 : _Lo + frac((t - age) / _Period + _Phase) * _Travel, a = age / life; float3 p = i.vertex.xyz; float x = head + p.x; half in_ = step(_Lo + 1, x) * step(x, _Hi - 1); // nothing leaves a train that is in its tunnel
            float2 w = i.own * 2 - 1; float r; half3 c = 1; half thick;
            if (k == 0) { p += float3(v * .30 * (1 - exp(-age * 2.2)) / 2.2 * 2, 4.6 * (1 - exp(-age * 2.0)) + 1.5 * age, w.x * (.3 + age * .7)); p.xy += float2(-.5, .1) * age; r = .55 + 3.1 * (1 - exp(-age * 1.0)) * (.7 + .6 * i.own.y); thick = smoothstep(0, .02, a) * pow(max(1 - a, 0), 1.1) * .95; c = lerp(half3(.52, .50, .52), 1, saturate(a * 4 + i.own.x * .6)); }
            else if (k == 1) { p += float3(v * .20 * age, .25 + 1.0 * age, sign(p.z) * (1.8 * (1 - exp(-age * 3)) + .3)); r = .22 + 1.15 * a * (.7 + .6 * i.own.y); thick = (1 - a) * smoothstep(0, .06, a) * .72; }
            else if (k == 2) { float up = 6.2 + 3.4 * i.own.y; p += float3(v * .45 * age, up * age - 5.6 * age * age, sign(p.z) * (3.2 + 4.2 * i.own.x) * age); r = .35 + 1.5 * a; thick = (1 - a) * smoothstep(0, .05, a) * .95; }
            else if (k == 3) { r = 2.4; thick = 0; }
            else if (k == 5) { p += float3(v * .3 * age, 3.4 * (1 - exp(-age * 3)) + .6 * age, (i.own.x - .5) * age * 1.6); r = .16 + 1.5 * a; half blow = frac((t - age) / 11); thick = (1 - a) * step(blow, .13) * .9; } // the whistle
            else if (k == 6) { p += float3(_Travel * a, _Period * a + 4 * _Phase * a * (1 - a), w.x * (.5 + 3.2 * a)); r = .5 + 2.5 * a * (.7 + .6 * i.own.y); thick = smoothstep(0, .04, a) * (1 - a * a) * .8; }
            else { p += float3(v * .25 * age, .5 * age, sign(p.z) * .8 * age); r = .35 + 1.0 * a; thick = (1 - a) * a * 1.5; }
            if (_Stand > .5 && (k == 2 || k == 4)) thick = 0;
            p.x = clamp(p.x + head, _Lo, _Hi); if (_Stand < .5) { float X = p.x; float t_ = X / max(_Lo + _Hi, 1); p.y += dot(_CurveY, float4(1, t_, t_ * t_, t_ * t_ * t_)); p.z += dot(_CurveZ, float4(1, t_, t_ * t_, t_ * t_ * t_)); } float3 ws = TransformObjectToWorld(p), look = ws - _WorldSpaceCameraPos; float l = length(look); look /= max(l, .01);
            float3 side = normalize(cross(float3(0, 1, 0), look)), up = cross(look, side); float an = k == 3 ? 0 : i.own.x * 6.28 + age * (i.own.y - .5) * .9; float2 q = i.uv * 2 - 1, e = float2(q.x * cos(an) - q.y * sin(an), q.x * sin(an) + q.y * cos(an));
            half near = saturate(l * .22 - .5); in_ *= near; // gone before it could cover the view
            float3 at = ws - look * (k == 3 ? .5 : 0) + (side * e.x + up * e.y) * r * in_; o.pos = TransformWorldToHClip(RailReach(at));
            half4 fog = AlpFog(ws); half back = saturate(dot(look, ALP_SUN)); back *= back; half reach = smoothstep(_SunY - 1, _SunY + 1.5, p.y);
            half3 s = ALP_SUN; half2 to = half2(dot(s, side), dot(s, up)); to = half2(to.x * cos(an) + to.y * sin(an), -to.x * sin(an) + to.y * cos(an)); // the sun in the card's own axes
            o.sun = half4(to, saturate(dot(s, look)) , reach); o.col = half4(c, thick * in_); o.at = half4(q, k == 3 ? in_ * saturate(dot(-look, TransformObjectToWorldDir(float3(1, 0, 0))) * 1.6 + .1) : 0, back);
            o.uv = (i.uv * .96 + .02 + float2(i.own.x > .5, i.own.y > .5)) * .5; o.col.rgb = c; o.at.w = back; o.sun.w = reach * (1 - fog.a); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            UNITY_BRANCH if (i.at.z > .001) { half d = dot(i.at.xy, i.at.xy), g = saturate(1 - d); half3 lamp = half3(1.0, .72, .36) * (g * g * g * .55 + pow(max(g, 0), 24) * 1.8) * i.at.z; return half4(lamp, 0); }
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv);
            half side = lerp(1 - t.r, t.r, saturate(i.sun.x * .5 + .5)), top = lerp(1 - t.g, t.g, saturate(i.sun.y * .5 + .5)), lit = lerp((side + top) * .5, t.b, i.sun.z * .8);
            half a = saturate(t.a * 1.25) * i.col.a; a *= saturate((t.a - (1 - i.col.a) * .55) * 3);
            half3 c = i.col.rgb * (lerp(half3(.52, .52, .62), ALP_SHADELIGHT * 1.35, saturate(i.sun.w * 2)) + ALP_SUNLIGHT * (lit * (.75 + i.at.w * 1.6)) * i.sun.w);
            return half4(RailTone(c) * a, a);
        }
        ENDHLSL
    }
} }

// The ghost of the dragon, made of the same light as the aurora: thin where one looks through it, bright along its edges, with streaks that run through it. Bones frame by frame as in AlpAct; the length of a turn is how much of it there is.
Shader "Alpspace/DragonGhost" {
Properties { [NoScaleOffset] _MainTex ("Not used", 2D) = "white" {} [NoScaleOffset] _Bones ("Bones, frame by frame", 2D) = "black" {} _T ("Seconds", Float) = 0 _Fps ("Frames a second", Float) = 20 _Frames ("Frames", Float) = 1 _Idle ("Not used", Float) = 0 _Wrap ("Not used", Float) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-1" "DisableBatching"="True" "IgnoreProjector"="True" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma target 3.5
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "DragonActAir.hlsl"
        TEXTURE2D_FLOAT(_Bones);
        CBUFFER_START(UnityPerMaterial) float _T, _Fps, _Frames; half _Idle, _Wrap; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float4 bone : TEXCOORD1; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 own : TEXCOORD0; half3 n : TEXCOORD1; half3 v : TEXCOORD2; half3 on : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        float3 Turned(float4 q, float3 v) { return v + 2 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
        float Bone(float b, float f, inout float3 v, inout float3 n) {
            int i = (int)f, j = min(i + 1, (int)_Frames - 1), r = (int)(b + .5) * 2; float w = f - i;
            float4 p = lerp(LOAD_TEXTURE2D_LOD(_Bones, int2(i, r), 0), LOAD_TEXTURE2D_LOD(_Bones, int2(j, r), 0), w), q = lerp(LOAD_TEXTURE2D_LOD(_Bones, int2(i, r + 1), 0), LOAD_TEXTURE2D_LOD(_Bones, int2(j, r + 1), 0), w);
            float l = max(length(q), 1e-4); q /= l; v = Turned(q, v) * p.w + p.xyz; n = Turned(q, n); return l;
        }
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float f = clamp(_T * _Fps, 0, _Frames - 1.001); float3 v = i.vertex.xyz, n = i.normal; float l = Bone(i.bone.x, f, v, n);
            UNITY_BRANCH if (i.bone.z > .001) { float3 u = i.vertex.xyz, m = i.normal; Bone(i.bone.y, f, u, m); v = lerp(v, u, i.bone.z); n = lerp(n, m, i.bone.z); }
            float3 ws = TransformObjectToWorld(v); float3 to = _WorldSpaceCameraPos - ws; float d = length(to); o.pos = TransformWorldToHClip(ws); o.own = i.vertex.xyz; o.n = TransformObjectToWorldDir(n, false); o.v = to / max(d, .01); o.on = half3(saturate(l - .02), i.bone.w > 1 ? smoothstep(9, 34, d) * .75 : smoothstep(6, 40, d), i.bone.w); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 n = normalize(i.n); half edge = 1 - abs(dot(n, normalize(i.v))); half rim = edge * edge * edge; float3 p = i.own;
            if (i.on.z > 2.5) { half core = (1 - edge) * (1 - edge) * saturate((i.own.y + .62) * 1.3) * (1 - smoothstep(.24, .38, i.own.y)); return half4(lerp(half3(.10, 1.0, .58), half3(.85, 1, .94), core) * (core * i.on.x * i.on.y * 1.1), core * i.on.y * .35); } // a streak of light: bright inside, no rim
            UNITY_BRANCH if (i.on.z > 1) { // the breath: tongues of cold fire that stream outwards, torn at their ends
                float a2 = atan2(p.y - 7.5 - .27 * p.x + .004 * p.x * p.x, p.z), x = p.x * .045 - _T * 2.6; half w1 = sin(a2 * 5 + x * 3.1 + 1.3 * sin(x * 1.7 + a2 * 2)), w2 = sin(a2 * 9 - x * 5.3 + 1.6 * sin(x * 2.9 - a2 * 3)), w3 = sin(a2 * 16 + x * 11 + 2 * w1);
                half fire = saturate(w1 * .55 + w2 * .33 + w3 * .16 + .22 - .55 * saturate(p.x / 132 - .35)); fire *= smoothstep(0, 9, p.x + 2) * (1 - smoothstep(96, 131, p.x)); half hot = fire * fire;
                half3 b = lerp(lerp(half3(.05, .34, .85), half3(.10, 1.0, .58), saturate(fire * 1.5)), half3(.86, 1, .95), hot * .85); half k = fire * i.on.x * i.on.y; return half4(b * k * 1.15, saturate(k * .55));
            }
            // edges glow, streaks run from nose to tail and out along the wings
            half s = sin(p.x * .55 + sin(p.z * .31 + _T * 1.1) * 2.2 + _T * 5.5) * sin(abs(p.z) * .42 + sin(p.x * .23 - _T * .9) * 1.8 - _T * 2.1); s = s * .5 + .5; s *= s;
            half far = saturate((abs(p.z) - 4) / 55); half3 c = lerp(half3(.10, 1.0, .52), half3(.34, .36, 1.0), far * .85); c = lerp(c, half3(.72, 1, .88), rim * .75);
            half a = (.17 + .40 * s + 1.25 * rim) * i.on.x * i.on.y; return half4(c * a, saturate(a * .55));
        }
        ENDHLSL
    }
} }

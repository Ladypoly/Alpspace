// Who shows the open trick in the board TRICK SCHOOL: the carved rider with board, skis or sled, pressed flat into the picture. He moves by _Motion alone: for each movement 25 rows, for each joint a turn, a place and a size
// (tools/school/motion.py). In a special his board and its prop bend by the game's own sums (AlpUber.hlsl). _PROP: the prop itself, the same mesh the ride uses. UV0: joint, other joint, its share, length; UV1: part, who.
Shader "Alpspace/SchoolRider" {
Properties { [NoScaleOffset] _Table ("Where things lie", 2D) = "black" {} [NoScaleOffset] _Motion ("Movements", 2D) = "black" {} [Toggle(_PROP)] _Prop ("The prop of a special", Float) = 0 [Enum(Off,0,Back,2)] _Cull ("Cull", Float) = 2 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" "DisableBatching"="True" }
    Cull [_Cull]
    HLSLINCLUDE
    #pragma target 4.5
    #pragma multi_compile_instancing
    #pragma shader_feature_local_vertex _PROP
    #include "AlpSchool.hlsl"
    #include "AlpStunt.hlsl"
    CBUFFER_START(UnityPerMaterial) half _Prop, _Cull; CBUFFER_END
    TEXTURE2D_FLOAT(_Motion);
    #ifdef _PROP
    struct A { float4 vertex : POSITION; float3 normal : NORMAL; half4 color : COLOR; float2 a : TEXCOORD0; float2 b : TEXCOORD1; float2 c : TEXCOORD2; UNITY_VERTEX_INPUT_INSTANCE_ID };
    #else
    struct A { float4 vertex : POSITION; float3 normal : NORMAL; half4 color : COLOR; float4 bone : TEXCOORD0; float4 part : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
    #endif
    float3 Spin(float4 q, float3 v) { float3 t = 2 * cross(q.xyz, v); return v + q.w * t + cross(q.xyz, t); }
    float4 Row(float x, float2 at) { return lerp(LOAD_TEXTURE2D_LOD(_Motion, int2(x + .5, at.x + .5), 0), LOAD_TEXTURE2D_LOD(_Motion, int2(x + .5, at.x + 1.5), 0), at.y); }
    bool Move(A i, out float3 p, inout float3 n, bool lit) {
        float4 clip = Tab(_SchoolClip, 16); p = 0;
        #ifdef _PROP
        float who = 0;
        #else
        float who = i.part.y, tag = i.part.x; if (who > clip.y - .5 || tag > .5 && tag < 9.5 && abs(tag - clip.z) > .5) return false;
        #endif
        float first = clip.x + who * 25, rest = LOAD_TEXTURE2D_LOD(_Motion, int2(30, first + .5), 0).z, s = _SchoolAt < 2 ? frac(_SchoolAt) : min(_SchoolAt - 2, rest), f = clamp(s * 24, 0, 23.999); float2 at = float2(first + floor(f), frac(f));
        float4 far = Row(30, at), air = Row(28, at); Stunt q = (Stunt)0; q.m = clip.w; q.s = s; q.wind = air.w; q.down = air.xyz; q.room = far.y; float3 v = i.vertex.xyz;
        #ifdef _PROP
        StuntProp(q, i.a, i.b, i.c, v, n, lit); float4 t = Row(24, at), u = Row(25, at); t = normalize(t); p = Spin(t, v) * u.w + u.xyz; n = Spin(t, n);
        #else
        if (tag > 9.5 && abs(tag - 10 - far.w) > .5) return false;
        if (tag > .5 && tag < 3.5 && q.m > .5) StuntBoard(q, v, n, lit);
        float4 t = normalize(Row(i.bone.x * 2, at)), u = Row(i.bone.x * 2 + 1, at); p = Spin(t, v) * u.w + u.xyz; float3 m = Spin(t, n);
        if (i.bone.z > .001) { t = normalize(Row(i.bone.y * 2, at)); u = Row(i.bone.y * 2 + 1, at); p = lerp(p, Spin(t, v - float3(0, 0, i.bone.w)) * u.w + u.xyz, i.bone.z); m = lerp(m, Spin(t, n), i.bone.z); }
        n = m;
        #endif
        n = normalize(n + float3(0, 0, -1e-5)); float4 box = Tab(0, 17); p.xy = box.xy + clamp(p.xy, -box.zw * .5 - .012, box.zw * .5 + .012); p.z = -.022 + clamp(far.x * p.z, -.0185, .0185); return true;
    }
    ENDHLSL
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        struct V { float4 pos : SV_POSITION; half3 col : TEXCOORD0; half4 fog : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o = (V)0; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 p, n = i.normal; if (!Move(i, p, n, true)) { o.pos = float4(2, 2, 2, 1); return o; }
            float3 ws = TransformObjectToWorld(p); o.pos = TransformWorldToHClip(ws); half3 c = i.color.rgb;
            #ifndef _PROP
            c *= c;
            #endif
            o.col = c * SchoolLight(p, n); o.fog = AlpFog(ws); return o;
        }
        half4 frag(V i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); return half4(lerp(i.col, i.fog.rgb, i.fog.a), 1); }
        ENDHLSL
    }
    Pass {
        Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ColorMask R
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        struct V { float4 pos : SV_POSITION; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o = (V)0; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 p, n = i.normal; o.pos = Move(i, p, n, false) ? TransformWorldToHClip(TransformObjectToWorld(p)) : float4(2, 2, 2, 1); return o; }
        half4 frag(V i) : SV_Target { return 0; }
        ENDHLSL
    }
} }

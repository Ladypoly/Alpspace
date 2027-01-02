// Everything on the board TRICK SCHOOL that is neither letters nor rider: one mesh, one picture. UV0: picture, kind, number; UV1: how the corner lies on its thing; colour: the root of it, a: a picture with holes over the colour.
Shader "Alpspace/School" {
Properties { [NoScaleOffset] _MainTex ("Sheet", 2D) = "white" {} [NoScaleOffset] _Table ("Where things lie", 2D) = "black" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" "DisableBatching"="True" }
    HLSLINCLUDE
    #pragma target 4.5
    #pragma multi_compile_instancing
    #include "AlpSchool.hlsl"
    struct A { float4 vertex : POSITION; float3 normal : NORMAL; half4 color : COLOR; float4 uv : TEXCOORD0; float4 q : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
    struct O { float3 p; float3 c; float2 uv; float dim; bool on; }; // all float: with half in here the Quest (Vulkan) compiler breaks, tools/AlpVulkan.cs
    #define TILE 1
    #define TAB 2
    #define KEY 3
    #define MARK 4
    #define STEP 5
    #define CARDICON 6
    #define INFO 7
    #define ARROW 8
    #define BAR 9
    #define WALL 10
    #define KNOB 11
    #define POINT 12
    float2 In(float4 box, float2 k) { return lerp(box.xy, box.zw, k); }
    // the same sums as look() in tools/school/build.py
    O Place(A i) {
        O o; o.p = i.vertex.xyz; o.c = i.color.rgb * i.color.rgb; o.uv = i.uv.xy; o.dim = 0; o.on = true; int kind = (int)(i.uv.z + .5); float id = floor(i.uv.w + .5); float4 q = i.q;
        if (kind == 0) return o;
        float cards = step(_SchoolPage, .5), keys = step(.5, _SchoolKeys); float4 size = Tab(16, 1), page = Tab(20 + _SchoolPage, 1);
        if (kind == TILE || kind == MARK) {
            if (id > page.y - .5) { o.on = false; return o; }
            float4 b = Tab(page.x * 10 + id, 0); float sel = abs(id - _SchoolPick) < .5, shut = Bit(_SchoolShut, id); o.p.z -= .014 * sel;
            if (kind == TILE) {
                float low = cards ? size.y : size.z; bool under = q.y < 0 && abs(i.vertex.z + .034) < .0005 && (q.z > 1.5 && q.z < 2.5 || q.z > .5 && q.z < 1.5 && abs(i.vertex.y) > .0265);
                o.p.xy += b.xy + q.xy * b.zw * .5; if (under) o.p.y += low - size.z; if (q.z > .5 && q.z < 1.5) o.c = lerp(INK, GOLD, sel);
                if (q.z > 1.5 && q.z < 2.5) { float2 lo = b.xy - b.zw * .5 + float2(size.y, low), hi = b.xy + b.zw * .5 - size.y; o.uv = In(Tab(id, 2 + _SchoolPage), (o.p.xy - lo) / (hi - lo)); o.dim = shut; }
            } else {
                float way = cards ? 0 : Tab(16 + id, 2 + _SchoolPage).x; o.on = q.x < .5 ? Bit(_SchoolDone, id) > .5 : q.x < 1.5 ? shut > .5 : way > .5;
                o.p.xy += b.xy + float2((b.z * .5 - .058) * (q.x > 1.5 || cards ? -1 : 1), b.w * .5 - .058); if (q.x > 1.5) o.uv += Tab(keys * 8 + way, 13).xy - Tab(1, 13).xy;
            }
        } else if (kind == TAB || kind == POINT) {
            float t = kind == TAB ? id : _SchoolPage; float4 b = Tab(keys * 8 + t - 1, 1); if (t < .5 || b.z < .01) { o.on = false; return o; }
            if (kind == POINT) { o.p.xy += float2(b.x, b.y - b.w * .5 + .004); return o; }
            float sel = abs(t - _SchoolPage) < .5; o.p.xy += b.xy + q.xy * b.zw * .5; o.p.z -= .012 * sel; if (q.z > .5 && q.z < 1.5) o.c = lerp(INK, GOLD, sel);
            if (q.z > 1.5 && q.z < 2.5) { float lo = b.y - b.w * .5 + .082, hi = b.y + b.w * .5 - .008; o.uv = In(Tab(t, 11), float2(.5 + (o.p.x - b.x) / size.x, (o.p.y - lo) / (hi - lo))); }
        } else if (kind == STEP) {
            if (id > 8.5) { o.on = _SchoolMine > .5; return o; }
            float n = _SchoolIcons < .5 ? 0 : _SchoolIcons < 32 ? 1 : _SchoolIcons < 1024 ? 2 : _SchoolIcons < 32768 ? 3 : 4, far = n < 1.5 ? 1.24 : min(.56, 1.27 / n), pic = fmod(floor((_SchoolIcons + .01) / exp2(5 * id)), 32);
            o.on = id < n - .5; o.p.x += Tab(1, 17).z + (id - (n - 1) * .5) * far; o.uv = In(Tab(pic, 12), q.xy * .5 + .5);
        } else if (kind == CARDICON) {
            float4 b = Tab(keys * 8 + id, 15); o.on = cards > .5 && b.w > .5; o.p.xy = b.xy + q.xy * b.z; o.p.z -= .014 * (abs(floor(id * .5) - _SchoolPick) < .5); o.uv = In(Tab(keys * 8 + id, 14), q.xy * .5 + .5);
        } else if (kind == KEY) {
            float sel = id < 2.5 ? abs(id - _SchoolSteer) < .5 : id < 3.5 ? _SchoolSteady > .5 : _SchoolRadio > .5; o.on = (id > 2.5 || keys < .5) && (q.z < 8.5 || sel > .5); if (q.z > .5 && q.z < 1.5) o.c = lerp(INK, GOLD, sel); if (q.z > 1.5 && q.z < 2.5 && id > 3.5) o.dim = .75 * (1 - sel);
        } else if (kind == INFO) o.on = keys > .5;
        else if (kind == ARROW) { o.on = abs(id - _SchoolArrow) < .5; o.c *= 1 + .55 * step(_SchoolAt, 2) * smoothstep(.72, 1, 1 - abs(frac(_SchoolAt * 2) * 1.7 - .25 - q.x)); }
        else if (kind == BAR || kind == KNOB) {
            float4 b = Tab(1, 17); float x = lerp(b.x, b.y, _SchoolCareer); if (kind == BAR) { o.on = _SchoolCareer > .02; if (q.x > 0) o.p.x += max(x, b.x + .037) - b.y; }
            else if (id < .5) { o.p.x += x; o.c = CREAM; } else o.on = _SchoolCareer < .999;
        } else if (kind == WALL) o.c = lerp(Tab(30 + _SchoolPage, 1).rgb, half3(.838, .905, 1), q.y) * q.x;
        return o;
    }
    ENDHLSL
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 lit : TEXCOORD2; half4 fog : TEXCOORD3; float4 ice : TEXCOORD4; float3 n : TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o = (V)0; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); O q = Place(i); if (!q.on) { o.pos = float4(2, 2, 2, 1); return o; }
            float3 ws = TransformObjectToWorld(q.p); o.pos = TransformWorldToHClip(ws); o.uv = q.uv; o.col = half4(q.c, i.color.a); o.lit = half4(SchoolLight(q.p, i.normal), q.dim); o.fog = AlpFog(ws);
            // the sign stands shrunk (0.75) at the trick ramp and full size at the hut: at the ramp its wooden trim is ice
            o.ice = float4(ws, step(length(unity_ObjectToWorld._m00_m10_m20), .9)); o.n = TransformObjectToWorldNormal(i.normal); return o;
        }
        float Grain(float3 p) { float3 c = floor(p), f = frac(p); f *= f * (3 - 2 * f); float n = dot(c, float3(1, 57, 113));
            float4 a = frac(sin(n + float4(0, 1, 57, 58)) * 43758.5453), b = frac(sin(n + 113 + float4(0, 1, 57, 58)) * 43758.5453);
            return lerp(lerp(lerp(a.x, a.y, f.x), lerp(a.z, a.w, f.x), f.y), lerp(lerp(b.x, b.y, f.x), lerp(b.z, b.w, f.x), f.y), f.z); }
        // glacier ice: clear deep blue with milky clouds inside, thin white cracks, bright along its edges and where it is seen aslant
        float3 Ice(float3 p, float3 n, float2 uv) {
            float3 v = normalize(GetCameraPositionWS() - p); n = normalize(n);
            float3 in_ = p - v * .06; float cloud = Grain(in_ * 7) * .65 + Grain(in_ * 17) * .35, crack = 1 - smoothstep(0, .035, abs(Grain(p * float3(9, 5, 9) + 11) - .5));
            float rim = pow(saturate(1 - abs(dot(n, v))), 3), edge = smoothstep(.62, 1, abs((uv.y - .036) / .034)), glint = pow(saturate(dot(reflect(-v, n), normalize(float3(.3, .8, -.5)))), 24);
            float3 c = lerp(float3(.035, .17, .31), float3(.30, .62, .80), smoothstep(.3, .85, cloud));
            c = lerp(c, float3(.62, .84, .95), saturate(max(n.y, 0) * .8 + rim * .8)); // frost lies on top
            return c + crack * .22 + edge * float3(.22, .48, .58) + glint * .7;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); half4 t = SAMPLE_TEXTURE2D_BIAS(_MainTex, sampler_MainTex, i.uv, -.4); half3 c = lerp(t.rgb * i.col.rgb, lerp(i.col.rgb, t.rgb, t.a), step(.5, i.col.a));
            c = lerp(c, dot(c, half3(.2126, .7152, .0722)) * .20, i.lit.w); c *= i.lit.rgb;
            if (i.ice.w > .5 && i.uv.y < .074) c = Ice(i.ice.xyz, i.n, i.uv) * lerp(.75, 1, saturate(i.col.g * 1.2));
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
    Pass {
        Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ColorMask R
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        struct V { float4 pos : SV_POSITION; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o = (V)0; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); O q = Place(i); o.pos = q.on ? TransformWorldToHClip(TransformObjectToWorld(q.p)) : float4(2, 2, 2, 1); return o; }
        half4 frag(V i) : SV_Target { return 0; }
        ENDHLSL
    }
} }

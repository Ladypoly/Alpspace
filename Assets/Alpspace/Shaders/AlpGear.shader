// Boards, skis, flags and bells: moving things, so lit per vertex by the same sun and sky the slope was baked with.
Shader "Alpspace/Gear" {
Properties { [NoScaleOffset] _MainTex ("Sheet", 2D) = "white" {} _Spin ("Turns on the spot (bells)", Float) = 0 _Glow ("Own light", Range(0,2)) = 0 _Flutter ("Loose cloth flutters", Range(0,1)) = 1 _Foil ("Print shimmers like foil", Range(0,2)) = 0 _Turn ("Turns round its length (the show frame)", Float) = 0 _Room ("Stands in the gondola, under its lamps", Range(0,1)) = 0 [Toggle] _Stunt ("A board that does specials (AlpStunt.hlsl)", Float) = 0 _Probe ("Lit and mirrored by the probes round it (tools/ProbeBuild.cs)", Range(0,1)) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    HLSLINCLUDE
    #include "Alp.hlsl"
    #include "AlpStunt.hlsl"
    CBUFFER_START(UnityPerMaterial) half _Spin, _Glow, _Flutter, _Foil, _Turn, _Probe, _Room, _Stunt; CBUFFER_END
    ENDHLSL
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/AmbientProbe.hlsl" // SampleSH: the light of the probes
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; half4 color : COLOR; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half3 lit : TEXCOORD1; half3 shine : TEXCOORD2; half4 fog : TEXCOORD3; float sheen : TEXCOORD4; half4 ray : TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 p = i.vertex.xyz, n = i.normal;
            if (_Spin > 0) { float a = _Time.y * _Spin, s = sin(a), c = cos(a); p.xz = float2(c * p.x + s * p.z, c * p.z - s * p.x); n.xz = float2(c * n.x + s * n.z, c * n.z - s * n.x); p.y += sin(_Time.y * 2) * .12; }
            if (_Turn > 0) { float a = _Time.y * _Turn, s = sin(a), c = cos(a); p.y -= .03; p.xy = float2(c * p.x - s * p.y, s * p.x + c * p.y); p.y += .03; n.xy = float2(c * n.x - s * n.y, s * n.x + c * n.y); }
            Stunt q = (Stunt)0; bool wild = false; if (_Stunt > .5) { wild = StuntOn(q); if (wild) StuntBoard(q, p, n, true); } // a special bends and throws the board about, in here alone
            float3 ws = wild ? StuntWorld(q, p) : TransformObjectToWorld(p);
            half cloth = saturate(1 - i.color.a * 12) * saturate(p.x * 1.2) * step(_Spin, .01) * _Flutter * (wild ? 0 : 1); // the loose edge of a banner
            float w = _Time.y * 6 + p.y * 2.3 - p.x * 3 + ws.x;
            ws += TransformObjectToWorldDir(float3(0, 0, 1)) * cloth * sin(w) * .13;
            half3 N = wild ? mul(q.turn, n) : TransformObjectToWorldNormal(n); N = normalize(N + TransformObjectToWorldDir(float3(1, 0, 0)) * cloth * cos(w) * .45);
            half3 lamp = normalize(TransformObjectToWorldDir(float3(0, 1, 0)) + half3(0, 1.1, 0)), sun = _Room > .5 ? lamp : ALP_SUN; // the gondola's lamps hang over its middle, where the deck looks
            half3 view = normalize(GetCameraPositionWS() - ws), h = normalize(view + sun);
            o.pos = TransformWorldToHClip(ws); o.uv = i.uv;
            half3 light = half3(1.05, .86, .62) * saturate(dot(N, ALP_SUN) * .9 + .1) + lerp(half3(.42, .46, .58), half3(.36, .48, .72), N.y * .5 + .5);
            light = lerp(light, half3(1.02, .74, .47) * (saturate(dot(N, lamp)) * .72 + .06) + lerp(half3(.20, .12, .07), half3(.22, .20, .21), N.y * .5 + .5), _Room);
            light = lerp(light, SampleSH(N) * 1.25, _Probe * .82); // dark in a tunnel, orange by the lava; never quite black, for the board is what one steers by
            o.lit = i.color.rgb * light * .92 + i.color.rgb * _Glow;
            half shiny = i.color.a, rim = pow(1 - saturate(dot(N, view)), 4);
            o.shine = shiny * (half3(1, .9, .72) * pow(saturate(dot(N, h)), 40) * 1.3 + rim * half3(.35, .45, .6));
            o.shine *= 1 - .45 * _Probe; o.ray = half4(reflect(-view, N), shiny * _Probe * (.10 + .75 * rim)); o.fog = AlpFog(ws) * (1 - _Room); o.sheen = dot(view, float3(1.7, 1.1, 2.3)) + i.uv.y * 1.6 + i.uv.x * 3 + _Time.y * .16; return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 art = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv).rgb, c = art * i.lit + i.shine; c += DecodeHDREnvironment(SAMPLE_TEXTURECUBE_LOD(unity_SpecCube0, samplerunity_SpecCube0, i.ray.xyz, 1.5), unity_SpecCube0_HDR) * i.ray.w;
            half band = frac(i.sheen); // a rainbow that runs over the print as the board turns, brightest in a narrow stripe
            c += (.5 + .5 * cos(6.283 * (band + half3(0, .33, .67)))) * (art + .10) * (.35 + 1.5 * smoothstep(.75, 1, 1 - abs(band * 2 - 1))) * _Foil * step(.2505, i.uv.y);
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
    Pass { // as the stock one, but it knows a special
        Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ZWrite On ColorMask R
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        struct A { float4 vertex : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 p = i.vertex.xyz, n = 0; Stunt q = (Stunt)0; if (_Stunt > .5 && StuntOn(q)) { StuntBoard(q, p, n, false); p = StuntWorld(q, p); } else p = TransformObjectToWorld(p); o.pos = TransformWorldToHClip(p); return o; }
        half4 frag(V i) : SV_Target { return i.pos.z; }
        ENDHLSL
    }
} }

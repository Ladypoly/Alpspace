// Sculpted rock and ice with its light in the vertex colours. Three meshes of the same rocks, fine, middling, plain: every rock shows in just one of them, by how far it is.
// colour: light / 1.5, a snow lying on it. uv2: turn of the piece (cos, sin), z 1 for boulders. uv3: where the rock stands in this mesh
Shader "Alpspace/ThawRock" {
Properties { [NoScaleOffset] _MainTex ("Colour, crack shade in alpha", 2D) = "white" {} [NoScaleOffset] _Shape ("Facing, ice in alpha", 2D) = "bump" {} _From ("Shown from", Float) = 0 _To ("Shown to", Float) = 1000 _Stone ("Kind of stone", Color) = (1,1,1,1) }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "ThawKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Shape); SAMPLER(sampler_Shape);
        CBUFFER_START(UnityPerMaterial) half4 _Stone; float _From, _To; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float4 turn : TEXCOORD2; float2 mid : TEXCOORD3; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half2 turn : TEXCOORD1; half4 col : TEXCOORD2; half4 fog : TEXCOORD3; half4 eye : TEXCOORD4; half3 n : TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 at = ThawAt(), ws = TransformObjectToWorld(i.vertex.xyz); float2 mid = i.mid + at.xz;
            float d = distance(ThawHead().xz, mid);
            half gone = 1 - saturate((_To - d) / (_To * .12)) * (_To > 250); // the last of each kind sinks away instead of popping
            if (_To > 250) ws = lerp(ws, float3(mid.x, ws.y - 6, mid.y), i.turn.z > .5 || _To > 900 ? gone : 0);
            if (d < _From || d >= _To) ws = float3(mid.x, -9999, mid.y);
            o.pos = TransformWorldToHClip(ThawReach(ws)); o.uv = i.uv; o.turn = i.turn.xy; o.col = i.color; o.n = i.normal; o.fog = ThawFog(ws);
            o.eye.xyz = normalize(_WorldSpaceCameraPos - ws); half b = saturate(dot(-o.eye.xyz, ALP_SUN)); o.eye.w = b * b * b;
            return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv), s = SAMPLE_TEXTURE2D(_Shape, sampler_Shape, i.uv);
            half3 m = s.xyz * 2 - 1, n = half3(m.x * i.turn.x + m.z * i.turn.y, m.y, m.z * i.turn.x - m.x * i.turn.y);
            half3 baked = i.col.rgb * ALP_FARLIGHT; half ice = s.a, drift = smoothstep(.30, .70, i.col.a + (t.a - .7) * .5 + (n.y - .6) * .35 * step(.02, i.col.a));
            half snowy = saturate(t.b * 5 - 3.4); // snow painted into the picture: only the bare stone is tinted
            half3 c = lerp(t.rgb * lerp(lerp(1, _Stone.rgb, 1 - ice), half3(.80, .82, .85), snowy), half3(.86, .88, .91), drift);
            // the vertices know the smooth rock, the picture knows every crack: the sun is taken out and put back crack by crack
            half smooth = saturate(dot(normalize(i.n), ALP_SUN)), seen = saturate((baked.r - .20) / (max(smooth, .12) * .70)), open = min(t.a * 1.15, 1);
            baked += half3(.095, .105, .125) * open * (1 - drift); // the snow all round fills every shade
            half3 light = max(baked - ALP_SUNLIGHT * (seen * smooth), baked * .16) * open + ALP_SUNLIGHT * (saturate(dot(n, ALP_SUN)) * seen);
            half3 lit = c * light;
            half f = 1 - saturate(dot(n, i.eye.xyz)); f *= f;
            half3 soak = c * (half3(.07, .17, .21) + half3(.42, .66, .70) * (seen * (.18 + i.eye.w) + .10 * open)), flash = half3(1, .95, .85) * pow(saturate(dot(n, normalize(i.eye.xyz + ALP_SUN))), 48) * seen;
            lit += ice * (1 - drift) * (soak + half3(.20, .32, .48) * f + flash);
            return half4(lerp(lit, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
} }

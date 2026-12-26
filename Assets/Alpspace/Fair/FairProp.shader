// Everything built at the fair, one material: Cell.x says which picture a face takes (0 the strips of Trim, 1 the boards of Signs), Cell.y how much light of its own it has. Colour: root of half the tint; alpha: how far it flutters. Hang: what a cabin of the wheel hangs from.
Shader "Alpspace/FairProp" {
Properties {
    [NoScaleOffset] _MainTex ("Trim", 2D) = "white" {} [NoScaleOffset] _Signs ("Signs", 2D) = "white" {} [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {}
    _Ride ("0 stands, 1 wheel, 2 turns", Float) = 0 _Pace ("Degrees a second", Float) = 0 _Lamps ("Lamplight on a ride", Color) = (.62,.44,.26,1)
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    HLSLINCLUDE
        #include "FairKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Signs); SAMPLER(sampler_Signs); TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        CBUFFER_START(UnityPerMaterial) half4 _Lamps; float _Ride, _Pace; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float2 light : TEXCOORD1; float2 cell : TEXCOORD2; float2 hang : TEXCOORD3; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        float3 Move(A i, inout float3 n) { float3 p = FairRide(i.vertex.xyz, i.hang, _Ride, _Pace, n); if (i.color.a > .02) { float3 w = TransformObjectToWorld(p); float t = _Time.y * 3.1 + dot(w.xz, float2(.9, .7)); p += float3(sin(t) * .06, 0, sin(t * 1.27 + 1) * .11) * i.color.a; } return p; }
    ENDHLSL
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 fog : TEXCOORD2; half4 n : TEXCOORD3; float3 ws : TEXCOORD4; half4 cell : TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 n = i.normal, p = Move(i, n);
            o.ws = TransformObjectToWorld(p); o.pos = TransformWorldToHClip(o.ws); half strip = floor(i.uv.y * 16); o.uv = float4(i.uv, AlpLightUV(i.light)); half3 c = i.color.rgb; o.col = half4(c * c * 2, i.cell.y); o.n = half4(TransformObjectToWorldNormal(n), 0); o.fog = FairFog(o.ws);
            half snow = i.cell.x < .5 && strip > 5.5 && strip < 6.5, shine = i.cell.x < .5 && (strip > 4.5 && strip < 5.5 || strip > 11.5 && strip < 12.5); o.cell = half4(i.cell.x, snow, shine, i.color.a > .02); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float2 gx = ddx(i.uv.xy), gy = ddy(i.uv.xy); half3 t; UNITY_BRANCH if (i.cell.x > .5) t = SAMPLE_TEXTURE2D_GRAD(_Signs, sampler_Signs, i.uv.xy, gx, gy).rgb; else t = SAMPLE_TEXTURE2D_GRAD(_MainTex, sampler_MainTex, i.uv.xy, gx, gy).rgb;
            half3 n = normalize(i.n.xyz), v = normalize(_WorldSpaceCameraPos - i.ws);
            #if defined(LIGHTMAP_ON)
            half3 lit = lerp(FairNoBlack(AlpBakedLight(i.uv.zw)), half3(.30, .30, .38), i.cell.w);
            #else
            half3 lit = FAIR_SHADE + FAIR_MOONLIGHT * saturate(dot(n, FAIR_MOON)) + _Lamps.rgb * (_Ride > .5 ? .62 + .38 * dot(n, normalize(half3(0, -.45, -.9))) : 1);
            #endif
            half3 c;
            UNITY_BRANCH if (i.cell.y > .5) c = FairSnow(i.col.rgb * half3(.95, .97, 1), lit, i.ws, n, v, TEXTURE2D_ARGS(_Detail, sampler_Detail));
            else {
                c = t * i.col.rgb; half3 r = reflect(-v, n); half f = 1 - saturate(dot(n, v)); f *= f; half s = saturate(dot(r, FAIR_MOON)); s *= s; s *= s; s *= s; s *= s; half lum = dot(lit, half3(.3, .5, .2));
                half gleam = i.cell.z; half3 back = c; c = c * FairKnee(lit, .75, .6) * (1 - gleam * .25); // metal and gilding pick up lamps from all round, paint only a little of the sky
                half warm = saturate(dot(r, normalize(half3(.2, -.35, -.9))) * .5 + .5); warm *= warm; warm *= warm; c += (FairSkyColour(r) * (.06 + f * .35) + back * lit * warm * 1.9) * (gleam * .85 + .06) + half3(.62, .74, 1) * s * (.10 + gleam * .55) * saturate(lit.b * 2.5 - .2);
                half face = saturate(dot(n, v)); half3 own = back * i.col.a * (.95 + .95 * face); // brightest where one looks straight at it, as if lit from inside
                UNITY_BRANCH if (abs(i.col.a - .62) < .012) { // a ghost: light in its belly, one side in shade, its rim fading into the dark blue
                    half side = .5 + .5 * dot(n, normalize(half3(-.62, .55, -.35))); half3 deep = half3(.020, .050, .150); own = lerp(deep, back * 1.25, face * face) * (.14 + 1.15 * side * side); c = own + c * .10;
                } else c += own;
            }
            return half4(lerp(c, i.fog.rgb, i.fog.a * (1 - i.col.a * .5)), 1);
        }
        ENDHLSL
    }
    Pass {
        Name "META"
        Tags { "LightMode"="Meta" }
        Cull Off
        HLSLPROGRAM
        #pragma vertex mv
        #pragma fragment mf
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/MetaInput.hlsl"
        struct MV { float4 pos : SV_POSITION; float3 uv : TEXCOORD0; half3 col : TEXCOORD1; };
        MV mv(A i) { MV o; o.pos = UnityMetaVertexPosition(i.vertex.xyz, i.light, i.light); o.uv = float3(i.uv, i.cell.x); o.col = i.color.rgb * i.color.rgb * 2; return o; }
        half4 mf(MV i) : SV_Target { half3 t = i.uv.z > .5 ? SAMPLE_TEXTURE2D_LOD(_Signs, sampler_Signs, i.uv.xy, 2).rgb : SAMPLE_TEXTURE2D_LOD(_MainTex, sampler_MainTex, i.uv.xy, 2).rgb; UnityMetaInput m = (UnityMetaInput)0; m.Albedo = saturate(t * i.col); m.Emission = 0; return UnityMetaFragment(m); }
        ENDHLSL
    }
    Pass {
        Name "DepthOnly"
        Tags { "LightMode"="DepthOnly" }
        ZWrite On ColorMask R
        HLSLPROGRAM
        #pragma vertex dv
        #pragma fragment df
        #pragma multi_compile_instancing
        struct D { float4 pos : SV_POSITION; UNITY_VERTEX_OUTPUT_STEREO };
        D dv(A i) { D o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 n = 0; o.pos = TransformObjectToHClip(Move(i, n)); return o; }
        half4 df(D i) : SV_Target { return 0; }
        ENDHLSL
    }
} }

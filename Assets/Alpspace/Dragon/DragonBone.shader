// Bone an age old: grain and cracks, worn bright on its edges, brown in its hollows, moss in the shade, snow where the sky reaches it. Deep in its cracks something still glows, and it glows outwards from the heart at every beat.
// Colour: r ridge 1 hollow 0, g moss, b open to the sky, a distance from the heart. Far bones (_Far 1) carry their light in the colour and these four in the second coordinates. b open and looking down: ice under the snow bridge.
Shader "Alpspace/DragonBone" {
Properties { [NoScaleOffset] _MainTex ("Bone, cracks in alpha", 2D) = "white" {} [NoScaleOffset] _Shape ("Facing", 2D) = "bump" {} [NoScaleOffset] _Detail ("Snow R, ice G, rock B, glint A", 2D) = "gray" {} _Far ("Far", Float) = 0 _Rush ("The dragon breathes", Float) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #include "DragonKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Shape); SAMPLER(sampler_Shape); TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        CBUFFER_START(UnityPerMaterial) half _Far, _Rush; CBUFFER_END
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; float2 uv : TEXCOORD0; float4 light : TEXCOORD1; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; float3 ws : TEXCOORD1; half4 n : TEXCOORD2; half4 fog : TEXCOORD3; half4 own : TEXCOORD4; half3 lit : TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(DragonReach(o.ws)); o.uv = float4(i.uv, AlpLightUV(i.light.xy)); o.n.xyz = TransformObjectToWorldNormal(i.normal); o.fog = DragonFog(o.ws);
            o.own = _Far > .5 ? i.light : i.color; o.lit = i.color.rgb * ALP_FARLIGHT; half near = saturate(1.12 - o.own.a * 3.4); o.n.w = near * near * (.35 + 1.5 * DragonBeat(_Time.y - o.own.a * 3.2)); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy); half3 plain = normalize(i.n.xyz), n = plain, v = normalize(_WorldSpaceCameraPos - i.ws);
            half3 lit = _Far > .5 ? i.lit : DragonLight(i.uv.zw, plain); half ridge = i.own.r, open = i.own.b; half4 d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.ws.xz * .21);
            if (_Far < .5) { // the relief, turned by how the picture lies on the bone
                half2 k = SAMPLE_TEXTURE2D(_Shape, sampler_Shape, i.uv.xy).xy * 2 - 1; float3 px = ddx(i.ws), py = ddy(i.ws); float2 ux = ddx(i.uv.xy), uy = ddy(i.uv.xy);
                float3 a = cross(py, plain), b = cross(plain, px); float3 T = a * ux.x + b * uy.x, S = a * ux.y + b * uy.y; float m = rsqrt(max(max(dot(T, T), dot(S, S)), 1e-12)); n = normalize(plain + (half3)(T * m) * (k.x * 1.15) + (half3)(S * m) * (k.y * 1.15));
            }
            half3 light = DragonRelief(lit, plain, n);
            half3 c = t.rgb * lerp(half3(.66, .54, .42), half3(1.12, 1.11, 1.08), smoothstep(.08, .62, ridge + (t.g - .7) * .5));
            half moss = smoothstep(.38, .72, i.own.g + (d.b - .5) * .5 + (.5 - t.g) * .25); c = lerp(c, lerp(half3(.13, .12, .065), half3(.30, .30, .17), d.r), moss * .55);
            half snow = smoothstep(.50, .66, plain.y * .80 + (d.r - .5) * .40 + (n.y - plain.y) * .35 + (1 - ridge) * .10) * smoothstep(.35, .8, open);
            light = lerp(light, dot(light, half3(.35, .45, .2)).xxx, .22 * saturate(light.r - light.b)); c *= light; half f = 1 - saturate(dot(n, v)); half g = saturate(dot(reflect(-v, n), DR_SUN)); g *= g; g *= g; g *= g; c += (DR_SUNLIGHT * (g * .22 * saturate(lit.r * 1.4 - .35)) + DragonSkyColour(reflect(-v, plain)) * (f * f * f * .16)) * t.a * (1 - moss);
            half ice = smoothstep(.0, -.25, plain.y) * smoothstep(.93, .99, open); c = lerp(c, (half3(.05, .16, .22) + half3(.20, .36, .38) * d.g * f) * (lit * 1.5 + .06), ice);
            half4 e = d; c = lerp(c, DragonSnow(lit * .97, d, e, v), snow * (1 - ice));
            half vein = 1 - t.a; vein *= vein * (1 - snow); c += lerp(DR_GREEN, half3(.75, 1, .88), vein * vein * .7) * (vein * (i.n.w * 2.4 + _Rush * 3.5));
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
    Pass {
        Name "META"
        Tags { "LightMode"="Meta" }
        Cull Off
        HLSLPROGRAM
        #pragma vertex metaVert
        #pragma fragment metaFrag
        #define ALP_META_COLOR(t, c) t.rgb * .80
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial) half _Far, _Rush; CBUFFER_END
        #include "../Shaders/AlpMeta.hlsl"
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }

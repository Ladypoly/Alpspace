// The hut inside: colour sheet x lightmap, plus the room mirrored in it. The mirror picture is one cube, corrected for the room's box, and
// blurred by the surface's roughness. No realtime lights. Vertex colour: rgb tint (0.5 = as painted), a: 0 matte, 0.5 the sheet's own
// smoothness, 1 metal. The box lies along the world axes; the hut must not be turned.
// Outdoors (_SKY) the sky is mirrored instead of the room. Cloth in the wind (_SWAY) takes its weight from vertex alpha, so it can't shine.
Shader "Alpspace/Hut" {
Properties {
    [NoScaleOffset] _MainTex ("Sheet: colour, smoothness in alpha", 2D) = "white" {}
    [NoScaleOffset] _Detail ("Close-up detail, neutral at 0.5 (linear)", 2D) = "gray" {}
    _DetailMask ("Detail channel: wood R, cloth G, stone B, metal A", Vector) = (1,0,0,0)
    _DetailTile ("Detail repeats", Float) = 6
    _DetailAmount ("Detail strength", Range(0,1)) = 1
    _MetalDetail ("Metal and glossy paint take the soft detail (1 on HutStone, 0 elsewhere)", Range(0,1)) = 0
    [Toggle(_SHINE)] _Shine ("Mirrors the room", Float) = 1
    [NoScaleOffset] _Cube ("Room cube", Cube) = "black" {}
    _CubePos ("Cube taken from (world)", Vector) = (-3.2,1.7,-8.1,0)
    _BoxMin ("Room box min (world)", Vector) = (-9,0,-14.6,0)
    _BoxMax ("Room box max (world)", Vector) = (9,5.6,-1.5,0)
    [Toggle(_SKY)] _Sky ("Mirrors the sky instead (outdoors)", Float) = 0
    [Toggle(_SWAY)] _Sway ("Moves in the wind by vertex alpha", Float) = 0
    [Toggle(_BREATH)] _Breath ("Asleep: vertex alpha above .5 rises with the breath, below .5 twitches now and then; head (red), tail (green) and lids (blue) move for four seconds after the global time _AlpDog", Float) = 0
    _Head ("Foot of the neck (world), w: the way it looks, radians", Vector) = (0,0,0,0)
    _Skull ("Back of the skull (world)", Vector) = (0,0,0,0)
    [Toggle(_CLOTH)] _Cloth ("Soft rim of cloth and fur", Float) = 0
    [Toggle(_ALPHATEST_ON)] _Clip ("Cut out by alpha (fur)", Float) = 0
    _Cutoff ("Cut-out edge", Range(0,1)) = 0.4
    [Toggle(_GLOW)] _GlowOn ("Glows", Float) = 0
    _GlowAll ("Glow: 0 only the embers, 1 everything", Range(0,1)) = 0
    _GlowStrength ("Glow strength", Range(0,10)) = 5.5
    [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull", Float) = 2
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        Cull [_Cull]
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        #pragma shader_feature_local _SHINE
        #pragma shader_feature_local_vertex _SWAY
        #pragma shader_feature_local_vertex _BREATH
        #pragma shader_feature_local_fragment _SKY
        #pragma shader_feature_local_fragment _CLOTH
        #pragma shader_feature_local_fragment _ALPHATEST_ON
        #pragma shader_feature_local_fragment _GLOW
        #include "Alp.hlsl"
        #include "AlpShine.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Detail); SAMPLER(sampler_Detail); TEXTURECUBE(_Cube); SAMPLER(sampler_Cube);
        CBUFFER_START(UnityPerMaterial)
        half4 _DetailMask, _Cube_HDR; float4 _CubePos, _BoxMin, _BoxMax, _Head, _Skull; float _DetailTile; half _DetailAmount, _MetalDetail, _Cutoff, _GlowAll, _GlowStrength;
        CBUFFER_END
        float _AlpDog; // _Time.y at which the dog was last stroked, 0: never
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 col : TEXCOORD1; half4 fog : TEXCOORD2; float3 ws : TEXCOORD3; half3 n : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        // turns v up by `nod` and to the side by `turn`, both radians, as seen from a body that looks ahead
        float3 Nod(float3 v, float3 ahead, float3 side, float nod, float turn) {
            float2 c, s; sincos(float2(nod, turn), s, c); float x = dot(v, ahead), y = dot(v, side), x1 = x * c.x - v.y * s.x;
            return ahead * (x1 * c.y - y * s.y) + side * (x1 * s.y + y * c.y) + float3(0, x * s.x + v.y * c.x, 0);
        }
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz); o.n = TransformObjectToWorldNormal(i.normal); o.uv = float4(i.uv, AlpLightUV(i.light)); o.col = i.color;
            #if defined(_SWAY)
            float t = _Time.y * 2.6 - o.ws.x * 2.2;
            o.ws += float3(.08, .04, .42) * ((sin(t) + .4 * sin(t * 2.1 + o.ws.y * 1.7)) * i.color.a * (.35 + _AlpWind)); // both sides of a cloth move alike
            #endif
            #if defined(_BREATH)
            float b = frac(_Time.y * .19), tw = frac(_Time.y * .071); // in for two seconds, out for two, a rest; the ear every fourteen
            b = smoothstep(0, .38, b) * (1 - smoothstep(.42, .86, b)); tw = saturate(1 - abs(tw - .5) * 22) * sin(_Time.y * 34);
            o.ws += TransformObjectToWorldNormal(i.normal) * (saturate(i.color.a * 2 - 1) * b * .017 + saturate(1 - i.color.a * 2) * tw * .008);
            // Stroked: neck and head come up off the paws and turn to whoever looks, the eyes open, the tail beats the hide 4.3 times a second.
            // Colour here is no tint: r neck (0 to .5) and head (.5 to 1), g tail, b eyelids (next picture of the strip at the top of the coat).
            float a = _Time.y - _AlpDog, on = (_AlpDog > 0 && a > 0 && a < 4) ? 1 : 0; float up = on * smoothstep(0, .4, a) * (1 - smoothstep(3.1, 3.9, a));
            float wag = on * step(.95, a) * (1 - smoothstep(3.2, 3.4, a)) * (1 - .26 * (a - .95)) * abs(sin((a - .95) * 13.509));
            float3 ahead = float3(sin(_Head.w), 0, cos(_Head.w)), side = float3(ahead.z, 0, -ahead.x);
            #if defined(USING_STEREO_MATRICES)
            float3 eye = .5 * (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]); // the same for both eyes
            #else
            float3 eye = _WorldSpaceCameraPos;
            #endif
            float3 to = eye - _Skull.xyz; float turn = up * (.70 * dot(to, side) / max(.3, length(to.xz)) + .03 * sin(a * 3)), wn = saturate(i.color.r * 2), wh = saturate(i.color.r * 2 - 1);
            o.n = Nod(o.n, ahead, side, -.50 * up * wh, .6 * turn * wh); o.n = Nod(o.n, ahead, side, .92 * up * wn, .4 * turn * wn);
            o.ws.y -= up * .45 * wn * wn * (1 - wh) * max(0, o.ws.y - _Skull.y); // the nape stretches, else it stands behind the head as a hump
            o.ws = _Skull.xyz + Nod(o.ws - _Skull.xyz, ahead, side, -.50 * up * wh, .6 * turn * wh); o.ws = _Head.xyz + Nod(o.ws - _Head.xyz, ahead, side, .92 * up * wn, .4 * turn * wn);
            o.ws.y += wag * .13 * pow(i.color.g, 1.5);
            o.uv.x += step(.5, i.color.b) * .1875 * (step(.33, up) + step(.66, up)) * (1 - step(1.90, a) * step(a, 2.04)); o.col = .5;
            #endif
            o.pos = TransformWorldToHClip(o.ws); o.fog = AlpFog(o.ws);
            return o;
        }
        // x below .5 stays, above it a soft shoulder: sun patches keep their colour instead of burning out
        half3 Shoulder(half3 x) { return lerp(x, 1 - .5 * exp((.5 - x) * 1.3333), step(.5, x)); }
        half4 frag(V i, FRONT_FACE_TYPE face : FRONT_FACE_SEMANTIC) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy);
            #if defined(_ALPHATEST_ON)
            clip(t.a - _Cutoff);
            #endif
            half4 dt = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.uv.xy * _DetailTile); half metal = saturate(i.col.a * 2 - 1);
            half d = lerp(dot(dt, _DetailMask), dt.a * .3 + .35, max(metal, saturate(t.a * 4 - 2)) * _MetalDetail); // polished metal and paint must not take the stone's pits
            half3 alb = t.rgb * i.col.rgb * (2 * lerp(1, d * 2, _DetailAmount));
            half3 n = normalize(i.n) * IS_FRONT_VFACE(face, 1, -1), v = normalize(_WorldSpaceCameraPos - i.ws);
            half ndv = saturate(dot(n, v));
            half3 light = AlpBakedLight(i.uv.zw);
            half3 c = alb * light;
            #if defined(_SHINE)
            half gloss = t.a * saturate(i.col.a * 2) * lerp(1, .6 + .8 * d, _DetailAmount);
            float3 r = reflect(-v, n); half polish, rough = AlpRough(gloss, polish), lit = dot(light, half3(.3, .59, .11));
            #if defined(_SKY)
            half3 room = lerp(lerp(half3(.55, .56, .62), AlpSky(r), saturate(r.y * 8 + .5)), half3(.52, .56, .66), rough * rough); // snow below, sky above
            half3 sun = AlpSunOn(r, alb, metal, rough, smoothstep(.35, .9, lit) * gloss);
            #else
            half3 sun = AlpLampOn(r, i.ws, _BoxMin.xyz, _BoxMax.xyz, alb, metal, rough, smoothstep(.02, .25, lit) * gloss); float3 k = max((_BoxMax.xyz - i.ws) / r, (_BoxMin.xyz - i.ws) / r);
            r = i.ws + r * min(k.x, min(k.y, k.z)) - _CubePos.xyz;
            half3 room = DecodeHDREnvironment(SAMPLE_TEXTURECUBE_LOD(_Cube, sampler_Cube, r, rough * (1.7 - .7 * rough) * 6), _Cube_HDR); room = AlpRoomFor(room, metal);
            #endif
            // what the lightmap says is dark can't mirror a bright room
            c = AlpBody(alb, light, metal) + AlpShineOn(alb, metal, gloss, polish, ndv, room) * saturate(.15 + lit * 1.6) + sun;
            #endif
            #if defined(_CLOTH)
            half rim = 1 - ndv; c += alb * light * (rim * rim * rim * .55);
            #endif
            #if defined(_GLOW)
            half ember = saturate((alb.r - alb.b * 2.2 - .1) * 6);
            half beat = .82 + .18 * sin(_Time.y * 1.9 + i.ws.x * 11 + sin(_Time.y * .73 + i.ws.z * 9) * 2);
            c += alb * (_GlowStrength * lerp(ember * beat, 1, _GlowAll));
            #endif
            c = Shoulder(c);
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
        #pragma shader_feature_local _BREATH
        #if defined(_BREATH)
        #define ALP_META_COLOR(t, c) t.rgb
        #else
        #define ALP_META_COLOR(t, c) t.rgb * c.rgb * 2
        #endif
        #include "AlpMeta.hlsl"
        CBUFFER_START(UnityPerMaterial)
        half4 _DetailMask, _Cube_HDR; float4 _CubePos, _BoxMin, _BoxMax, _Head, _Skull; float _DetailTile; half _DetailAmount, _MetalDetail, _Cutoff, _GlowAll, _GlowStrength;
        CBUFFER_END
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }

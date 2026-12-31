// The lamp tube round the jukebox: a volume meter in five pieces a side. Light climbs both sides at once and meets at the top. The graph says from which level to
// which it goes and when that began (_AlpJuke: from, to, start on Unity's clock); the climb itself happens here. Mesh: tools/hub_juketube.py.
Shader "Alpspace/JukeTube" {
Properties {
    [NoScaleOffset] _Cube ("Room cube", Cube) = "black" {}
    _Glow ("Lit gas (linear)", Vector) = (1.0,.50,.13,0)
    _Core ("Its core (linear)", Vector) = (1.0,.90,.62,0)
    _Glass ("Dark glass (linear)", Vector) = (.115,.045,.012,0)
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Assets/Alpspace/Shaders/Alp.hlsl"
        TEXTURECUBE(_Cube); SAMPLER(sampler_Cube);
        CBUFFER_START(UnityPerMaterial) half4 _Cube_HDR, _Glow, _Core, _Glass; CBUFFER_END
        float4 _AlpJuke;
        struct V { float4 pos : SV_POSITION; float3 uv : TEXCOORD0; half4 fog : TEXCOORD1; float3 v : TEXCOORD2; half3 n : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(ws); o.n = TransformObjectToWorldNormal(i.normal); o.v = _WorldSpaceCameraPos - ws; o.fog = AlpFog(ws);
            float t = saturate((_Time.y - _AlpJuke.z) / .32); t = 1 - (1 - t) * (1 - t) * (1 - t); // quick at first, then it settles
            o.uv = float3(i.uv, lerp(_AlpJuke.x, _AlpJuke.y, t)); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 n = normalize(i.n), v = normalize(i.v); half f = saturate(dot(n, v)), edge = 1 - f; edge *= edge; half3 r = reflect(-v, n);
            half ring = step(1.5, i.uv.x); float h = i.uv.x * 5; half piece = frac(h); // 0..1 inside one piece
            half lit = smoothstep(-.04, .04, i.uv.z - h) * step(.004, i.uv.z);
            half3 room = DecodeHDREnvironment(SAMPLE_TEXTURECUBE_LOD(_Cube, sampler_Cube, r, 1), _Cube_HDR);
            half ends = saturate(min(piece, 1 - piece) * 14); // the gas glows less at the electrodes
            // two streaks along the round: the window beside it, and faintly the lamps on the other side. They run along the glass like on any tube
            half a = (i.uv.y + .34) * 9, b = (i.uv.y - .52) * 6, streak = exp(-a * a), soft = exp(-b * b);
            half rim = smoothstep(.45, 1, abs(i.uv.y)); // dark glass is seen through twice as thick at its sides, and takes its colour there
            half3 dark = lerp(_Glass.rgb * .62, _Glass.rgb * 3.1, rim * .8 + .2 * edge) * (.65 + .35 * ends) + half3(.62, .50, .38) * streak * .75 + half3(.30, .17, .07) * soft * .45 + room * .06;
            half3 gas = lerp(_Glow.rgb, _Core.rgb, f * f * f * ends) * (.72 + .28 * ends) + half3(.10, .10, .09) * streak;
            // chrome: the room in it, a bright ceiling over a dark floor, and a little of the lamp beside it
            half near = smoothstep(-.6, .1, i.uv.z - (h - 10)) * step(.004, i.uv.z); half up = smoothstep(-.12, .10, r.y), band = exp(-(r.y - .16) * (r.y - .16) * 40);
            half3 chrome = room * .75 + lerp(half3(.030, .026, .024), half3(.30, .285, .27), up) + band * .40 + streak * .45 + near * half3(.16, .085, .025) * (1 - up * .6);
            half3 c = lerp(lerp(dark, gas, lit), chrome, ring); return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
    UsePass "Universal Render Pipeline/Unlit/DepthOnly"
} }

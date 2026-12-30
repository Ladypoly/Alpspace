// The windows of the cable car as breath has misted them, seen from inside: thicker low down and at the frames, ice flowers creeping in from the rim, a few drops running, and whatever a finger draws.
// One layer for all of it (it replaced Cabin_Frost). The drawing comes from PaneSheet.asset (AlpPaneSheet.shader): red wiped, green water.
// UV: one lap round the car, height of the glass; second UV: metres to the left and to the right edge of the pane. Light: the storm where the travelling car is (over 1500 m), the day at a station.
Shader "Alpspace/MistPane" {
Properties { [NoScaleOffset] _Clouds ("Noise", 2D) = "gray" {} [NoScaleOffset] _Lines ("Drawing", 2D) = "black" {} _Thick ("Mist in the middle of a pane", Range(0, 1)) = .60 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
    Pass {
        Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "AlpMist.hlsl"
        TEXTURE2D(_Clouds); SAMPLER(sampler_Clouds); TEXTURE2D(_Lines); SAMPLER(sampler_Lines);
        CBUFFER_START(UnityPerMaterial) half _Thick; CBUFFER_END
        float4 _AlpPaneDot0, _AlpPaneDot1; // left and right finger close to the glass but not on it yet: place, strength
        float _AlpPaneLeft; // when the ride ended: a drawing stays on the standing car for a few seconds more
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 sky : TEXCOORD1; half keep : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(ws); o.uv = float4(i.uv, i.light);
            float3 eye = abs(TransformWorldToObject(_WorldSpaceCameraPos)); o.sky.a = eye.x > 1.7 || eye.z > 2.6 ? .35 : 1; // from outside only a breath of it
            o.sky.rgb = lerp(lerp(AlpMist(normalize(ws - _WorldSpaceCameraPos)), half3(.62, .76, .95), AlpSpring() * step(ws.y, 1500)), AlpWhite, _AlpMist) * half3(1.10, 1.12, 1.16);
            o.keep = saturate(1 - (_Time.y - _AlpPaneLeft) * .05); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            float2 m = i.uv.xy * float2(14.408, 1.28); half2 n = SAMPLE_TEXTURE2D_LOD(_Clouds, sampler_Clouds, m * .62, 3).rg; half f = SAMPLE_TEXTURE2D(_Clouds, sampler_Clouds, float2(m.x + m.y * .6, m.y - m.x * .4) * 1.7).r; // soft clouds of breath, and grain for the ice
            // breath and ice
            half rim = min(min(i.uv.z, i.uv.w), min(m.y - .084, 1.202 - m.y)), low = 1 - i.uv.y, side = smoothstep(2.5, 2.2, abs(frac(m.x / 7.204) - .5) * 7.204), a = _Thick * lerp(1, .55, side) /* one sees out over the benches, and draws in front and on the doors */ + .26 * low * low + .20 * saturate(1 - rim * 4) + (n.r + n.g - 1) * .55 + (f - .5) * .05;
            half ice = saturate((n.g * 1.5 + f * .5 - .42 - rim * 7) * 2); ice *= ice * (.45 + .8 * smoothstep(.35, .7, f)); a = max(a, ice * .92);
            // drops that run on their own: every fifth strip of 11 cm has one, stopping and going
            float strip = i.uv.x * 130, cell = floor(strip); half luck = frac(cell * .618034), other = frac(cell * .7548777); float phase = _Time.y / (11 + 15 * other) + luck * 7, k = frac(phase);
            float above = i.uv.y - (1.08 - 1.2 * (k + .02 * sin(k * 40))); half across = abs(frac(strip) - .5 - (frac(other + floor(phase) * .381966) - .5) * .6 - .03 * sin(i.uv.y * 24 + cell)) * .1108; half runs = step(.8, luck);
            half trail = runs * saturate((1 - k) * 14) * (1 - smoothstep(.0014, .0042, across)) * step(0, above) * exp2(-max(above, 0) * 4), bead = runs * (1 - smoothstep(.0034, .0056, length(half2(across, above * .95)))), lens = saturate(.5 - above * 110);
            // the drawing: clear glass, a soft rim where the water was pushed to, a lip of water under every line, drops hanging and running
            half2 l = SAMPLE_TEXTURE2D(_Lines, sampler_Lines, i.uv.xy).rg * i.keep, h = SAMPLE_TEXTURE2D(_Lines, sampler_Lines, i.uv.xy + float2(0, 1.1 / 192)).rg * i.keep;
            half clear = smoothstep(.12, .55, l.r), wet = saturate(l.r * 5) * (1 - clear), lip = saturate((h.r - l.r) * 1.7), drop = smoothstep(.20, .40, l.g);
            half open = max(clear, trail); a = lerp(saturate(a), .40, open) + (wet * .14 + lip * .16) * (1 - open); // wiped glass is wet and dark against the milky breath
            lens = drop > bead ? saturate(.5 + (h.g - l.g) * 1.4) : lens; bead = max(bead, drop); // a drop shows the world upside down: dark above, bright below
            half3 c = i.sky.rgb * (.93 + (.02 + .22 * ice) * f + .12 * lip); c = lerp(c, half3(.88, .87, .86), .5 * (1 - ice) * (1 - _AlpMist * .9)); a *= 1 - _AlpMist * .5; /* the breath catches the lamps of the cabin; in the tunnel it is dark behind it */ c = lerp(c, i.sky.rgb * half3(.36, .42, .52), open); c = lerp(c, i.sky.rgb * lerp(.42, 1.25, lens), bead);
            // where a finger that comes close would draw: a light dot with a dark rim, so it shows on breath and on wiped glass alike
            float2 off = float2(length(m - _AlpPaneDot0.xy), length(m - _AlpPaneDot1.xy)); half2 on = half2(_AlpPaneDot0.z, _AlpPaneDot1.z), core = on * (1 - smoothstep(.0065, .0085, off)), spot = on * (1 - smoothstep(.0125, .0155, off));
            half dot1 = max(spot.x, spot.y); c = lerp(c, lerp(half3(.10, .13, .20), half3(1, .97, .90), saturate(max(core.x, core.y) / max(dot1, .01))), dot1); a = max(a, dot1 * .9);
            return half4(c, saturate(max(a, bead * .62)) * i.sky.a);
        }
        ENDHLSL
    }
} }

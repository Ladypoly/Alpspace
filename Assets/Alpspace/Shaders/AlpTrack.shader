// What boards do to the snow, for every rider on every screen.
// A groove pressed into the slope. It multiplies the snow that is already there, so it takes over its light, shade and colour,
//            and it is marched as a real profile, so in a headset it has depth.
Shader "Alpspace/Track" {
// The trail itself is a hair-thin thread along the board's path. A small map of which way the slope faces (_Tilt) says how to lay it out to full
// width, so an old track stays flat on its own piece of snow whatever the board is doing now.
Properties { [NoScaleOffset] _Noise ("Noise R", 2D) = "gray" {} [NoScaleOffset] _Crumbs ("Crumbs: height R, light G, open B", 2D) = "gray" {} [NoScaleOffset] _Tilt ("Slope faces, RG", 2D) = "gray" {} [NoScaleOffset] _TiltE ("The same for the mountain at 3 km", 2D) = "gray" {} [NoScaleOffset] _TiltT ("The same for the mountain at -3 km", 2D) = "gray" {} [NoScaleOffset] _TiltC ("The same for the mountain at 6 km", 2D) = "gray" {} [NoScaleOffset] _TiltR ("The same for the mountain at -6 km", 2D) = "gray" {} [NoScaleOffset] _TiltW ("The same for the mountain at 9 km", 2D) = "gray" {} [NoScaleOffset] _TiltA ("The same for the mountain at -9 km", 2D) = "gray" {} [NoScaleOffset] _TiltF ("The same for the second row, at 3 km", 2D) = "gray" {} [NoScaleOffset] _TiltD ("The same for the second row, at -3 km", 2D) = "gray" {} [NoScaleOffset] _TiltM ("The same for the second row, in the middle", 2D) = "gray" {} _Twin ("Two grooves", Float) = 0 _Area ("Map corner xz, 1 / size", Vector) = (0,0,1,1) _AreaE ("The same for the one at 3 km", Vector) = (0,0,1,1) _AreaT ("The same for the one at -3 km", Vector) = (0,0,1,1) _AreaC ("The same for the one at 6 km", Vector) = (0,0,1,1) _AreaR ("The same for the one at -6 km", Vector) = (0,0,1,1) _AreaW ("The same for the one at 9 km", Vector) = (0,0,1,1) _AreaA ("The same for the one at -9 km", Vector) = (0,0,1,1) _AreaF ("Second row, 3 km", Vector) = (0,0,1,1) _AreaD ("Second row, -3 km", Vector) = (0,0,1,1) _AreaM ("Second row, middle", Vector) = (0,0,1,1) }
HLSLINCLUDE
#include "Alp.hlsl"
TEXTURE2D(_Noise); SAMPLER(sampler_Noise); TEXTURE2D(_Crumbs); SAMPLER(sampler_Crumbs); TEXTURE2D(_Tilt); TEXTURE2D(_TiltE); TEXTURE2D(_TiltT); TEXTURE2D(_TiltC); TEXTURE2D(_TiltR); TEXTURE2D(_TiltW); TEXTURE2D(_TiltA); TEXTURE2D(_TiltF); TEXTURE2D(_TiltD); TEXTURE2D(_TiltM); SAMPLER(sampler_Tilt);
CBUFFER_START(UnityPerMaterial) float4 _Area, _AreaE, _AreaT, _AreaC, _AreaR, _AreaW, _AreaA, _AreaF, _AreaD, _AreaM; half _Twin; CBUFFER_END
#define SUNLIGHT ALP_SUNLIGHT
#define SHADE ALP_SHADELIGHT
struct A { float4 vertex : POSITION; float3 normal : NORMAL; float4 tangent : TANGENT; float2 uv : TEXCOORD0; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
ENDHLSL
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-20" }
    Pass {
        Blend DstColor SrcColor ZWrite Off Cull Off Offset -1, -2
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        struct V { float4 pos : SV_POSITION; float3 ws : TEXCOORD0; half3 uv : TEXCOORD1; half fog : TEXCOORD2; half3 up : TEXCOORD3; half3 across : TEXCOORD4; UNITY_VERTEX_OUTPUT_STEREO };
        #define HALF .62 // metres from the middle to the outer edge
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            o.ws = TransformObjectToWorld(i.vertex.xyz);
            half2 t; int place = (int)round(o.ws.x / 3000) + (o.ws.z < -3500 ? 10 : 0); // the mountains stand 3 km apart, to both sides, and a second row 5.5 km behind
            #define FACE(n, map, area) if (place == n) t = SAMPLE_TEXTURE2D_LOD(map, sampler_Tilt, (o.ws.xz - area.xy) * area.zw, 0).rg; else
            FACE(1, _TiltE, _AreaE) FACE(-1, _TiltT, _AreaT) FACE(2, _TiltC, _AreaC) FACE(-2, _TiltR, _AreaR) FACE(3, _TiltW, _AreaW) FACE(-3, _TiltA, _AreaA) FACE(11, _TiltF, _AreaF) FACE(9, _TiltD, _AreaD) FACE(10, _TiltM, _AreaM) t = SAMPLE_TEXTURE2D_LOD(_Tilt, sampler_Tilt, (o.ws.xz - _Area.xy) * _Area.zw, 0).rg;
            t = t * 2 - 1; float3 up = normalize(float3(t.x, sqrt(saturate(1 - dot(t, t))) + .02, t.y));
            float2 go = normalize(TransformObjectToWorldDir(i.tangent.xyz, false).xz + 1e-5); float3 ahead = float3(go.x, -dot(go, up.xz) / up.y, go.y), side = normalize(cross(up, ahead));
            o.ws += side * ((i.uv.y - .5) * 2 * HALF); o.up = up; o.across = side; float3 v = _WorldSpaceCameraPos - o.ws; float l = length(v);
            o.pos = TransformWorldToHClip(o.ws + v * min(.03, .12 / max(l, .1))); // drawn a little nearer, so small bumps never swallow it
            o.uv = half3(i.uv, i.color.a); o.fog = AlpFog(o.ws).a; return o;
        }
        // height of the snow s metres from the middle: a flat floor, a steep wall, a thrown-up rim that runs out
        half Snow(half s, half n) { s = abs(s); if (_Twin > .5) s = abs(s - .20) * 1.75; // a ski's groove is a small copy of a board's, 20 cm to each side
            half wall = smoothstep(.17 + n * .05, .27 + n * .07, s); return (wall - 1) * .15 + smoothstep(.22, .34 + n * .05, s) * smoothstep(.60, .36, s) * (.07 + n * .07); }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 lie = abs(i.up); float2 at = lie.y > .62 ? i.ws.xz : lie.x > lie.z ? i.ws.zy : i.ws.xy; // on a steep wall the lumps are laid on the wall, not stretched down it
            half n = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, at * .43).r * 2 - 1, fine = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, at * 1.9).r * 2 - 1;
            float3 up = normalize(i.up), across = normalize(i.across);
            float3 v = normalize(_WorldSpaceCameraPos - i.ws); half vu = max(dot(v, up), .16), slide = dot(v, across) / vu;
            half s = (i.uv.y - .5) * 2 * HALF, h = .11; // start at the top of the rim and walk down the line of sight until the snow is met
            s += slide * .11;
            UNITY_UNROLL for (int k = 0; k < 7; k++) { half d = h - Snow(s, n); half go = clamp(d * .62, 0, .06); h -= go; s -= slide * go; }
            half e = .02, dh = (Snow(s + e, n) - Snow(s - e, n)) / (2 * e) + fine * .22 * smoothstep(.62, .30, abs(s));
            float3 nn = normalize(up - across * dh);
            half sunSide = dot(ALP_SUN, across) / max(dot(ALP_SUN, up), .12); // the low sun leaves the floor behind the wall in shade
            half cast = saturate((Snow(s + sign(sunSide) * .13, n) - h - .13 / max(abs(sunSide), .3)) * 14);
            half3 flat_ = SUNLIGHT * saturate(dot(up, ALP_SUN)) + SHADE, now = SUNLIGHT * saturate(dot(nn, ALP_SUN)) * (1 - cast * .85) + SHADE * lerp(.80, 1.05, saturate(h * 6 + 1));
            half3 c = clamp(now / flat_, .38, 1.75) * lerp(half3(.86, .99, 1.12), 1, saturate(h * 7 + 1)); // light soaks blue into pressed snow
            half3 bits = SAMPLE_TEXTURE2D(_Crumbs, sampler_Crumbs, at * .714).rgb; half loose = smoothstep(.17, .33, (_Twin > .5 ? abs(abs(s) - .20) * 1.75 : abs(s)) + (bits.r - .45) * .16) * smoothstep(.62, .40, abs(s)); // broken lumps along the edges
            c *= lerp(1, clamp(bits.g * 1.5 + .28, .5, 1.45) * (.6 + .4 * bits.b), loose * .75);
            half keep = smoothstep(HALF, .42, abs((i.uv.y - .5) * 2 * HALF)) * i.uv.z * (1 - i.fog) * saturate(1.3 - fwidth(i.uv.y) * 1.6);
            return half4(lerp(.5, c * .5, keep), 1);
        }
        ENDHLSL
    }
} }

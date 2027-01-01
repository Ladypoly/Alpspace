// The wall of boards and skis in the hut. Every upright carries a deck in front and a pair of skis behind; what isn't earned stands frozen in a block of ice.
// One mesh for each picture sheet, told by the hut's graph (RideGraph.SaveRack): _RackOpen and _RackWas are sets of designs as bits, _RackThaw 0 to 1 leads from
// one to the other, _RackSkis 0 to 1 turns the wall from boards to skis, _RackPick is the design ridden.
// _Page, _RackPage: more designs than places. Each material belongs to one page and is there while the wall shows it; _RackOut 1 to 0 as it comes. From the second page on (_CARDS) the designs are cut-out pictures: twelve side by side, boards above skis.
// UV1: the upright's x, the design's number. UV2.x: 0 deck, 1 skis, 2 ice, 3 badge, 4 the sign that turns the page. The ice draws what is in it itself, bent by its uneven face: nothing is see-through.
Shader "Alpspace/Rack" {
Properties {
    [NoScaleOffset] _MainTex ("Sheet", 2D) = "white" {}
    _Page ("Page of the wall", Float) = 0 [Toggle(_CARDS)] _Cards ("Designs are cut-out pictures", Float) = 0
    [NoScaleOffset] _Ice ("Ice: slope, veins, frost", 2D) = "gray" {}
    _Foil ("Print shimmers like foil", Range(0,2)) = 0
    _LightUp ("Light from above", Vector) = (1.12,.96,.78,0)
    _LightDown ("Light from below", Vector) = (.44,.38,.34,0)
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" "DisableBatching"="True" }
    HLSLINCLUDE
    #pragma multi_compile_instancing
    #pragma shader_feature_local _CARDS
    #include "Alp.hlsl"
    CBUFFER_START(UnityPerMaterial) half _Foil, _Page, _Cards; half4 _LightUp, _LightDown; CBUFFER_END
    float _RackOpen, _RackWas, _RackThaw, _RackSkis, _RackPick, _RackPage, _RackOut;
    #define CARD float2(.56, 1.68) // metres on the wall that one picture stands for
    float2 Card(float2 at, float design, float skis) { return float2((design + saturate(at.x / CARD.x + .5)) / 12, (saturate(at.y / CARD.y + .5) + (skis > .5 ? 0 : 1)) * .5); }
    struct A { float4 vertex : POSITION; float3 normal : NORMAL; half4 color : COLOR; float2 uv : TEXCOORD0; float2 slot : TEXCOORD1; float2 part : TEXCOORD2; UNITY_VERTEX_INPUT_INSTANCE_ID };
    float Bit(float set, float n) { return fmod(floor((set + .5) / exp2(n)), 2); }
    // the point where it hangs now, its normal turned with it; ride: 1 for the design chosen
    float3 Hang(A i, out float3 n, out float ride) {
        float d = i.slot.y, part = i.part.x; float free = lerp(Bit(_RackWas, d), Bit(_RackOpen, d), saturate(_RackThaw)); ride = saturate(1 - abs(d - _RackPick) * 2);
        float t = smoothstep(0, 1, saturate(_RackSkis * 1.7 - d * .0636)), a = t * 3.14159265, s = sin(a), c = cos(a);
        float3 p = i.vertex.xyz - float3(i.slot.x, 0, 0); float on = 1;
        if (part < .5) on = step(.001, free) * step(t, .995); else if (part < 1.5) on = step(.001, free) * step(.005, t); else if (part < 2.5) on = 1 - smoothstep(.0, 1, free); else if (part < 3.5) on = ride;
        if (part < 3.5) on *= step(abs(_RackPage - _Page), .5) * (1 - _RackOut); // 4: the sign for the page, always there
        if (part > 1.5 && part < 2.5 && free > 0) { p.y = lerp(p.y, -.9 + (p.y + .9) * .35, free); p.xz *= 1 + free * .15; } // the block melts down to the foot
        p *= on > .001 ? (part > 2.5 ? on : lerp(.6, 1, on) * step(.02, on)) : 0; if (part > 2.5) p = lerp(float3(0, 1.05, .05), p, on);
        n = i.normal; if (part < 2.5) { p = float3(c * p.x + s * p.z, p.y, c * p.z - s * p.x); n = float3(c * n.x + s * n.z, n.y, c * n.z - s * n.x); }
        p.z += ride * .075 + (part < 3.5 ? s * .02 : 0); p.y += ride * (.030 + .008 * sin(_Time.y * 1.7)); return p + float3(i.slot.x, 0, 0);
    }
    ENDHLSL
    Pass {
        Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); TEXTURE2D(_Ice); SAMPLER(sampler_Ice);
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 col : TEXCOORD1; float3 view : TEXCOORD2; half3 n : TEXCOORD3; nointerpolation half4 what : TEXCOORD4; float sheen : TEXCOORD5; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 n; float ride; float3 ws = TransformObjectToWorld(Hang(i, n, ride)); o.pos = TransformWorldToHClip(ws); o.n = TransformObjectToWorldNormal(n); o.view = _WorldSpaceCameraPos - ws;
            float3 v = normalize(o.view); o.uv = float4(i.uv, i.vertex.xy); o.col = i.color; o.what = half4(i.part.x, _Page > .5 ? i.slot.y : fmod(i.slot.y, 4), ride, i.vertex.z > 0 ? 0 : 1);
            o.sheen = dot(v, float3(1.7, 1.1, 2.3)) + i.uv.y * 1.6 + i.uv.x * 3 + _Time.y * .16; return o;
        }
        // half the width of a deck at height y, by the sums it was built with (tools/gear_build.py, deck)
        float Half(float y, float len, float tip, float waist, float tipz) { float a = abs(y), k = saturate(a / tipz), e = saturate((a - tipz) / (len * .5 - tipz)); return (waist + (tip - waist) * k * k) * .5 * sqrt(max(0, 1 - pow(e, 2.4))); }
        half4 frag(V i, bool front : SV_IsFrontFace) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half3 n = normalize(i.n) * (front ? 1 : -1), v = normalize(i.view); half face = saturate(dot(n, v)); half3 light = lerp(_LightDown.rgb, _LightUp.rgb, saturate(n.y * .5 + .5 + dot(n, half3(-.35, 0, 0)))) * lerp(.86, 1.10, saturate(i.uv.w * .55 + .5)), c;
            if (i.what.x > 1.5 && i.what.x < 2.5) {
                half4 ice = SAMPLE_TEXTURE2D(_Ice, sampler_Ice, i.uv.xy * 1.45 + i.what.y * .27); half2 bend = ice.rg * 2 - 1; float2 q = i.uv.xy + bend * .010; float skis = i.what.w; // skis hang behind, their picture turned with them
                float x = skis > .5 ? q.x : -q.x, y = q.y, off, u, s = x < 0 ? -1 : 1;
                #ifdef _CARDS
                    half4 art4 = SAMPLE_TEXTURE2D_BIAS(_MainTex, sampler_MainTex, Card(float2(x, y) * 1.22, i.what.y, skis), .8); half in_ = art4.a; half3 art = art4.rgb;
                #else
                if (skis > .5) { off = Half(y, 1.78, .128, .088, .70) - abs(x - s * .076); u = (s < 0 ? .0885 : .1615) + (x - s * .076) * .523; y /= 1.78; } else { off = Half(y, 1.62, .345, .285, .60) - abs(x); u = .125 + x * .7015; y /= 1.62; }
                half in_ = smoothstep(-.004, .010, off); half3 art = SAMPLE_TEXTURE2D_BIAS(_MainTex, sampler_MainTex, float2(i.what.y * .25 + clamp(u, .006, .244), .2515 + saturate(y + .5) * .747), .8).rgb;
                #endif
                half3 deep = lerp(half3(.22, .40, .56), half3(.50, .70, .82), ice.a); c = lerp(deep, art * half3(.66, .80, .90) + half3(.03, .065, .095), in_ * .94); // the thing inside, blue with depth
                float2 rim = abs(i.uv.xy) / float2(.180, .885); half edge = smoothstep(.72, 1.02, max(rim.x, rim.y) + ice.a * .12); c = lerp(c, half3(.80, .90, .97), edge * .55 + ice.b * .42 + smoothstep(.70, 1, ice.a) * .30);
                half3 m = normalize(n + half3(0, bend.y, -bend.x) * .30); half3 h = normalize(v + normalize(half3(-.55, .80, .15))); half g = 1 - saturate(dot(m, v)); c = c * light + half3(1, .93, .80) * pow(saturate(dot(m, h)), 60) * .9 + half3(.45, .60, .72) * g * g * g * .55;
            } else {
                #ifdef _CARDS
                    half3 art = half3(1, 1, 1); if (i.what.x < 1.5) { half4 art4 = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy); clip(art4.a - .45); art = art4.rgb * 1.3; }
                #else
                    half3 art = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy).rgb;
                #endif
                half3 h = normalize(v + normalize(half3(-.55, .80, .15)));
                c = art * i.col.rgb * light * (1 + i.what.z * .14) + i.col.a * (half3(1, .92, .78) * pow(saturate(dot(n, h)), 50) * .8 + pow(1 - face, 4) * half3(.30, .32, .36));
                half band = frac(i.sheen); c += (.5 + .5 * cos(6.283 * (band + half3(0, .33, .67)))) * (art + .10) * (.35 + 1.5 * smoothstep(.75, 1, 1 - abs(band * 2 - 1))) * _Foil * .7 * step(.2505, i.uv.y);
                if (i.what.x > 2.5) c = i.col.rgb * (.75 + .45 * face);
            }
            return half4(c, 1);
        }
        ENDHLSL
    }
    Pass {
        Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ColorMask R Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        struct V { float4 pos : SV_POSITION; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 n; float r; o.pos = TransformWorldToHClip(TransformObjectToWorld(Hang(i, n, r))); return o; }
        half4 frag(V i) : SV_Target { return 0; }
        ENDHLSL
    }
} }

// The drawing on the misted windows of the cable car, unrolled: one lap round the car (14.408 m) by the height of the glass (1.28 m). The texture PaneSheet.asset paints itself with this.
// Red: how far the mist is wiped away. It comes back within 45 seconds. Green: water. 128 is a drop at rest; above that it runs, one line lower at a time, and the number says how far it still has to go.
// _AlpPaneClock: time, time since the last frame, 1 while somebody rides, 1 to wipe all. _AlpPane0 to 3: pieces of line drawn right now, from xy to zw in metres (tools/MistBuild.cs).
Shader "Alpspace/PaneSheet" {
SubShader {
    Pass {
        Name "Draw"
        Cull Off ZWrite Off ZTest Always Blend One Zero
        CGPROGRAM
        #include "UnityCustomRenderTexture.cginc"
        #pragma vertex vert
        #pragma fragment frag
        #pragma target 3.5
        float4 _AlpPaneClock, _AlpPane0, _AlpPane1, _AlpPane2, _AlpPane3;
        #define ONE (1.0 / 255.0)
        #define REST (128.0 / 255.0)
        struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float2 at : TEXCOORD1; };
        V vert(appdata_customrendertexture i) {
            v2f_customrendertexture c = CustomRenderTextureVertexShader(i); V o; o.pos = _AlpPaneClock.z > .5 ? c.vertex : float4(2, 2, 2, 1); // nobody rides: no pixel is touched
            o.uv = c.localTexcoord.xy; o.at = o.uv * float2(14.408, 1.28); return o;
        }
        float Away(float2 p, float4 s) { float2 a = p - s.xy, b = s.zw - s.xy; return length(a - b * saturate(dot(a, b) / max(dot(b, b), 1e-6))); }
        float Beats(float every) { return floor(_AlpPaneClock.x / every) - floor((_AlpPaneClock.x - _AlpPaneClock.y) / every); } // how often a clock of this pace has struck since the last frame
        float4 frag(V i) : SV_Target {
            float2 s = tex2D(_SelfTexture2D, i.uv).rg, up = i.uv.y > 1 - 1.0 / 192 ? 0 : tex2D(_SelfTexture2D, i.uv + float2(0, 1.0 / 192)).rg;
            float column = floor(i.uv.x * 2048), wet = s.r - Beats(.176) * ONE, water = s.g;
            // drops run at a pace of their own, column by column, and wipe a thin trail
            if (Beats(lerp(.10, .34, frac(column * .618034))) > .5) { if (up.g > REST + .5 * ONE) { water = up.g - ONE; wet = max(wet, .75); } else if (water > REST + .5 * ONE) water = 0; }
            if (wet < .12) water = 0;
            // the finger
            float ink = 1 - smoothstep(.0065, .0165, min(min(Away(i.at, _AlpPane0), Away(i.at, _AlpPane1)), min(Away(i.at, _AlpPane2), Away(i.at, _AlpPane3))));
            if (ink > .8 && s.r < .4) { float luck = frac(sin(dot(float2(column, floor(i.uv.y * 192) + floor(_AlpPaneClock.x * 3) * 7), float2(12.9898, 78.233))) * 43758.547); water = luck > .985 ? REST + (6 + floor(60 * frac(luck * 977))) * ONE : 0; }
            return float4(max(wet, ink), water, 0, 1) * (1 - _AlpPaneClock.w);
        }
        ENDCG
    }
} }

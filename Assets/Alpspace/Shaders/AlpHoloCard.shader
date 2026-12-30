// The hologram cards at the round table (tools/CardBuild.cs): a pane of dark glass with a foil of ice crystals floating behind it, lines of light running through, a rim that
// changes colour with the eye, and a foot line. The mesh holds metres from its middle in uv0, half its size in uv1, and in the colour's alpha how much is left of the shine round
// it; the shine is a second part with a material of its own that only adds light. While a card unfolds (its width grows) it flickers. Twice as deep as it should be (scale z = 2)
// means chosen: a broad golden rim. Nothing here costs more than two looks at one picture.
Shader "Alpspace/HoloCard" {
Properties {
    [NoScaleOffset] _MainTex ("Foot line, foil, glitter", 2D) = "black" {}
    _Glass ("Glass", Color) = (.02,.05,.10,.92)
    _Light ("Light", Color) = (.35,.95,1,1)
    _Second ("Its other colour", Color) = (.75,.45,1,1)
    _Foot ("Foot line", Range(0,1)) = 1
    _Shine ("Only the shine", Float) = 0
    [Enum(Off,0,On,1)] _ZWrite ("Hides what is behind", Float) = 1
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-20" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite [_ZWrite] Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        CBUFFER_START(UnityPerMaterial) half4 _Glass, _Light, _Second; half _Foot, _Shine, _ZWrite; CBUFFER_END
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; float2 half_ : TEXCOORD1; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 at : TEXCOORD0; float4 foil : TEXCOORD1; half4 own : TEXCOORD2; half4 rim : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 ws = TransformObjectToWorld(i.vertex.xyz), x = float3(UNITY_MATRIX_M._m00, UNITY_MATRIX_M._m10, UNITY_MATRIX_M._m20), y = normalize(float3(UNITY_MATRIX_M._m01, UNITY_MATRIX_M._m11, UNITY_MATRIX_M._m21)), z = float3(UNITY_MATRIX_M._m02, UNITY_MATRIX_M._m12, UNITY_MATRIX_M._m22);
            float thick = max(length(z), 1e-3); z /= thick; half chosen = saturate(thick - 1);
            float wide = max(length(x), 1e-3); x /= wide; float3 v = normalize(ws - GetCameraPositionWS()); half front = dot(v, z); float2 lean = float2(dot(v, x), dot(v, y)) / max(abs(front), .25);
            float seed = frac(dot(UNITY_MATRIX_M._m03_m13_m23, float3(1.37, 2.11, 3.73))), t = _Time.y; // whole numbers of seconds need a float: a half runs over after three minutes
            float beat = frac(sin(fmod(floor(t * 28), 997) * 12.9898 + seed * 78) * 43758.55); half open = saturate(wide); // unfolding
            o.at = float4(i.uv, i.half_); float size = max(i.half_.x, i.half_.y);
            o.foil = float4((i.uv + lean * size * .55) / size * .30 + seed, (i.uv + lean * size * .22) / size * .62 + seed * 1.7 + float2(0, t * .008)); // one foil deep behind the pane, one nearer
            o.own = half4(lerp(.35 + .65 * beat, 1, smoothstep(.86, 1, open)) * (.97 + .03 * sin(t * 9 + seed * 40)), seed, step(0, front), i.color.a);
            half hue = sin(lean.x * 3.2 + (i.uv.x + i.uv.y) / size * 1.4 + t * .55 + seed * 6) * .5 + .5; o.rim = half4(lerp(lerp(_Light.rgb, _Second.rgb, hue), half3(1, .80, .26), chosen), chosen);
            o.pos = TransformWorldToHClip(ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            if (_Shine > .5) { half s = i.own.w * i.own.w; return half4(i.rim.rgb * s * (.42 + .40 * i.rim.w) * i.own.x, 0); }
            float2 p = i.at.xy, h = i.at.zw; float r = min(h.x, h.y) * .16; float2 q = abs(p) - h + r; float d = -(length(max(q, 0)) + min(max(q.x, q.y), 0) - r); // how far in from the edge
            half deep = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.foil.xy).g; half3 near = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.foil.zw).rgb;
            float unit = min(h.x, h.y); half edge = saturate(d / (unit * .035)), broad = 1 + 1.3 * i.rim.w, line_ = (1 - smoothstep(0, unit * .045 * broad, abs(d - unit * .035 * broad))), halo = exp2(-d / unit * 9);
            half up = p.y / h.y * .5 + .5, run = frac(up * .5 - _Time.y * .11 - i.own.y), sweep = smoothstep(.84, .93, run) * smoothstep(1, .93, run); // a band of light climbing now and then
            float rows = p.y * 420, wide = fwidth(rows); half lines = lerp(sin(rows * 6.2832) * .5 + .5, .5, saturate(wide * 1.6));
            half3 c = _Glass.rgb * (.65 + .7 * up) + i.rim.rgb * (deep * .16 + near.g * .07 + near.b * .30) * (.55 + .45 * lines);
            c += i.rim.rgb * (halo * .34 + sweep * .13 + lines * .018); c = lerp(c, i.rim.rgb * 1.25, line_ * .92);
            float2 f = float2(p.x / (h.x * .80), (p.y + h.y * .86) / (h.x * .80) * 8); // the picture's lowest eighth
            if (_Foot > 0 && i.own.z > .5 && abs(f.x) < 1 && abs(f.y) < 1) c = lerp(c, _Light.rgb, SAMPLE_TEXTURE2D_LOD(_MainTex, sampler_MainTex, float2(f.x * .5 + .5, (f.y * .5 + .5) * .125), 1).r * .75 * _Foot);
            half a = saturate(_Glass.a + line_ * .1) * lerp(.55, 1, i.own.x); return half4(c * i.own.x * a, a);
        }
        ENDHLSL
    }
} }

// The boost level: blocks that fill up one after the other, five big ones on the deck of a board, on skis and a sled, and ten of light on the snow ahead (_Lane), where a rider sees it
// without looking down. Length and shape say it, never colour alone: empty blocks are hollow, the one being filled pulses, a full gauge lights the bolt at its end.
// The object's scale carries the numbers, and the shader takes them out again: x = 1 + how full (0 to 1) + 2 while it burns; z = 1 + help for whoever is behind (0 to 1) + 2 while it is being filled + 4 in the air, where there is no snow to shine on.
// Mesh: uv x across (-1 to 1), y metres along it from the middle, z half its width there, w half its length.
Shader "Alpspace/Boost" {
Properties {
    _Low ("Colour, empty end", Color) = (0,.50,1,1) _High ("Colour, full end", Color) = (1,.45,0,1) _Help ("Colour, catching up", Color) = (.55,1,.25,1)
    _Bar ("Blocks: first at, last at, half width, how far to each side", Vector) = (-.62,.44,.030,.10) _Bolt ("Bolt: at, half height, stretched by", Vector) = (.60,.085,1,0) _Blocks ("Blocks", Float) = 10 [Toggle] _Lane ("Light on the snow", Float) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-5" "DisableBatching"="True" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off Offset -1, -1
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        CBUFFER_START(UnityPerMaterial) half4 _Low, _High, _Help; float4 _Bar, _Bolt; float _Lane, _Blocks; CBUFFER_END
        struct A { float4 vertex : POSITION; float4 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 state : TEXCOORD1; float2 run : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float4x4 m = GetObjectToWorldMatrix(); float3 X = float3(m._m00, m._m10, m._m20), Y = float3(m._m01, m._m11, m._m21), Z = float3(m._m02, m._m12, m._m22);
            float unit = max(length(Y), 1e-4), kx = max(length(X) / unit, .01), kz = max(length(Z) / unit, .01), a = kx - 1, b = kz - 1, up = step(3.5, b); b -= up * 4;
            float3 ws = float3(m._m03, m._m13, m._m23) + X / kx * i.vertex.x + Y * i.vertex.y + Z / kz * i.vertex.z;
            if (_Lane > .5) ws += normalize(_WorldSpaceCameraPos - ws) * 1.0; // along the line of sight, so it looks the same and yet lies over the bumps between the board and its light
            o.pos = TransformWorldToHClip(ws);
            #if !defined(STEREO_INSTANCING_ON) && !defined(STEREO_MULTIVIEW_ON)
            if (_Lane > .5) { // a flat screen sees little of the snow close by: there the light slides up as far as it takes to stand on the lower edge
                float4 near = TransformWorldToHClip(float3(m._m03, m._m13, m._m23) + Z / kz * 2.2); float2 at = near.xy / max(near.w, .01); float lift = max(0, -.93 - at.y * _ProjectionParams.x), flat_ = saturate(lift * 4);
                o.pos.xy -= (o.pos.xy - at * o.pos.w) * float2(.30, .55) * flat_; o.pos.y += lift * _ProjectionParams.x * o.pos.w; } // and lies flatter there, to leave the way ahead free
            #endif
            if (_Lane * up > .5) o.pos = float4(2, 2, 2, 1); o.uv = i.uv; half burn = step(1.5, a), fill = step(1.5, b);
            o.state = half4(saturate(a - burn * 2), burn, fill, saturate(b - fill * 2)); o.run = float2(frac(_Time.y * .9), .5 + .5 * sin(_Time.y * 7.5)); return o;
        }
        float box(float2 p, float2 h, float r) { float2 d = abs(p) - h + r; return length(max(d, 0)) + min(max(d.x, d.y), 0) - r; }
        float seg(float2 p, float2 a, float2 b) { float2 q = p - a, l = b - a; return length(q - l * saturate(dot(q, l) / dot(l, l))); }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half full = i.state.x, burn = i.state.y, fill = i.state.z, help = i.state.w, ready = step(.955, full) * (1 - burn); float beat = i.run.y;
            float x = i.uv.x * i.uv.z, z = i.uv.y, px = max(fwidth(z), fwidth(x)) + 1e-5, last = _Blocks - 1, pitch = (_Bar.y - _Bar.x) / last, gap = min(pitch * .17, _Bar.z * .22);
            float n = clamp(round((z - _Bar.x) / pitch), 0, last); float2 at = float2(abs(x) - _Bar.w, z - _Bar.x - n * pitch); if (_Lane > .5) at.y += abs(x) * .30 - _Bar.z * .15; // on the snow each block is an arrow head
            float block = box(at, float2(_Bar.z, pitch * .5 - gap), min(_Bar.z, pitch) * .22), line_ = min(_Bar.z, pitch) * .13;
            half lit = step(n + .5, full * _Blocks), next = step(abs(n - floor(full * _Blocks + .5)), .5) * (1 - lit) * step(full, .95);
            half solid = saturate(.5 - block / px), ring = saturate(.5 - (abs(block + line_ * .5) - line_ * .5) / px), bed = saturate(.5 - (block - gap * .75) / px);
            // the bolt at the end
            float s = _Bolt.y; float2 q = float2(x, (z - _Bolt.x) / _Bolt.z) / s; float bolt = min(seg(q, float2(.30, .95), float2(-.32, -.02)), min(seg(q, float2(-.32, -.02), float2(.32, .02)), seg(q, float2(.32, .02), float2(-.30, -.95)))) * s - s * .17;
            half boltOn = saturate(.5 - bolt / px), boltBed = saturate(.5 - (bolt - s * .24) / px);
            // arrow heads run ahead beside the blocks while there is help
            float side = abs(x) - _Bar.w - _Bar.z - gap * 2.2, wide = _Bar.z * .34 + gap; float t = frac((z - side * -.9) / (pitch * 2) - i.run.x * 2) - .5;
            half arrow = step(.02, help) * saturate(.5 - max(abs(side - wide) - wide, abs(t) * pitch * 2 - pitch * .34) / px) * step(_Bar.x - pitch * .5, z) * step(z, _Bar.y + pitch * .5);
            half3 tint = lerp(_Low.rgb, _High.rgb, smoothstep(.55, .95, burn > .5 ? 1 : full)); half stream = burn * saturate(sin(z / pitch * 2.1 + i.run.x * 25.13)); // light runs back along it while it burns
            half sweep = ready * saturate(1 - abs(z - lerp(_Bar.x - pitch, _Bolt.x + s * 2, i.run.x)) / pitch);
            half3 c = half3(.010, .016, .034); half cover = max(bed, boltBed) * (_Lane > .5 ? .72 : .94);
            c = lerp(c, half3(.26, .36, .50), max(ring, boltOn * .55)); half pulse = next * solid * fill * (.35 + .65 * beat); c = lerp(c, tint, pulse);
            half on = solid * lit; c = lerp(c, tint * (1 + .25 * burn) + stream * .6 + sweep * .9, on); c = lerp(c, lerp(_High.rgb, half3(1, .93, .60), .35 + .5 * beat), boltOn * ready); c += ring * lit * .22;
            c = lerp(c, _Help.rgb, arrow); cover = max(cover, max(arrow * (.55 + .45 * help), max(on, boltOn * ready)));
            half edge = saturate((1 - abs(i.uv.x)) * i.uv.z / px); return half4(c, 1) * cover * edge;
        }
        ENDHLSL
    }
} }

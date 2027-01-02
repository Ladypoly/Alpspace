// The boost level: blocks that fill up one after the other, five big ones on the deck of a board, on skis and a sled, and ten of light on the snow right in front of it (_Lane), where a rider sees it
// without looking down. Length and shape say it, never colour alone: empty blocks are hollow, the one being filled swells and snaps into place, a full gauge lights the bolt at its end.
// The object's scale carries the numbers, and the shader takes them out again: x = 1 + how full (0 to .98) + 1 for every twentieth it burns; z = 1 + help for whoever is behind (0 to .98) + 1 for every ninth of what has just come in
// + 10 for every 31st it has popped up (only while riding on the snow: its blocks jump up one after the other and drop away again); y, on the snow = 1 + how hard it bends to the side, -.45 to .45, on the deck = 1 + how many specials this run has (0 to 3) + 4 while the boost never ends. An x near nothing: not there at all.
// Mesh: uv x across (-1 to 1), y metres along it from the middle, z half its width there, w half its length.
Shader "Alpspace/Boost" {
Properties {
    _Low ("Colour, empty end", Color) = (0,.50,1,1) _High ("Colour, full end", Color) = (1,.45,0,1) _Help ("Colour, catching up", Color) = (.55,1,.25,1)
    _Bar ("Blocks: first at, last at, half width, how far to each side", Vector) = (-.62,.44,.030,.10) _Bolt ("Bolt: at, half height, stretched by", Vector) = (.60,.085,1,0) _Blocks ("Blocks", Float) = 10 _Dots ("Dots for the specials: beside the middle, how far apart, radius", Vector) = (0,0,0,0) [Toggle] _Lane ("Light on the snow", Float) = 0 }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-5" "DisableBatching"="True" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off Offset -1, -1
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        CBUFFER_START(UnityPerMaterial) half4 _Low, _High, _Help; float4 _Bar, _Bolt, _Dots; float _Lane, _Blocks; CBUFFER_END
        static const float Nose = 1.0;
        struct A { float4 vertex : POSITION; float4 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 state : TEXCOORD1; float4 run : TEXCOORD2; nointerpolation half2 marks : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float4x4 m = GetObjectToWorldMatrix(); float3 X = float3(m._m00, m._m10, m._m20), Y = float3(m._m01, m._m11, m._m21), Z = float3(m._m02, m._m12, m._m22);
            float kx = max(length(X), .01), kz = max(length(Z), .01), marks = _Lane > .5 ? 0 : floor(length(Y) - .5);
            float a = max(kx - 1, 0), b = max(kz - 1, 0), bow = _Lane > .5 ? (length(Y) - 1) / .45 : 0;
            float heat = floor(a + .005), whole = floor(b + .005), help = saturate((b - whole) / .98), out_ = floor(whole / 10 + .01), came = (whole - out_ * 10) / 9, full = saturate((a - heat) / .98); heat /= 20; out_ /= 31;
            float t = fmod(_Time.y, 600); float3 p = i.vertex.xyz;
            if (_Lane > .5) {
                float d = max(p.z - Nose, 0) * out_ * (1 + .16 * heat + .05 * heat * sin(t * 31)); // shot out ahead while it burns
                float k = bow * .36, turn = k * d; float2 mid = float2(k * d * d * .5, Nose + d - turn * turn * d / 6); // an arc, like the track the board is about to draw
                float wide = p.x * (.80 + .20 * out_) * (1 + .10 * came + .07 * heat * sin(t * 47 + d * 5)); mid.x += heat * .014 * sin(t * 83 + d * 9);
                p.xz = mid + float2(cos(turn), -sin(turn)) * wide; p.y += .08 + .17 * d - .10 * bow * wide * d; } // it rises ahead of the nose, towards the eye, and leans into the turn: flat on a steep slope it would lie below the edge of a headset's picture
            float3 ws = float3(m._m03, m._m13, m._m23) + X / kx * p.x + Y / max(length(Y), .01) * p.y + Z / kz * p.z;
            o.pos = TransformWorldToHClip(ws);
            if (_Lane > .5) { // it lies over the bumps between the board and its light: its place is its own, only what may hide it stands a good metre further off
                float4 q = TransformWorldToHClip(ws + normalize(_WorldSpaceCameraPos - ws) * min(1.1, distance(_WorldSpaceCameraPos, ws) * .5)); if (o.pos.w > .05 && q.w > .05) o.pos.z = q.z / q.w * o.pos.w; }
            #if !defined(STEREO_INSTANCING_ON) && !defined(STEREO_MULTIVIEW_ON)
            if (_Lane > .5) { // a flat screen sees little of the snow close by: there the light slides up as far as it takes to stand on the lower edge
                float4 near = TransformWorldToHClip(float3(m._m03, m._m13, m._m23) + Z / kz * 2.0); float2 at = near.xy / max(near.w, .01); float lift = max(0, -.80 - at.y * _ProjectionParams.x), flat_ = saturate(lift * 4);
                if (flat_ > 0) { float d = max(i.vertex.z - Nose, 0) * out_ * (1 + .16 * heat), deep = 1 / (1 + d * .34); float2 s = float2(at.x + bow * d * d * .062, -.97 + (1 - deep) * 1.02 + .02 * came);
                    float w = i.vertex.x * deep * .60 * (1 + .10 * came + .07 * heat * sin(t * 47 + d * 5)); s.x += (w + heat * .006 * sin(t * 83 + d * 9)) * abs(UNITY_MATRIX_P._m00) * .5; s.y -= w * bow * d * .16; o.pos.xy = lerp(o.pos.xy / max(o.pos.w, .01), float2(s.x, s.y * _ProjectionParams.x), flat_) * o.pos.w; if (o.pos.w < .2) o.pos.xyw = float3(lerp(at, float2(s.x, s.y * _ProjectionParams.x), flat_), 1); } }
            #endif
            o.marks = half2(marks >= 4 ? marks - 4 : marks, marks >= 4); if (_Lane < .5 && kx < .5) o.pos = float4(2, 2, 2, 1);
            if (out_ < .01) o.pos = float4(2, 2, 2, 1);
            o.uv = i.uv; o.state = half4(full, heat, came, help); o.run = float4(frac(t * .9), .5 + .5 * sin(t * 7.5), frac(t * 2.6), out_); return o;
        }
        float box(float2 p, float2 h, float r) { float2 d = abs(p) - h + r; return length(max(d, 0)) + min(max(d.x, d.y), 0) - r; }
        float seg(float2 p, float2 a, float2 b) { float2 q = p - a, l = b - a; return length(q - l * saturate(dot(q, l) / dot(l, l))); }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half full = i.state.x, heat = i.state.y, came = i.state.z, help = i.state.w, ready = max(step(.955, full), i.marks.y) * (1 - heat); float beat = i.run.y;
            float x = i.uv.x * i.uv.z, z = i.uv.y, px = max(fwidth(z), fwidth(x)) + 1e-5, last = _Blocks - 1, pitch = (_Bar.y - _Bar.x) / last, gap = min(pitch * .17, _Bar.z * .22);
            float lean = _Lane > .5 ? abs(x) * .42 - _Bar.z * .21 : 0, zz = z + lean; // on the snow each block is an arrow head
            float n = clamp(round((zz - _Bar.x) / pitch), 0, last), step_ = full * _Blocks - n; float2 at = float2(abs(x) - _Bar.w, zz - _Bar.x - n * pitch);
            half lit = smoothstep(.02, .10, step_), young = lit * saturate(1.35 - step_), wave = saturate(1 - abs(n / last * 1.5 - (1 - came) * 1.7) * 3) * step(.02, came); // the newest block, and a jolt that runs through all of them when something comes in
            float grow = 1 + lit * (.16 * young * (.6 + .4 * beat) + .30 * wave + .10 * ready * saturate(1 - abs(frac(i.run.x - n / _Blocks) - .5) * 5) + .12 * heat * (frac(i.run.z * 3 + n * .37) - .3));
            float taper = _Lane > .5 ? 1 - .46 * n / last : 1; float2 h = float2(_Bar.z * taper, pitch * .5 - gap) * float2(lerp(1, grow, .8), grow);
            // popping up: one after the other from the tail, each past its size and back, white-hot as it comes
            float up = saturate(i.run.w * 1.7 - n / last * .7), u_ = up - 1, pop = max(1 + 2.7 * u_ * u_ * u_ + 1.7 * u_ * u_, 0); half there = saturate(up * 5), flare = there * (1 - up); h *= pop;
            float r = min(h.x, pitch) * .24, block = box(at, h, r), line_ = min(_Bar.z, pitch) * .10;
            half solid = saturate(.5 - block / px), ring = saturate(.5 - (abs(block + line_ * .5) - line_ * .5) / px), bed = saturate(.5 - (block - gap * .85) / px);
            solid *= there; ring *= there; bed *= there;
            // the bolt at the end: it jumps when the gauge is full
            float ub = saturate(i.run.w * 3 - 2) - 1, popB = max(1 + 2.7 * ub * ub * ub + 1.7 * ub * ub, .001); float s = _Bolt.y * popB * (1 + ready * (.18 + .22 * beat) + .2 * heat); float2 q = float2(x, (z - _Bolt.x) / _Bolt.z) / s; float bolt = min(seg(q, float2(.30, .95), float2(-.32, -.02)), min(seg(q, float2(-.32, -.02), float2(.32, .02)), seg(q, float2(.32, .02), float2(-.30, -.95)))) * s - s * .17;
            half boltOn = saturate(.5 - bolt / px), boltBed = saturate(.5 - (bolt - s * .24) / px);
            // arrow heads run ahead beside the blocks while there is help, and as hot streaks while it burns
            float hot = _Lane * heat, side = abs(x) - _Bar.w - _Bar.z - gap * 2.2, wide = _Bar.z * .22 + gap; float t = frac((z + side * .9) / (pitch * 2) - lerp(i.run.x * 2, i.run.z * 2, step(.02, hot))) - .5;
            half arrow = max(step(.02, help), hot) * saturate(.5 - max(abs(side - wide) - wide, abs(t) * pitch * 2 - pitch * lerp(.34, .62, hot)) / px) * step(_Bar.x - pitch * .5, z) * step(z, _Bar.y + pitch * .5);
            // every block has a colour of its own, from cold to hot; burning, all of them glow and light races ahead through them
            half warm = smoothstep(.15, .95, n / last); half3 tint = lerp(lerp(_Low.rgb, _High.rgb, warm), _High.rgb, max(ready, heat)); float race = frac(n / _Blocks * 1.6 - i.run.z * 2); half flash_ = heat * (race * race);
            half dome = saturate(-block / (min(h.x, h.y) + 1e-4)); half3 body = tint * (.62 + .55 * dome) + (.10 + .75 * flash_ + .55 * wave + .35 * young * beat) * lerp(tint, half3(1, .96, .84), .7);
            half3 c = half3(.010, .016, .034); half cover = max(bed, boltBed) * (_Lane > .5 ? lerp(.40, .72, lit) : .94);
            c = lerp(c, half3(.24, .36, .54) * (1 + _Lane * .5), max(ring * .8, boltOn * .55)); cover = max(cover, _Lane * ring * .8); half on = solid * lit;
            c = lerp(c, body, on); c = lerp(c, half3(1, .97, .88), solid * flare * .9); cover = max(cover, solid * flare); c += ring * flare * half3(.6, .8, 1); c += ring * lit * (.20 + .5 * wave + .35 * heat) * lerp(tint, half3(1, 1, 1), .5); c = lerp(c, lerp(_High.rgb, half3(1, .94, .62), .40 + .6 * beat), boltOn * max(ready, heat * .8));
            c = lerp(c, lerp(_Help.rgb, lerp(_High.rgb, half3(1, .85, .45), .35), hot), arrow); cover = max(cover, max(arrow * (.55 + .45 * max(help, hot * saturate(1.2 - (z - _Bar.x) / (_Bar.y - _Bar.x)))), max(on, boltOn * ready)));
            // three dots beside the bolt, one for every special of this run. While the boost never ends all three are lit, and so is the bolt
            if (_Dots.z > 0) { float slot = clamp(round((z - _Bolt.x) / _Dots.y), -1, 1), dot_ = length(float2(x - _Dots.x, z - _Bolt.x - slot * _Dots.y)) - _Dots.z * popB, grown = step(.01, popB); half got = step(slot + 1.5, max(i.marks.x, i.marks.y * 3)), inner = saturate(.5 - dot_ / px), hollow = grown * saturate(.5 - (abs(dot_ + _Dots.z * .15) - _Dots.z * .15) / px);
                cover = max(cover, grown * saturate(.5 - (dot_ - _Dots.z * .35) / px) * .94); c = lerp(c, half3(.24, .36, .54), hollow); c = lerp(c, lerp(_High.rgb, half3(1, .94, .62), .35), inner * got); }
            // the light it throws on the snow round the lit blocks
            half halo = _Lane * there * lit * exp2(-max(block, 0) / (gap * (2.4 + 3 * heat))) * (1 - solid) * (.16 + .30 * heat + .30 * wave + .10 * ready * beat); halo *= smoothstep(0, .55, 1 - abs(i.uv.x)) * smoothstep(0, .16, i.uv.w - abs(z));
            half edge = saturate((1 - abs(i.uv.x)) * i.uv.z / px) * smoothstep(0, .12, i.run.w); return half4(c * cover + tint * halo, cover) * edge;
        }
        ENDHLSL
    }
} }

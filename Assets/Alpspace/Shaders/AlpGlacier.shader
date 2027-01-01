// A glacier's steep wall: deep ice with cracks, air and old dust in it, and things frozen in that come out of the dark now and then. What it looks like: AlpGlacier.hlsl. Opaque, one pass, no depth or colour picture; a short march only through the body of the one thing that shows.
// The mesh: uv metres along and up; corner colour r thickness (0 snow, 1 deep clear ice), g shade, b sun through thin ice, a 1 on the side riders see; TEXCOORD1 rgb the light of its place, as the ramp's other meshes have it in their corners (with _WAVE: the lightmap's uv).
// The hidden things stand on planes in the mesh's own metres, so nothing may merge it with other meshes (no static batching).
Shader "Alpspace/Glacier" {
Properties {
    [NoScaleOffset] _Ice ("Inside, 8 m: cracks R and A, bubbles G, milk B", 2D) = "gray" {} [NoScaleOffset] _Skin ("Face, 4 m: hollows RG, frost B, hair cracks A", 2D) = "gray" {} [NoScaleOffset] _Things ("Hidden: light R, warm G, how far out B, cut-out A", 2D) = "black" {}
    [NoScaleOffset] _Detail ("Snow R, ice G, glint A", 2D) = "gray" {} _Tint ("Colour of the ice", Color) = (1, 1, 1, 1)
    _Far ("Simple from, to (metres)", Vector) = (45, 75, 0, 0) _Slot ("For pictures: this thing stays, below 0 the clock", Float) = -1 _Much ("and shows so much", Range(0, 1)) = 1 _Clock ("Seconds the hidden things' clock is ahead", Float) = 0
    [Header(Frozen Wave only)] _Look ("Hidden thing: middle u, v, halves", Vector) = (0, 0, 0, 0) _At0 ("middle; metres from its foremost point to its back", Vector) = (0, 0, 0, 0) _Right0 ("right / half width; how deep its lamp sits", Vector) = (1, 0, 0, 0) _Up0 ("up / half height", Vector) = (0, 1, 0, 0) _Comes ("every, starts at (0 to 1), seen for (seconds), always (0 or 1)", Vector) = (97, .3, 30, 1) _Lamp ("Its lamp: where in halves (x, y), 1 / reach squared, how bright", Vector) = (-.902, .168, .05, 1) [Toggle(_WAVE)] _Wave ("Wave", Float) = 0 [NoScaleOffset] _Mask ("Snow R, streaks G, dark B, frost A", 2D) = "red" {} [NoScaleOffset] _MaskSkin ("Normal RG, height B", 2D) = "gray" {} _MaskST ("uv to picture: scale, offset", Vector) = (.0052083, .015625, -1.2864583, .09375) _Arrows ("Arrows: from u, to u, middle v, strength", Vector) = (286, 396, 12, 1) _Clear ("Window in the frost round what is hidden", Range(0, 1)) = 0
}
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
    HLSLINCLUDE
    #pragma shader_feature_local _WAVE
    #ifdef _WAVE
    #include "Assets/Alpspace/Wave/WaveKit.hlsl"
    #else
    #include "Assets/Alpspace/Shaders/Alp.hlsl"
    #endif
    CBUFFER_START(UnityPerMaterial)
    float4 _Look, _At0, _Right0, _Up0, _Comes, _Lamp, _Far, _MaskST, _Arrows; half4 _Tint; float _Slot, _Much, _Clear, _Clock;
    CBUFFER_END
    float4 _AlpRoomTime; // the same for everybody in the room, set once: x seconds within the cycle, y Unity's Time.time at that moment. Never set (0, 0): everybody's own time. output/glacier/clock.md
    ENDHLSL
    Pass {
        HLSLPROGRAM
        #pragma target 3.5
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #pragma multi_compile _ LIGHTMAP_ON
        TEXTURE2D(_Ice); SAMPLER(sampler_Ice); TEXTURE2D(_Skin); SAMPLER(sampler_Skin); TEXTURE2D(_Things); SAMPLER(sampler_Things); TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        #define ICE(u, a, b) SAMPLE_TEXTURE2D_GRAD(_Ice, sampler_Ice, u, a, b)
        #define THING(u, a, b) SAMPLE_TEXTURE2D_GRAD(_Things, sampler_Things, u, a, b)
        #define THING_B(u, l) SAMPLE_TEXTURE2D_LOD(_Things, sampler_Things, u, l).b
        #ifdef _WAVE
        #define THING_SIZE float2(1024, 512)
        #else
        #define THING_SIZE float2(2048, 1024)
        #endif
        #define GRAIN(u, k) SAMPLE_TEXTURE2D_GRAD(_Detail, sampler_Detail, u, gx * (k), gy * (k)) // gx, gy: taken before any branch
        #ifdef _WAVE
        #define ICE_LAMP
        TEXTURE2D(_Mask); SAMPLER(sampler_Mask); TEXTURE2D(_MaskSkin); SAMPLER(sampler_MaskSkin);
        static half4 gSkin; // the wall's own bulges and drips, read once for everything
        #define SKIN(u, a, b) gSkin
        #define SUNAT WAVE_SUN
        #else
        #define SKIN(u, a, b) SAMPLE_TEXTURE2D_GRAD(_Skin, sampler_Skin, u, a, b)
        #define SUNAT ALP_SUN
        #endif
        #include "AlpGlacier.hlsl"
        #ifndef _WAVE
        #include "AlpGlacierThings.hlsl" // places and pictures of the hut wall's hidden things, written by output/glacier/place.py
        #endif
        #ifdef _WAVE
        #define ICE_CYCLE 9700. // a hundred turns
        #else
        #define ICE_CYCLE (THING_TURN * THING_RARE * (THINGS - 1.)) // 10500: then the same things come in the same order again
        #endif
        struct A { float4 vertex : POSITION; float3 normal : NORMAL; float4 tangent : TANGENT; half4 color : COLOR; float2 uv : TEXCOORD0; float4 light : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; float3 p : TEXCOORD1; half3 n : TEXCOORD2; half4 t : TEXCOORD3; half4 c : TEXCOORD4; half4 lit : TEXCOORD5; half4 fog : TEXCOORD6; half3 sky : TEXCOORD7; float3 eye : TEXCOORD8; nointerpolation half4 on : TEXCOORD9; half3 sun : TEXCOORD10; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 ws = TransformObjectToWorld(i.vertex.xyz); o.pos = TransformWorldToHClip(ws); o.p = i.vertex.xyz; o.n = i.normal; o.c = i.color;
        #ifdef _WAVE
            o.t = dot(i.tangent.xyz, i.tangent.xyz) > .01 ? i.tangent : half4(normalize(cross(i.normal, float3(0, 1, 0)) + float3(1e-4, 0, 0)), -1);
        #else
            o.t = half4(normalize(cross(i.normal, float3(0, 1, 0)) + float3(1e-4, 0, 0)), -1); // u runs to the right for whoever looks at the wall, so the mesh needs no tangents
        #endif
            float3 w = ws - _WorldSpaceCameraPos; float3 r = reflect(normalize(w), TransformObjectToWorldNormal(i.normal)); r.y = abs(r.y) + .05;
        #ifdef _WAVE
            o.uv = float4(i.uv, AlpLightUV(i.light.xy)); o.lit = 0; o.fog = WaveFog(ws); o.sky = WaveSkyColour(normalize(r));
        #else
            o.uv = float4(i.uv, 0, 0); o.lit = half4(i.light.rgb * 1.25, 0); o.fog = AlpFog(ws); o.sky = AlpSky(normalize(r));
        #endif
            o.sun = TransformWorldToObjectDir(SUNAT); o.eye = TransformWorldToObject(_WorldSpaceCameraPos); float y = fmod(_AlpRoomTime.x + (_Time.y - _AlpRoomTime.y) + _Clock + 2 * ICE_CYCLE, ICE_CYCLE); // everything that lives in the ice hangs on this one number, and it stays small
            // a slow clock, and never two things at once: each has its turn. Twelve seconds to come, as long to sink back. o.on: how much, lantern's flicker, slow heart, whose turn
        #ifdef _WAVE
            float t = frac(y / _Comes.x + _Comes.y) * _Comes.x; o.on = half4(max(saturate(t / 12) * saturate((_Comes.z - t) / 12), _Comes.w), 1, 1, 0);
        #else
            float turn = floor(y / THING_TURN), t = y - turn * THING_TURN; uint nr = (uint)turn; int n = _Slot >= 0 ? (int)_Slot : nr % THING_RARE == 13 ? THINGS - 1 : (int)((nr - (nr + 6) / THING_RARE) % (THINGS - 1)); o.on = half4(_Slot < 0 ? saturate((t - 4) / 12) * saturate((gPlay[n].x + 4 - t) / 12) : _Much, 1 + .07 * sin(y * 9.1) * sin(y * 5.3 + 1) + .05 * sin(y * 2.3), .72 + .28 * sin(y * 1.25), n);
        #endif
            return o;
        }
        half3 Knee(half3 c, half k, half r) { return min(c, k + r * (1 - exp(-max(c - k, 0) / r))); }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); float2 uv = i.uv.xy; IceIn k; k.uv = uv; k.dx = ddx(uv); k.dy = ddy(uv); float3 w = i.eye.xyz - i.p; float dist = length(w); w /= dist;
            half3 n = normalize(i.n), t = normalize(i.t.xyz - n * dot(i.t.xyz, n)), b = cross(n, t) * i.t.w; float3 sun = i.sun;
            k.v = float3(dot(w, t), dot(w, b), max(dot(w, n), .02)); k.sun = float3(dot(sun, t), dot(sun, b), dot(sun, n)); k.far = smoothstep(_Far.x, _Far.y, dist); k.sky = i.sky; k.sunny = i.c.b; k.shade = i.c.g; k.glow = 0; k.thick = i.c.r;
            k.p = i.p; k.eye = i.eye.xyz; half frost, window_; k.on = i.on.x * step(.5, i.c.a);
        #ifdef _WAVE
            k.kind = 0; k.look = _Look; k.at = _At0.xyz; k.right = _Right0.xyz; k.up = _Up0.xyz; k.cell = float4(.5, .5, .497, .497); k.lamp = _Lamp; k.hue = half3(1, .40, .07); k.body = half3(max(_At0.w, .02), max(_At0.w, .02), _Right0.w);
        #else
            int j = (int)(i.on.w + .5); k.look = gLook[j]; k.at = gAt[j].xyz; k.right = gRight[j].xyz; k.up = gUp[j].xyz; k.cell = gCell[j]; k.kind = gPlay[j].y; k.lamp = float4(gLamp[j].xyz, gPlay[j].z < .5 ? 1 : gPlay[j].z < 1.5 ? i.on.y : i.on.z); k.hue = gHue[j].rgb; k.body = half3(gPlay[j].w, gPlay[j].w * (gPlay[j].y == 1 ? 1 : .955 + .045 * i.on.z), gHue[j].w); // it breathes
        #endif
            half3 c = 0;
        #ifdef _WAVE
            float3 ws = TransformObjectToWorld(i.p); half3 lit = AlpBakedLight(i.uv.zw); k.lit = lit; float2 q = uv * _MaskST.xy + _MaskST.zw; half in_ = step(abs(q.x - .5), .5) * step(abs(q.y - .5), .5) * step(.5, i.c.a); half4 m = lerp(half4(1, 0, 0, 0), SAMPLE_TEXTURE2D(_Mask, sampler_Mask, q), in_);
            float2 g = abs(i.n.y) > .6 ? ws.xz : abs(i.n.x) > abs(i.n.z) ? ws.zy : ws.xy; float2 gx = ddx(g), gy = ddy(g); half4 d = GRAIN(g * .21, .21); half high = .5; gSkin = half4(.5, .5, .5, 0);
            UNITY_BRANCH if (k.far < .99) { half4 s = SAMPLE_TEXTURE2D_GRAD(_MaskSkin, sampler_MaskSkin, q, k.dx * _MaskST.xy, k.dy * _MaskST.xy); gSkin = lerp(half4(.5, .5, .5, 0), half4(s.rg, s.b * .7 + d.g * .3, 0), in_ * (1 - k.far)); high = gSkin.b; }
            half tilt = dot(gSkin.rg * 2 - 1, half2(k.sun.xy)); // drifts and ridges: towards the sun or away from it
            half snow = smoothstep(-.02, .80, m.r * 3 - 1.4 + .5 * (high - .5) + (d.r - .5) * .16); // the picture draws the edge; the grain only breathes on it
            // arrows of light from within the ice, every 11 m
            UNITY_BRANCH if (uv.x > _Arrows.x && uv.x < _Arrows.y && i.c.a > .5) { float y = abs((uv.y - _Arrows.z) / 3.5), x = frac(uv.x / 11) * 11 - 5.5; half far_ = abs(x - 2.2 + y * 4.6), on = smoothstep(-.10, .42, 1.45 - far_ + .55 * (1.5 * (high - .5) + .9 * (d.r - .5))) * (1 - smoothstep(.95, 1.01, y)); k.glow = half3(1.28, .74, .25) * (on * (.6 + .4 * smoothstep(15, 80, dist)) * (.55 + .65 * saturate(1.45 - far_)) * (.45 + .75 * high) * _Arrows.w * (1 - .25 * m.a)); snow *= 1 - .72 * on * _Arrows.w; } // the light has melted the snow thin over itself
            // snow has the sky's blue in its shade and the low sun's gold in its light, and frost has both of snow. WaveGround needs the same line (WaveSnowLight in WaveKit.hlsl), or a border shows where the two meet
            half l0 = dot(lit, half3(.3, .5, .2)), sunny = saturate((lit.r - lit.b) / (l0 + .02) * 1.1 + .50); half3 white0 = Knee(l0 * lerp(half3(.56, .88, 1.32), half3(1.20, 1.01, .80), sunny), .46, .40);
            UNITY_BRANCH if (snow < .996) {
                k.thick = max(k.thick, m.b * .92); c = GlacierIce(k, frost, window_) * _Tint.rgb; half open_ = 1 - _Clear * .85 * window_, l = dot(lit, half3(.3, .5, .2));
                c = lerp(c, half3(.008, .075, .135) * (.25 + l), m.b * .35 * (1 - window_)); c = lerp(c, white0 * half3(.62, .90, 1.02), .7 * open_ * smoothstep(.10, .92, m.g * (.94 + (d.g - .5) * .40))); c = lerp(c, white0 * half3(.84, 1.04, 1.12) * (1 + tilt * .55), .92 * open_ * m.a * (.70 + .30 * m.a) * (1 + (d.r - .5) * .35)); // frost: a veil, not grains
            }
            UNITY_BRANCH if (snow > .004) { // the snow of WaveGround, so the wall has no border at its foot
                half3 v = TransformObjectToWorldDir(w); half e = GRAIN(g * .037 + .31, .037).r; half3 a = half3(.90, .94, .95) * white0; half lum = dot(a, half3(.3, .5, .2)); half3 white = a * lerp(half3(.70, .81, .93), half3(1.10, 1.08, 1.04), saturate(.60 + tilt * 2.4 + ((d.r - .5) * .70 + (e - .5) * .80) * (.45 + lum * .6)));
                white += half3(1, .90, .70) * (d.a * smoothstep(.86, 1, frac(d.a * 7 + dot(v, half3(31, 17, 23)))) * saturate(1.3 - dist * .025) * lum * 2); half back = saturate(dot(-v, WAVE_SUN)); back *= back; back *= back; white += half3(1, .74, .42) * back * lum * .14; c = lerp(c, white + k.glow * .35, snow);
            }
        #else
            half3 lit = i.lit.rgb; k.lit = lit; k.thick = smoothstep(.04, .66, i.c.r); k.shade = 1; half snow = 0; half4 d = 0; float2 p = TransformObjectToWorld(i.p).xz, gx = ddx(p), gy = ddy(p);
            UNITY_BRANCH if (i.c.r < .29) { d = GRAIN(p * .21, .21); snow = smoothstep(.82, .90, 1 - i.c.r + (d.r - .5) * .2); }
            UNITY_BRANCH if (snow < .996) c = GlacierIce(k, frost, window_) * _Tint.rgb;
            UNITY_BRANCH if (snow > .004) { // PracticeSnow's snow in the same light: no border to the ramp beside it
                half3 v = TransformObjectToWorldDir(w); half lum = dot(lit, half3(.3, .5, .2)), near = saturate(1.25 - dist / 260); half2 to = normalize(ALP_SUN.xz); half e = GRAIN(p * .037 + .31, .037).r, r0 = GRAIN(p * .21 + to * .018, .21).r, r1 = GRAIN(p * .061 + .13, .061).r, r2 = GRAIN(p * .061 + .13 + to * .016, .061).r;
                half g = saturate(.62 + ((d.r - r0) * .75 * near + (r1 - r2) * .50) * (.4 + lum) * 1.15 + (e - .5) * .70 + (r1 - .5) * .20); half3 white = Knee(lit, .46, .44) * lerp(half3(.56, .68, .88), half3(1.06, 1.04, 1.0), g);
                white += half3(1, .97, .90) * (d.a * smoothstep(.86, 1, frac(d.a * 7.0 + dot(v, half3(31, 17, 23)))) * lum * near * 1.7); half back = saturate(dot(-v, ALP_SUN)); back *= back; back *= back; white += half3(1, .92, .78) * back * lum * .10; c = lerp(c, white, snow);
            }
        #endif
            return half4(lerp(c, i.fog.rgb, i.fog.a), 1);
        }
        ENDHLSL
    }
    Pass { // what a bake sees of it
        Name "META"
        Tags { "LightMode"="Meta" }
        Cull Off
        HLSLPROGRAM
        #pragma vertex metaVert
        #pragma fragment metaFrag
        #define ALP_META_COLOR(t, c) lerp(half3(.82, .86, .90), half3(.10, .30, .42), c.r)
        #include "Assets/Alpspace/Shaders/AlpMeta.hlsl"
        ENDHLSL
    }
    Pass { Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ZWrite On ColorMask R
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        struct A { float4 vertex : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct V { float4 pos : SV_POSITION; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.pos = TransformWorldToHClip(TransformObjectToWorld(i.vertex.xyz)); return o; }
        half4 frag(V i) : SV_Target { return i.pos.z; }
        ENDHLSL
    }
} }

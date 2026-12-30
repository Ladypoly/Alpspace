// What a board strikes where there is no snow: sparks from rock, planks and rails, and on the lake a fan of water off each edge, a wake of foam and one big splash on the way in.
// Like the Wing: small meshes, and every spark and drop moves here, with nothing to do for the processor.
// The object's scale carries the numbers. Spray: x how much (0 to 1). Sparks: y below 2, z the speed in whole m/s and .25. Water: y = 2 + (sun in quarters + 5 * tenths of a second on the water, 0 to 15, + .05 + (turn + 1) * .45) / 10, turn -1 left to 1 right, z the speed.
// Splash: x how big, y how much of it is still to come (1 to 0), z = 1 + the speed in whole m/s + sun * .9.
// Mesh: alpha times ten says what a corner belongs to. 0 spark (a drop on the lake), 1 glow, 2 fan of water, 3 wake, 4 crown of the splash, 5 its drops, 6 clusters over the fan, 7 mist, 8 tongues of the splash, 9 the foam it leaves, 10 its mist. Red, green, blue: numbers of its own.
// Water flies as water does: every corner is a moment of a flight that began at the edge of the board, and the picture (tools/spray_tex.py) runs along with it. A rising threshold eats film, then threads, then drops.
Shader "Alpspace/Spray" {
Properties { [NoScaleOffset] _Water ("Water (tools/spray_tex.py)", 2D) = "black" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-11" "DisableBatching"="True" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        #define DEEP half3(.17, .47, .48) // water with the light through it
        #define LEAN -1 // -1: more water on the outside of the turn, as the snow does; 1: on the side one leans to
        TEXTURE2D(_Water); SAMPLER(sampler_Water);
        struct A { float4 vertex : POSITION; float4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float3 uv : TEXCOORD0; half4 tint : TEXCOORD1; half4 k : TEXCOORD2; half4 sun : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO }; // uv: place in the card or the picture, kind; k: threshold, how white, how much mist, how white that; sun: light on it, how soft its edge
        float2 Cell(float n, float2 q) { return float2(.75 + .25 * (.03 + .94 * (q.x * .5 + .5)), (3 - n + .03 + .94 * (q.y * .5 + .5)) * .25); }
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float4x4 m = GetObjectToWorldMatrix(); float3 X = float3(m._m00, m._m10, m._m20), Y = float3(m._m01, m._m11, m._m21), Z = float3(m._m02, m._m12, m._m22), at = float3(m._m03, m._m13, m._m23);
            float much = length(X), y = length(Y), z = length(Z); X /= much; Y /= y; Z /= z; float big = much, water = step(1.9, y), speed = water > .5 ? z : floor(z); much = saturate(much - .01) * step(.02, much);
            float kind = floor(i.color.a * 10 + .5), T = _Time.y; float3 q = i.vertex.xyz, p = 0, ws = at; float2 uv = q.xy; half4 tint = 0, k = 0; half on = 1, soft = .10, seen = 1;
            float code = (y - 2) * 10, tenth = floor(code + .02), grown = floor(tenth * .2 + .01), sunny = saturate((tenth - grown * 5) * .25), turn = clamp((code - tenth - .05) / .45 - 1, -1, 1) * water;
            if (kind > 3.5 && kind < 5.5 || kind > 7.5) { speed = floor(z + .001) - 1; sunny = saturate((z - speed - 1) / .9); }
            float sp = min(speed, 24);
            if (kind < .5 && water < .5) { // a spark: a thin line along its own flight, that hops once more where it falls back
                float life = lerp(lerp(.14, .34, i.color.r), lerp(.30, .74, i.color.r), step(frac(i.color.b * 5.3), .62) * .55), beat = T / life + i.color.g, age = frac(beat), t = age * life, own = frac(i.color.b + floor(beat) * .381), a = frac(own * 7.31), b = frac(own * 13.7), c = frac(own * 29.3);
                float s = a < .5 ? -1 : 1, wing = frac(a * 2), fan = step(b, .74), far = frac(own * 41.3), from = lerp(.45, -.70, wing); // most sparks leap ahead and out from the nose, small, but where a rider looking down the hill sees them; the rest stream back low
                float3 v = lerp(float3(s * (.25 + 1.3 * wing), .5 + 1.5 * c * c, -speed * (.18 + .35 * b)), float3(s * (.4 + 2.4 * wing), 2.5 + 2.7 * c, 3.0 + 4.6 * far - speed * .02), fan);
                p = float3(s * (.05 + .15 * wing), .01, from) + v * t; p.z += fan * (.78 - from); p.y -= 6 * t * t; v.y -= 12 * t;
                float hop = step(p.y, 0); p.y = lerp(p.y, -p.y * .45, hop); v.y = lerp(v.y, -v.y * .45, hop);
                float3 dir = X * v.x + Y * v.y + Z * v.z, mid = at + X * p.x + Y * p.y + Z * p.z, look = mid - _WorldSpaceCameraPos; float d = length(look); half hot = 1 - age;
                on = step(frac(own * 3.7), much * .85); float wide = (.0022 + min(d, 14) * .0011) * (.5 + hot) * on;
                ws = mid - dir * (q.y * min(.016, .10 / max(length(v), .01))) * on + normalize(cross(look, dir) + 1e-5) * q.x * wide;
                half3 c3 = lerp(half3(.95, .16, .02), lerp(half3(1.0, .42, .06), half3(1.0, .80, .46), saturate(hot * 2.4 - 1.4)), saturate(hot * 2)); tint = half4(c3, .92) * (saturate(hot * 4) * (1 - smoothstep(18, 40, d))) * saturate(age * 14);
            } else if (kind > .5 && kind < 1.5) { // the light they throw on the ground and on the board
                on = (1 - water) * much; float s = lerp(.035, .12, i.color.r); /* a faint warm spot at the edge, that holds still */ float3 look = normalize(at - _WorldSpaceCameraPos), R = normalize(cross(float3(0, 1, 0), look));
                ws = i.color.r > .5 ? at + Z * .5 + (X * q.x + Z * q.y * 1.5) * s : at + (R * q.x + cross(look, R) * q.y) * s; tint = half4(half3(1.1, .46, .10) * lerp(.22, .12, i.color.r), 0) * on;
            } else {
                float tau = saturate(1.01 - y) * 1.333, drift = speed * .97 * (1 - exp(-tau)); // the splash: seconds since it began, and how far it has flown on
                if (kind < 1.5 || kind > 5.5 && kind < 7.5) { // on its own flight, over and over: a drop, a cluster, a breath of mist
                    float life = kind < 1 ? lerp(.38, .72, i.color.r) : kind < 6.5 ? lerp(.42, .60, i.color.g) : lerp(.8, 1.1, i.color.g), beat = T / life + i.color.g, age = frac(beat), t = age * life, own = frac(i.color.b + floor(beat) * .381), a = frac(own * 7.31), b = frac(own * 13.7), c = frac(own * 29.3), e = frac(own * 41.3);
                    float s = kind < 1 ? (a < .5 ? -1 : 1) : i.color.r * 2 - 1, lean = turn * s * LEAN, m2 = much * (.72 + .55 * max(lean, 0) - .42 * max(-lean, 0)), v0 = (2.7 + .19 * min(sp, 18)) * sqrt(m2) * (.72 + .42 * b), up = lerp(.30, 1.05, c);
                    float ahead = step(frac(own * 61.7), kind > 6.5 ? .25 : kind > 5.5 ? 0 : .35), wide = frac(own * 83.1); float3 v = lerp(float3(s * cos(up), sin(up), (.72 + .9 * c * (1 - c))) * v0, float3(s * (.9 + 2.3 * wide), 1.7 + 2.0 * c, 3.2 + 3.6 * e) * (.62 + .025 * sp) * (.55 + .45 * m2), ahead); float slow = kind > 6.5 ? 1.5 : .8;
                    p = float3(s * .15, 0, lerp(lerp(.75, .25, e), .75, ahead)) + v * t / float3(1 + .8 * t, 1, 1); p.z -= .5 * sp * slow * t * t; p.y -= 4.9 * t * t * (kind > 6.5 ? .35 : 1); v.y -= 9.8 * t; v.z -= sp * slow * t; v.x /= 1 + .8 * t;
                    on = step(frac(own * 3.7), much * 1.4) * step(-.03, p.y) * water; float3 mid = at + X * p.x + Y * p.y + Z * p.z, dir = X * v.x + Y * v.y + Z * v.z, look = mid - _WorldSpaceCameraPos; float d = length(look);
                    if (kind < 1) { float r = (.0024 + .0046 * b * b * e + d * .0005) * on; ws = mid - dir * (q.y - .5) * (.010 + r * .25) * on + normalize(cross(look, dir) + 1e-5) * q.x * r; seen = .85 * saturate((1 - age) * 5) * saturate(age * 12); }
                    else {
                        float n = step(.5, frac(a * 5)) + (kind > 6.5 ? 0 : 2), h = kind > 6.5 ? .14 + .36 * age : (.09 + .42 * age) * (.55 + .6 * sqrt(m2)) * (.75 + .5 * e); h *= on; look /= d;
                        float3 U = dir - look * dot(dir, look); U = normalize(U + 1e-4); float3 R = cross(look, U); ws = mid + (R * q.x * (kind > 6.5 ? 1 : .68) + U * q.y) * h; uv = Cell(n, float2(b < .5 ? -q.x : q.x, q.y));
                        if (kind < 6.5) { k = half4(.16 + .60 * age, .30 + .6 * age, .16, 1); soft = .16; seen = saturate(age * 7) * saturate((1 - age) * 3.5) * .9; }
                        else { k = half4(1.2, 1, .36 * (.4 + .6 * m2), 1); seen = saturate(age * 5) * (1 - age) * (1 - age); }
                    }
                } else if (kind < 2.5) { // the fan: q.y how steep it left, q.z how long ago
                    float s = q.x, e = q.y, a = q.z, lay = i.color.r, lean = turn * s * LEAN, m2 = much * (.72 + .55 * max(lean, 0) - .42 * max(-lean, 0)), t = a * (.44 + .008 * sp) * (.6 + .4 * m2) * (1 - .35 * lay), born = T - t;
                    float v0 = (2.7 + .19 * min(sp, 18)) * sqrt(m2) * (1 - .30 * lay) * (1 + .07 * sin(born * 17 + s * 2 + e * 2 + lay * 4) + .035 * sin(born * 31 + e * 3 + s)), up = lerp(.16, 1.02, e) + lay * .14 + .04 * sin(born * 11 + s);
                    float3 v = float3(s * cos(up), sin(up), lerp(.72 + .9 * e * (1 - e), .55 - .4 * e, lay)) * v0; float land = v.y / 4.6 + .01; t = min(t, land); p = float3(s * .13, 0, .70 - .55 * e * (.6 + lay) - .2 * lay) + v * t / float3(1 + .8 * t, 1, 1); p.z -= .5 * sp * t * t; p.y -= 4.6 * t * t; seen = smoothstep(-.06, .05, p.y) * smoothstep(1, .72, a) * saturate(a * 9); p.y = max(p.y, .004); on = water * much; seen *= saturate(on * 4);
                    ws = at + X * p.x + Y * p.y + Z * p.z; uv = float2(.5 * (.012 + .976 * abs(e * 2 - 1)), frac(T * 1.4) + lay * .37 + s * .11 + e * .43 - t * 1.4);
                    float3 on1 = float3(v.x, v.y - 9.2 * t, v.z - sp * t), on2 = float3(-s * sin(up), cos(up), lerp(.9 - 1.8 * e, -.4, lay)) * (v0 * t * .86) - float3(0, 0, .55 * (.6 + lay)), side = normalize(cross(on1, on2) + 1e-4), see = normalize(_WorldSpaceCameraPos - ws); seen *= smoothstep(.02, .45, abs(dot(X * side.x + Y * side.y + Z * side.z, see)));
                    k = half4(.10 + .64 * pow(a, .65) + .26 * smoothstep(.70, 1, e) + .15 * smoothstep(.2, 0, e) + (1 - m2) * .06, .25 + .95 * a + .2 * e, .42 * saturate(a * 2) * (1 - a) * smoothstep(1, .4, e) * smoothstep(0, .45, e), 1);
                } else if (kind < 3.5) { // foam that stays on the water, along the way the board came
                    float a = q.y, x = q.x, t = a * 1.7, d = t * speed, bent = turn * 6.67 / max(speed * speed, 9), th = clamp(bent * d, -1.5, 1.5); if (abs(bent) < 1e-3) bent = 1e-3 * (bent < 0 ? -1 : 1);
                    float half_ = .20 + d * .085 + .25 * a, turned = sin(th), r = abs(x); on = water * much; d = abs(th) > .002 ? sin(th) / bent : d;
                    p = float3((1 - cos(th)) / bent + x * half_ * cos(th), .010, .45 - d + x * half_ * turned); ws = at + X * p.x + Y * p.y + Z * p.z; uv = float2(.5 + .25 * (.02 + .96 * (x * .5 + .5)), frac(T * 2) - t * 2);
                    float arm = exp(-pow((r - .80) / .13, 2)), mid = exp(-pow(r * (.20 + d * .085) / .24, 2)), f = saturate(arm * lerp(1.1, .9, a) + mid * (1 - .6 * a) + .10); seen = saturate(on * 1.6) * smoothstep(0, .05, a) * smoothstep(1, .55, a) * smoothstep(1, .93, r) * smoothstep(0, .30, grown * .1 + .1 - t + step(14.5, grown));
                    k = half4(lerp(.62, .02, f) + .20 * a, .8, .55 * mid * (1 - a), .25); soft = .16; seen *= .92;
                } else if (kind < 4.5) { // the crown: q.x round it, q.y from its foot to its rim
                    float a = q.x * 6.2831853, h = q.y, sidew = smoothstep(.12, .75, abs(sin(a))), jag = sin(a * 5 + 1) * .5 + sin(a * 9 + 2.3) * .3 + sin(a * 14) * .2, up = big * lerp(2.3, 5.7, sidew) * (1 + .22 * jag), out_ = big * 2.6 * (1 + .12 * jag), t = tau * (.72 + .28 * h);
                    float r = big * .30 + out_ * t / (1 + 1.5 * t) * (.55 + .45 * h); p = float3(sin(a) * r, max(up * t * h - 4.9 * t * t * h, 0), cos(a) * r + drift); ws = at + X * p.x + Y * p.y + Z * p.z;
                    float w6 = abs(frac(q.x * 3) * 2 - 1); uv = float2(.5 * (.012 + .976 * w6), h * (.16 + .30 * saturate(tau * 2)) - tau * .25); k = half4(.08 + .62 * saturate(tau * 1.5) * (.35 + .65 * h) + .42 * smoothstep(.55, 1, h), .10 + .8 * h + tau, .7 * h * (1 - h), 1);
                    seen = saturate(tau * 14) * smoothstep(.02, .10, up * t - 4.9 * t * t) * smoothstep(.95, .55, tau);
                } else if (kind > 8.5 && kind < 9.5) { // the foam it leaves
                    float a = q.x * 6.2831853, r = big * lerp(.22, .55 + 2.1 * tau / (.35 + tau), q.y); p = float3(sin(a) * r, .008, cos(a) * r * 1.5 + tau * .8 * big); ws = at + X * p.x + Y * p.y + Z * p.z; uv = float2(.5 + .25 * (.02 + .96 * abs(frac(q.x * 2) * 2 - 1)), q.y * .36);
                    k = half4(.10 + .42 * tau + .35 * smoothstep(.6, 1, q.y), 1, .5 * (1 - tau) * (1 - q.y), .25); soft = .16; seen = saturate(tau * 9) * smoothstep(1.33, .7, tau) * smoothstep(1, .85, q.y) * .92;
                } else { // tongues that shoot out of it, drops, mist
                    float a = i.color.r * 6.2831853, b = i.color.g, c = i.color.b, sidew = smoothstep(.12, .75, abs(sin(a))), age = saturate(tau / (kind > 9.5 ? 1.25 : .80 + .3 * b)), t = age * (kind > 9.5 ? 1.25 : .80 + .3 * b); float2 o2 = float2(sin(a), cos(a));
                    float up = big * lerp(2.2, 5.7, sidew) * (.55 + .65 * c), out_ = big * (1.2 + 2.6 * b), rise = max(up * t - 4.9 * t * t * (kind > 9.5 ? .4 : 1), -.03), r = big * .30 + out_ * t / (1 + 1.2 * t); p = float3(o2.x * r, rise, o2.y * r + drift);
                    float3 mid = at + X * p.x + Y * p.y + Z * p.z, look = mid - _WorldSpaceCameraPos; float d = length(look); look /= d; float3 v = X * o2.x * out_ * .7 + Y * (up - 9.8 * t) + Z * (o2.y * out_ * .7 + speed * .3 * exp(-1.9 * tau)), U = normalize(v - look * dot(v, look) + 1e-4), R = cross(look, U);
                    if (kind < 5.5) { float s = (.003 + .006 * b * c + d * .0005) * step(-.02, p.y); ws = mid + (R * q.x + U * q.y * 1.7) * s; seen = .9 * saturate((1 - age) * 4) * saturate(age * 20); uv = q.xy; }
                    else if (kind < 8.5) { U = normalize(X * o2.x * .55 + Y * 1.25 + Z * o2.y * .35); U = normalize(U - look * dot(U, look)); R = cross(look, U); float h = big * (.18 + .92 * saturate(t * 2.4)) * (.6 + .6 * c) * lerp(.50, 1, sidew); float3 foot = at + X * p.x + Z * p.z + Y * max(rise * .55 - .02, -.02); ws = foot + (R * q.x * .52 + U * (q.y * .5 + .5)) * h; uv = Cell(floor(frac(b * 7.7) * 4), float2(c < .5 ? -q.x : q.x, q.y)); k = half4(.14 + .95 * age, .20 + .7 * age, .24, 1); soft = .20; seen = saturate(age * 9) * smoothstep(1, .6, age); }
                    else { float h = big * (.26 + .50 * age); ws = mid + (R * q.x + U * q.y) * h; uv = Cell(step(.5, b), q.xy); k = half4(1.2, 1, .42, 1); seen = saturate(age * 6) * (1 - age) * (1 - age); }
                }
                float3 look = ws - _WorldSpaceCameraPos; float d = length(look); half through = saturate(dot(look / d, ALP_SUN)); through *= through; through *= through; // the sun shines through it
                half3 lit = ALP_SUNLIGHT * ((.22 + .80 * sunny) * (1 + .75 * through * sunny)) + ALP_SHADELIGHT * .9; o.sun = half4(lit, soft); seen *= smoothstep(.40, .95, d); tint = seen; if (kind < 1 || kind > 4.5 && kind < 5.5) tint = half4(lit, 1) * seen;
            }
            if (on <= 0 || kind > 5.5 && kind < 7.5 && tint.a < .015) ws = at; // folded away
            o.pos = TransformWorldToHClip(ws); o.uv = float3(uv, kind + water * .25); o.tint = tint * (1 - AlpFog(ws).a); o.k = k; if (kind < 1.5) o.sun = 0; return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 x = SAMPLE_TEXTURE2D(_Water, sampler_Water, i.uv.xy); half2 c = i.uv.xy;
            if (i.uv.z < .1) return i.tint * saturate((1 - abs(c.x)) * 2.2) * (1 - c.y * .8);
            half r = saturate(1 - dot(c, c));
            if (i.uv.z < .5) return i.tint * saturate((1 - c.x * c.x - (c.y * 2 - 1) * (c.y * 2 - 1)) * 2);
            if (i.uv.z < 1.5) return i.tint * (r * r);
            if (i.uv.z > 4.5 && i.uv.z < 5.5) return i.tint * saturate(r * 2.5);
            half over = x.r - i.k.x, a = smoothstep(0, i.sun.w, over), white = saturate(i.k.y + x.g * .8 - .45), glint = x.g * x.g; glint *= glint; // thick and young: green, with the lake behind it; torn: white
            half3 body = lerp(i.sun.rgb * DEEP, i.sun.rgb, white) * (.42 + .82 * x.g) + i.sun.rgb * glint * .6; a *= lerp(.55, .95, white);
            half mist = x.b * i.k.z * (1 - a);
            return half4(body * a + i.sun.rgb * lerp(DEEP, half3(1, 1, 1), i.k.w) * mist, a + mist) * i.tint.a;
        }
        ENDHLSL
    }
} }

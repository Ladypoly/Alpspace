// What a board strikes where there is no snow: sparks from rock, planks and rails, and on the lake two walls of water, a wake of foam and one big splash on the way in.
// Like the Wing: small meshes, and every spark and sheet of water moves here, with nothing to do for the processor.
// The object's scale carries the numbers. Spray: x how much (0 to 1), y how much sun, z the speed in whole m/s and, after the point, .25 for sparks or .75 for water.
// Splash: x how big, y how much of it is still to come (1 to 0).
// Mesh: alpha times five says what a corner belongs to. 0 spark, 1 glow, 2 wall of water, 3 wake, 4 ring of the splash (blue 1: the foam it leaves), 5 its drops. Red, green, blue: numbers of its own.
Shader "Alpspace/Spray" {
Properties { [NoScaleOffset] _Noise ("Noise R", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent-11" "DisableBatching"="True" }
    Pass {
        Blend One OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "Alp.hlsl"
        TEXTURE2D(_Noise); SAMPLER(sampler_Noise);
        struct A { float4 vertex : POSITION; float4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; float4 uv : TEXCOORD0; half4 tint : TEXCOORD1; half3 k : TEXCOORD2; UNITY_VERTEX_OUTPUT_STEREO }; // uv: place in the card, place in the noise; k: kind, how torn, height in the sheet
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float4x4 m = GetObjectToWorldMatrix(); float3 X = float3(m._m00, m._m10, m._m20), Y = float3(m._m01, m._m11, m._m21), Z = float3(m._m02, m._m12, m._m22), at = float3(m._m03, m._m13, m._m23);
            float much = length(X), sunny = length(Y), z = length(Z); X /= much; Y /= sunny; Z /= z; float speed = floor(z), water = step(.5, z - speed); much = saturate(much - .01) * step(.02, much);
            float kind = floor(i.color.a * 5 + .5); float3 q = i.vertex.xyz, p = 0, ws; float4 uv = float4(q.xy, 0, 0); half4 tint = 0; half torn = 0, high = 0, on = 1;
            half3 lit = ALP_SUNLIGHT * (.25 + .85 * saturate(sunny)) + ALP_SHADELIGHT * .9;
            if (kind < .5) { // a spark: a thin line along its own flight, that hops once more where it falls back. On the lake the same cards are drops
                float life = lerp(lerp(.14, .34, i.color.r), lerp(.30, .74, i.color.r), max(water, step(frac(i.color.b * 5.3), .62) * .55)), turn = _Time.y / life + i.color.g, age = frac(turn), t = age * life, own = frac(i.color.b + floor(turn) * .381), a = frac(own * 7.31), b = frac(own * 13.7), c = frac(own * 29.3);
                float s = a < .5 ? -1 : 1, front = step(b, .42) * water, wing = frac(a * 2), fan = step(b, .74) * (1 - water), far = frac(own * 41.3); // most sparks leap ahead and out from the nose, small, but where a rider looking down the hill sees them; the rest stream back low
                float3 v = lerp(float3(s * (.25 + 1.3 * wing), .5 + 1.5 * c * c, -speed * (.18 + .35 * b)), float3(s * (.9 + 2.4 * wing), 2.4 + 3.6 * c, 5.2 - speed * .08 * wing), water);
                v = lerp(v, float3(s * (.4 + 2.4 * wing), 2.5 + 2.7 * c, 3.0 + 4.6 * far - speed * .02), fan);
                p = float3(s * lerp(.05 + .15 * wing, .20, water), .01, lerp(lerp(.45, -.70, wing), .80, max(front, water))) + v * t; p.z += fan * (.78 - lerp(.45, -.70, wing)); float g = lerp(6, 4.9, water); p.y -= g * t * t; v.y -= 2 * g * t; p.z -= water * speed * .40 * t * t;
                float hop = step(p.y, 0); p.y = lerp(p.y, -p.y * .45, hop); v.y = lerp(v.y, -v.y * .45, hop);
                float3 dir = X * v.x + Y * v.y + Z * v.z, mid = at + X * p.x + Y * p.y + Z * p.z, look = mid - _WorldSpaceCameraPos; float d = length(look); half hot = 1 - age;
                on = step(frac(own * 3.7), much * lerp(.85, .95, water)); float wide = lerp((.0022 + min(d, 14) * .0011) * (.5 + hot), .005 + .011 * b * c + d * .0006, water) * on;
                ws = mid - dir * (q.y * lerp(min(.016, .10 / max(length(v), .01)), .010, water)) * on + normalize(cross(look, dir) + 1e-5) * q.x * wide;
                half3 c3 = lerp(half3(.95, .16, .02), lerp(half3(1.0, .42, .06), half3(1.0, .80, .46), saturate(hot * 2.4 - 1.4)), saturate(hot * 2)); tint = lerp(half4(c3, .92) * (saturate(hot * 4) * (1 - smoothstep(18, 40, d))), half4(lit * .95, 1) * .75 * saturate(hot * 3), water) * saturate(age * 14); torn = water;
            } else if (kind < 1.5) { // the light they throw on the ground and on the board
                on = (1 - water) * much; float s = lerp(.035, .12, i.color.r); /* a faint warm spot at the edge, that holds still */ float3 look = normalize(at - _WorldSpaceCameraPos), R = normalize(cross(float3(0, 1, 0), look));
                ws = i.color.r > .5 ? at + Z * .5 + (X * q.x + Z * q.y * 1.5) * s : at + (R * q.x + cross(look, R) * q.y) * s; tint = half4(half3(1.1, .46, .10) * lerp(.22, .12, i.color.r), 0) * on;
            } else if (kind < 2.5) { // a wall of water to each side: out from the nose, highest beside the knees, falling back behind
                float u = q.z, h = much * (.45 + min(speed, 30) * .055) * smoothstep(-.10, .26, u) * pow(1 - u, .7), wave = sin(u * 19 - _Time.y * 17 + q.x * 2) * .5 + sin(u * 41 - _Time.y * 29) * .3; h *= 1 + wave * .22;
                float along = 1.0 + q.y * h * 1.45 * saturate(1 - u * 1.9) - u * (1.5 + speed * .115); on = water * much; // at the nose it is thrown forward too
                p = float3(q.x * (.17 + u * (.55 + speed * .030) + q.y * h * (.85 + .1 * u) + wave * .05 * q.y), q.y * h * (1 - .30 * q.y * u) - .03, along); ws = at + X * p.x + Y * p.y + Z * p.z;
                uv.zw = float2(along * .30 + _Time.y * 2.1 + q.x * .3, q.y * h * .42 + u * .5 - _Time.y * .35); high = q.y; torn = saturate(.16 + u * .55 + q.y * .50); tint = half4(lerp(lit * half3(.34, .62, .66), lit * .92, saturate(q.y * .9 + u * .6)), .86) * saturate(on * 1.6) * lerp(.55, 1, saturate(q.y * 4)) * smoothstep(0, .10, u) * smoothstep(1, .72, u);
            } else if (kind < 3.5) { // foam that stays on the water, two arms running apart
                float u = q.z, lenn = 3 + speed * .42, w = .20 + u * 1.15; on = water * much; p = float3(q.x * (.10 + u * lenn * .16 + (q.y - .35) * w), .012, .25 - u * lenn); ws = at + X * p.x + Y * p.y + Z * p.z;
                uv.zw = ws.xz * .34; high = abs(q.y * 2 - 1); torn = saturate(.30 + u * .60 + high * .20); tint = half4(lit * .90, .9) * (saturate(on * 1.5) * .72 * smoothstep(0, .05, u) * smoothstep(1, .55, u));
            } else { // the splash
                float big = length(X * 1) * (much + .01) * 1.0, age = saturate(1 - (sunny - .01)), a = q.x * 6.2831853, jag = sin(a * 3 + 1) * .34 + sin(a * 5 + 2.3) * .22; lit = ALP_SUNLIGHT * 1.02 + ALP_SHADELIGHT * .9; float2 dirn = float2(sin(a), cos(a)); float R = big * (.40 + 1.55 * pow(age, .55));
                if (kind < 4.5) {
                    if (i.color.b < .5) { float h = big * 1.7 * sin(3.14159 * pow(age, .52)) * max(.25, .80 + jag * 1.25), fly = sin(a * 2 + 4) * .4 + sin(a * 5) * .22; float r = R * (1 + jag * .16) + q.y * h * (.62 + fly * .55 + q.y * fly * .3); /* fingers of water, no two alike */ p = float3(dirn.x * r, q.y * h - .03, dirn.y * r + age * 1.6 * big); uv.zw = float2(q.x * 4 + q.y * fly * .12, q.y * h * .26 - age * .7); high = q.y; torn = saturate(.02 + q.y * .72 + age * .50); tint = half4(lerp(lit * half3(.34, .62, .66), lit * .92, saturate(q.y + age * .5)), .88) * saturate((1 - age) * 3) * saturate(.25 + q.y * 5); }
                    else { float r = R * lerp(.35, 1.45, q.y); p = float3(dirn.x * r, .016, dirn.y * r + age * .9 * big); ws = at + X * p.x + Z * p.z; uv.zw = ws.xz * .34; high = abs(q.y * 2 - 1); torn = saturate(.22 + age * .60 + high * .25); tint = half4(lit * .9, .9) * .8 * saturate((1 - age) * 2.5) * saturate(age * 9); }
                    ws = at + X * p.x + Y * p.y + Z * p.z;
                } else {
                    float t = age * 1.34, b = i.color.g, c = i.color.b; a = i.color.r * 6.2831853; float2 dd = float2(sin(a), cos(a)); float vy = (2.2 + 4.6 * c) * sqrt(big), vo = (.9 + 3.6 * b) * big; p = float3(dd.x * (.3 * big + vo * t), max(vy * t - 4.9 * t * t, -.02), dd.y * (.3 * big + vo * t) + 1.6 * big * age);
                    float3 mid = at + X * p.x + Y * p.y + Z * p.z, look = normalize(mid - _WorldSpaceCameraPos), Rr = normalize(cross(float3(0, 1, 0), look)); float s = (.010 + .026 * b * c) * step(-.01, p.y) * saturate(age * 20); ws = mid + (Rr * q.x + cross(look, Rr) * q.y) * s; tint = half4(lit * .95, 1) * .8 * saturate((1 - age) * 4);
                }
            }
            if (on <= 0) ws = at; // folded away
            o.pos = TransformWorldToHClip(ws); o.uv = uv; half near = kind > 1.5 ? smoothstep(.25, .8, distance(ws, _WorldSpaceCameraPos)) : 1; o.tint = tint * ((1 - AlpFog(ws).a) * near); o.k = half3(kind, torn, high); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half r = saturate(1 - dot(i.uv.xy, i.uv.xy));
            if (i.k.x < .5) return i.k.y > .5 ? i.tint * saturate((1 - i.uv.x * i.uv.x - (i.uv.y * 2 - 1) * (i.uv.y * 2 - 1)) * 2) : i.tint * saturate((1 - abs(i.uv.x)) * 2.2) * (1 - i.uv.y * .8);
            if (i.k.x < 1.5) return i.tint * (r * r);
            if (i.k.x > 4.5) return i.tint * saturate(r * 2.5);
            half n = SAMPLE_TEXTURE2D(_Noise, sampler_Noise, i.uv.zw).r * .62 + SAMPLE_TEXTURE2D(_Noise, sampler_Noise, i.uv.zw * 3.7 + .31).r * .38; // big rags, small holes
            half a = smoothstep(-.02, .34, n - .10 - i.k.y * .56) * saturate((1 - i.k.z) * 1.7); // thin where it tears: the lake shows through
            return half4(i.tint.rgb * (.52 + n * .85), i.tint.a) * a;
        }
        ENDHLSL
    }
} }

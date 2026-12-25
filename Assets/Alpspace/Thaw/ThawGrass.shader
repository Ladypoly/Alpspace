// Grass and the first flowers round the eye. Every tuft has a place in a square of 24 m that is laid over the land again and again, stands on the ground the pictures tell and only grows where the snow has gone.
// vertex: metres from the tuft's foot; uv: place in the square; uv2: place in the picture of a tuft, its tile left to the shader; colour: height, 0 grass 1 flowers, own number
Shader "Alpspace/ThawGrass" {
Properties { [NoScaleOffset] _MainTex ("Tufts", 2D) = "white" {} [NoScaleOffset] _Height ("Height", 2D) = "black" {} [NoScaleOffset] _Cover ("Cover", 2D) = "white" {} [NoScaleOffset] _Light ("Light", 2D) = "gray" {} }
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="TransparentCutout" "Queue"="AlphaTest" }
    Pass {
        Cull Off
        AlphaToMask On
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "ThawKit.hlsl"
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); float4 _MainTex_TexelSize;
        struct A { float4 vertex : POSITION; float2 uv : TEXCOORD0; float2 card : TEXCOORD1; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        struct V { float4 pos : SV_POSITION; half3 col : TEXCOORD0; float2 uv : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(A i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 at = ThawAt(); float2 eye = ThawHead().xz - at.xz, cell = floor((eye - i.uv) / 24 + .5), xz = i.uv + cell * 24;
            float2 h = Hash2(cell + i.uv * 13.7); xz += (h - .5) * .5; float d = distance(xz, eye);
            half4 b = SAMPLE_TEXTURE2D_LOD(_Cover, sampler_Cover, FieldUV(xz), 0); half3 lit = ThawLightV(xz);
            float flower = step(.5, i.color.g), up = i.color.r;
            float grows = smoothstep(.46, .22, b.r) * smoothstep(.44, .58, b.g) * smoothstep(12, 8.5, d) * step(LAKE_Y + .12, Field(xz));
            float green = smoothstep(.66, .92, b.g + (h.x - .5) * .22);
            // flowers stand in drifts, thickest just below the snow's edge
            float2 q = xz * .16; float bed = sin(q.x * 1.7 + sin(q.y * 2.3) * 1.4) * sin(q.y * 1.9 + sin(q.x * 1.3) * 1.7), kind = frac(floor(xz.x / 5.1 + bed * .4) * .37 + floor(xz.y / 6.3) * .61);
            float tile = floor(i.color.b * 3.99); // four tufts; crocus lilac and white near the snow, gentian and coltsfoot further out
            if (flower > .5) { tile = green < .6 ? 4 + step(.62, kind) : kind < .4 ? 6 : kind < .75 ? 7 : 5; grows *= step(i.color.b, .34 + bed * .62) * (.85 + .3 * h.y); } else grows *= .78 + .30 * green + .5 * (h.y - .5);
            float s = sin(h.x * 6.28), c = cos(h.x * 6.28); float3 p = i.vertex.xyz * grows; p.xz = float2(p.x * c - p.z * s, p.x * s + p.z * c);
            float3 ws = float3(xz.x + p.x, Field(xz + p.xz) + p.y, xz.y + p.z) + at;
            float t = _Time.y * 1.7 + dot(xz, float2(.31, .23)); ws.xz += float2(.05, .03) * (sin(t) + .5 * sin(t * 2.7 + h.y * 6)) * up * up * (1 + _AlpWind * 3) * grows;
            half3 straw = lerp(half3(.62, .49, .27), half3(.52, .46, .20), h.y), fresh = lerp(half3(.30, .45, .10), half3(.42, .50, .13), h.y);
            half through = saturate(dot(normalize(ws - _WorldSpaceCameraPos), ALP_SUN)); through *= through;
            o.col = (flower > .5 ? 1.05 : lerp(straw, fresh, green) * 1.25) * lit * (.70 + .34 * up) * (.95 + .7 * through * up);
            o.uv = float2((fmod(tile, 4) + i.card.x) * .25, (tile < 3.5 ? .5 : 0) + i.card.y * .5);
            o.pos = TransformWorldToHClip(ws); return o;
        }
        half4 frag(V i) : SV_Target {
            UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
            half4 c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv);
            float2 dx = ddx(i.uv * _MainTex_TexelSize.zw), dy = ddy(i.uv * _MainTex_TexelSize.zw); half mip = max(0, .5 * log2(max(dot(dx, dx), dot(dy, dy))));
            c.a *= 1 + mip * .30; half a = saturate((c.a - .40) / max(fwidth(c.a), .02) + .5); clip(a - .1);
            return half4(c.rgb * i.col, a);
        }
        ENDHLSL
    }
} }

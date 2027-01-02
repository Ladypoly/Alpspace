// What goes by outside the cable car, in one mesh. UV is (phase, kind): 0 still, 1 pylon, 2 the cabin on the other wire. Vertex colour is light.
// The car travels towards its doors (-z), so all of this comes up behind that end and leaves past +z. Everything grows out of the fog ahead and is swallowed by it behind.
Shader "Alpspace/Passing" {
SubShader {
    Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+10" "DisableBatching"="True" }
    Pass {
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma multi_compile_instancing
        #include "AlpMist.hlsl"
        struct V { float4 pos : SV_POSITION; half4 col : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
        V vert(AlpIn i) {
            V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float3 p = i.vertex.xyz; float kind = i.uv.y;
            if (kind > .5 && kind < 2.5) p.z += 220 * (frac(i.uv.x + (_AlpWay - 22) * (kind > 1.5 ? 2 : 1) / 220) /* 22: a mast is then level with the car just when it is heard, TripBuild */ - .5);
            float3 ws = TransformObjectToWorld(p), d = ws - _WorldSpaceCameraPos; half l = length(d), fog = 1 - exp(-l * l * .00085); fog = lerp(fog, 1, smoothstep(45, 66, l)); fog = max(fog, smoothstep(-6, -34, p.y));
            half3 grey = i.color.rgb * 1.5; grey = lerp(dot(grey, .333), grey, .8) * half3(.92, .98, 1.05); // no hard sun in a storm
            o.col = half4(lerp(grey, AlpMist(d / max(l, .01)), fog), 1); o.pos = AlpOnlyInside(TransformWorldToHClip(ws)); return o;
        }
        half4 frag(V i) : SV_Target { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); return i.col; }
        ENDHLSL
    }
} }

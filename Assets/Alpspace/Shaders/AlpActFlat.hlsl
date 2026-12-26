// What an act lays on the snow: a shadow under something that falls, a mark where it will strike, a shock ring, a lit track that something will come down.
// Draped on the ground by tools/ActBuild.cs, drawn with the soft cards. p: -1 to 1 across and along; f: kind, how far through its life, at which part of it it strikes, how many strokes or arrows.
// Marks differ from the trigger's ring by shape, not only by colour: six strokes, and an inner ring that closes in until it strikes.
#ifndef ALP_ACT_FLAT
#define ALP_ACT_FLAT
half4 ActFlat(float2 p, half4 f, half4 col, half4 fog) {
    half r = length(p), u = f.y, a; half3 c = col.rgb;
    if (f.x < 1.5) { a = (1 - smoothstep(.30, 1, r / (.45 + .55 * u))) * (.25 + .75 * u) * col.a; return half4(half3(.015, .03, .08) * a, a * .72); }
    if (f.x < 2.5) {
        half t = saturate(u / f.z), after = 1 - smoothstep(f.z, min(f.z + .10, 1), u), in1 = lerp(.80, .05, t);
        half edge = smoothstep(.83, .88, r) * (1 - smoothstep(.95, 1, r)), stroke = smoothstep(.20, .25, abs(frac(atan2(p.x, p.y) * .159155 * 6 + u * .8) - .5)) * smoothstep(.60, .63, r) * (1 - smoothstep(.77, .80, r)), close = 1 - smoothstep(.035, .085, abs(r - in1));
        a = saturate(edge + stroke * .9 + close + (.20 + .25 * t) * step(r, .9)) * after * col.a; c = lerp(c, half3(1, .93, .70), saturate(close * .8 + edge * .35)) * (1 + .25 * t);
    } else if (f.x < 3.5) {
        half w = 1 - (1 - u) * (1 - u) * (1 - u), d = r - w; a = smoothstep(-.30, -.02, d) * (1 - smoothstep(0, .05, d)) * (1 - u) * (1 - smoothstep(.93, 1, r)) * col.a;
    } else {
        half x = abs(p.x), k = frac(p.y * f.w * .5 + x * .55 - u * 6), arrow = smoothstep(.05, .12, k) * (1 - smoothstep(.48, .55, k)) * (1 - smoothstep(.70, .78, x)), edge = smoothstep(.84, .88, x) * (1 - smoothstep(.95, 1, x)), after = 1 - smoothstep(f.z, min(f.z + .10, 1), u);
        a = saturate(arrow * .85 + edge + .12) * (1 - smoothstep(.90, 1, abs(p.y))) * after * col.a; c = lerp(c, half3(1, .93, .70), edge * .45);
    }
    return half4(lerp(c, fog.rgb, fog.a * .4) * a, a * .88);
}
#endif

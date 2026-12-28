// What an act lays on the snow: a shadow under something that falls, a mark where it will strike, a shock ring, a lit track that something will come down.
// Draped on the ground by tools/ActBuild.cs, drawn with the soft cards; the shader that includes this has _Grain (ActGrain.png: lean in rg, height in b).
// p: across -1 to 1, and along: -1 to 1, on a track metres. w: half its width in metres, sun across it, sun along it. f: kind, how far through its life, at which part of it it strikes, how many strokes.
// Nothing here has a drawn border: every edge crumbles with the lumps of the snow, and a track is a shallow groove with its walls in the sun or the shade.
// Marks differ from the trigger's ring by shape, not only by colour: six strokes, and an inner ring that closes in until it strikes.
#ifndef ALP_ACT_FLAT
#define ALP_ACT_FLAT
half4 ActFlat(float2 p, half3 w, half4 f, half4 col, half4 fog) {
    bool track = f.x > 3.5; float2 m = float2(p.x, track ? p.y / w.x : p.y) * w.x;
    half3 g = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, m * .093).rgb - .5, h = SAMPLE_TEXTURE2D(_Grain, sampler_Grain, m.yx * .37 + .41).rgb - .5; // two sizes that never meet again: no tiles
    half r = length(p), u = f.y, lump = g.b + h.b * .7, on = 1 - smoothstep(f.z, min(f.z + .12, 1), u), away = 1 - smoothstep(lerp(f.z, 1, .35), 1, u);
    half dark = 0, light = 0, glow = 0, heart = 0; half2 lean = g.rg * .8 + h.rg;
    if (f.x < 1.5) { half s = (1 - smoothstep(.30, 1, r / (.45 + .55 * u))) * (.25 + .75 * u) * col.a; return half4(half3(.015, .03, .08) * s, s * .72); }
    if (f.x < 2.5) {
        half t = saturate(u / f.z), x = r + lump * .055, bed = 1 - smoothstep(.70, .96, x), in1 = lerp(.74, .06, t), d = x - in1;
        half rim = smoothstep(.70, .84, x) * (1 - smoothstep(.84, 1, x)), turn = abs(frac(atan2(p.x, p.y) * .159155 * f.w + u * .8) - .5) * 2, stroke = smoothstep(.30, .62, turn + lump * .3) * smoothstep(.50, .62, x) * (1 - smoothstep(.66, .78, x)), close = (1 - smoothstep(0, .07, d)) * smoothstep(-.20, 0, d);
        glow = (rim * .85 + stroke * .80 + close * .95 + bed * (.10 + .26 * t * t)) * on; heart = saturate(close * .8 + rim * .25); dark = bed * (.12 + .26 * t) * away; light = dot(lean, w.yz) * bed * away * .5;
    } else if (!track) {
        half front = 1 - (1 - u) * (1 - u) * (1 - u), d = r + lump * .10 - front * .9, crest = smoothstep(-.34, -.02, d); crest *= crest * (1 - smoothstep(-.02, .08, d)); half go = (1 - u) * (1 - smoothstep(.80, 1, r));
        glow = crest * go * saturate(.75 + lump * .9); heart = .45 * crest; light = dot(lean, w.yz) * crest * go * .6;
    } else {
        half x = abs(p.x) + lump * .24, bed = 1 - smoothstep(.62, .92, x), wall = smoothstep(.46, .70, x) * (1 - smoothstep(.70, .94, x));
        half k = frac(p.y / 6.5 + abs(p.x) * .42 - _Time.y * 1.1) + lump * .16, arrow = smoothstep(.08, .34, k) * (1 - smoothstep(.40, .82, k)) * (1 - smoothstep(.42, .78, x));
        glow = (arrow * .92 + wall * .42 + bed * .10) * on; heart = arrow * .30; dark = (bed * .20 + wall * .12) * away; light = (dot(lean, w.yz) * bed * .7 - sign(p.x) * w.y * wall * .8) * away;
    }
    glow = saturate(glow * (.86 + lump * .35)); dark = saturate(dark + saturate(-light) * .45); light = saturate(light) * .30;
    half3 c = lerp(col.rgb, half3(1, .93, .70), heart * .55) * (1 + .20 * heart); half under = glow * .84, over = 1 - (1 - dark) * (1 - under);
    half3 o = lerp(c, fog.rgb, fog.a * .4) * under * 1.1 + (half3(.045, .075, .17) * dark + ACT_SUNLIGHT * light) * (1 - under) * (1 - fog.a);
    return half4(o, over) * col.a;
}
#endif

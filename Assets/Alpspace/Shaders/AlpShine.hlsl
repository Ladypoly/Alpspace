#ifndef ALP_SHINE
#define ALP_SHINE
// What the hut's surfaces mirror. gloss 0..1 comes from the sheet; from .62 up it is glaze, glass, enamel or polished metal: clearly sharper and a little stronger.
// light: how bright the place is (from the lightmap), so that a dark corner doesn't mirror a bright room.
half AlpRough(half gloss, out half polish) { polish = smoothstep(.62, .80, gloss); return (1 - gloss) * (1 - .55 * polish); }
// metal: deeper than its paint, so that copper is copper and not pink
half3 AlpMetal(half3 alb) { return alb * lerp(1, alb * 1.6, .25); }
half3 AlpShineOn(half3 alb, half metal, half gloss, half polish, half ndv, half3 room) { half g = 1 - ndv; g *= g * g * g * g * gloss * gloss; return room * lerp(lerp((.04 + .08 * polish).xxx, AlpMetal(alb), metal), half3(1, 1, 1), g); }
// Metal mirrors a dim room, so it gets it brighter, and keeps a little of its painted colour: brass and copper stay brass and copper in a dark corner.
half3 AlpBody(half3 alb, half3 light, half metal) { return alb * light * lerp(1, .30 * alb, metal); }
half3 AlpRoomFor(half3 room, half metal) { return room * (1.4 + 1.3 * metal); }
// the lamps under the ridge, too small for the cube: one warm glint that wanders over glaze, glass and metal. r is the mirrored view
half3 AlpLampOn(float3 r, float3 ws, float3 lo, float3 hi, half3 alb, half metal, half rough, half lit) {
    half a = max(rough * rough, .035), k = .5 / (a * a); float3 to = float3((lo.x + hi.x) * .5, lerp(lo.y, hi.y, .72), (lo.z + hi.z) * .5) - ws;
    return lerp((.05 + .06 * smoothstep(.45, .2, rough)).xxx, AlpMetal(alb), metal) * half3(1, .80, .56) * (min(k * .2, 26) * exp2((dot(r, normalize(to)) - 1) * k) * lit);
}
// the sun itself, on things out of doors: r is the mirrored view
half3 AlpSunOn(float3 r, half3 alb, half metal, half rough, half lit) { half a = max(rough * rough, .03), k = .5 / (a * a); return lerp(half3(.05, .05, .05), alb, metal) * half3(1, .88, .70) * (min(k * .22, 34) * exp2((saturate(dot(normalize(r), ALP_SUN)) - 1) * k) * lit); }
#endif

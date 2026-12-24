import { ButtonState, InputButton, system, world } from "@minecraft/server";
import { form } from "./forms.js";
import { DOOM } from "../config.js";
import { V, alive, benign, now, report } from "../core/util.js";
import { anim, burst, slam, sound } from "../core/fx.js";
import { note, st } from "./state.js";
import { dooms, isDoom } from "./suit.js";

const taps = new Map();
export function toggleFlight(p, on = !st(p).flying) {
  const s = st(p);
  if (on === s.flying || !isDoom(p)) return;
  if (on && s.power < 8) return note(p, "§cNot enough power to fly");
  s.flying = on;
  if (on) {
    s.lift = now(); s.pose = 0;
    p.applyKnockback({ x: 0, z: 0 }, 0.5);
    sound(p.dimension, "doom.doom.repulse", p.location, 0.5, 1.4);
    burst(p.dimension, "dust", p.location, { count: 10, size: 2 });
    p.addEffect("slow_falling", 40, { showParticles: false });
  } else {
    p.removeEffect("slow_falling");
    s.dive = p.isOnGround ? 0 : p.location.y; s.diveAt = now();
  }
}
/** Double-tap Jump. Jump is a real on-screen button on touch, so this needs no extra control. */
export function startFlight() {
  world.afterEvents.playerButtonInput.subscribe(({ player: p, button, newButtonState }) => {
    if (button !== InputButton.Jump || newButtonState !== ButtonState.Pressed || !isDoom(p)) return;
    const t = now(), d = t - (taps.get(p.id) ?? -99);
    taps.set(p.id, d <= 7 ? -99 : t);
    if (d <= 7) toggleFlight(p);
  });
  system.runInterval(() => {
    for (const p of dooms()) {
      const s = st(p);
      try {
        if (!s.flying) { if (s.dive && p.isOnGround) land(p, s); continue; }
        if (!alive(p) || p.isInWater || s.bubble || s.jam > now()) { toggleFlight(p, false); continue; }
        s.power -= DOOM.flightDrain / 20; s.spent = Math.max(s.spent, now() - 14); // slows regeneration without fully stopping it
        if (s.power <= 0) { s.power = 0; toggleFlight(p, false); note(p, "§cThrusters empty"); continue; }
        if (p.isOnGround && now() - s.lift > 12) { toggleFlight(p, false); continue; }
        steerFlight(p, s);
      } catch (x) { if (!benign(x)) report("flight", x); }
    }
  }, 1);
}
function steerFlight(p, s) {
  const m = p.inputInfo.getMovementVector(), look = p.getViewDirection(), f = V.norm({ x: look.x, y: 0, z: look.z }), r = V.right(f);
  const boost = p.isSprinting ? 1.45 : 1, sp = DOOM.flightSpeed * boost;
  // Forward follows the gaze so a phone player can climb and dive with the camera alone.
  const fwd = V.mul(look, m.y * sp), side = V.mul(r, -m.x * sp * 0.7);
  let y = fwd.y;
  if (p.inputInfo.getButtonState(InputButton.Jump) === ButtonState.Pressed) y += 0.38;
  if (p.isSneaking) y -= 0.42;
  const want = { x: fwd.x + side.x, y, z: fwd.z + side.z }, v = p.getVelocity(), hover = Math.sin(now() * 0.12) * 0.012;
  p.applyImpulse({ x: (want.x - v.x) * 0.22, y: (want.y + hover - v.y) * 0.3 + 0.078, z: (want.z - v.z) * 0.22 });
  if (now() % 38 === 0 || !s.pose) { anim(p, "player.fly", 0.2); s.pose = 1; }
  if (now() % 2 === 0) for (const k of [-0.18, 0.18]) burst(p.dimension, "trail", V.mad(V.up(p.location, 0.05), r, k), { color: form(p).col, count: 1, size: 0.8 });
  if (now() % 32 === 0) sound(p.dimension, "doom.doom.fly_loop", p.location, 0.35, 0.95 + 0.15 * boost);
}
function land(p, s) {
  const drop = s.dive - p.location.y;
  s.dive = 0;
  if (drop < 3 || now() - s.diveAt > 200) return;
  anim(p, "player.land");
  slam(p.dimension, p.location, form(p).col, Math.min(5, 1.5 + drop * 0.12));
  sound(p.dimension, "doom.doom.land", p.location, 1);
}

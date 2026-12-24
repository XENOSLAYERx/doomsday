/** @typedef {{safe:number, soft?:number, last?:number, answer:number, ready:Record<string,number>, pair?:any}} WrightState */
/** @type {Map<string, WrightState>} */
const states = new Map();
export function st(p) { let s = states.get(p.id); if (!s) states.set(p.id, (s = { safe: 0, answer: 0, ready: {} })); return s; }
export const forgetState = (id) => { states.get(id)?.pair?.end(); states.delete(id); };

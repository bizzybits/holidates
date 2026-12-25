// Explicit opt-in only. Sends synthetic viewing history and the public catalog.
import {recommend} from '../agent/recommend.mjs';
import cases from './evals.json' with {type:'json'};
import assert from 'node:assert/strict';

const key = process.env.OPENAI_API_KEY;
if (!key) throw new Error('Set OPENAI_API_KEY for paid evaluations');
const favorite = {t:'Christmas in Evergreen',y:2017,watched:true,rating:5};
for (const scenario of cases) {
  const picks = await recommend(scenario.query,[favorite],{key});
  console.log(scenario.query,picks);
  assert.equal(!picks.length,!!scenario.empty);
  assert.ok(picks.every(p=>!p.watched));
  if (scenario.from) assert.ok(picks.every(p=>p.year>=scenario.from && p.year<=scenario.to));
  if (scenario.expected) assert.ok(picks.some(p=>p.title===scenario.expected));
}

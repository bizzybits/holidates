import {test} from 'node:test';
import assert from 'node:assert/strict';
import {catalog,search} from '../agent/tools.mjs';
import {recommend} from '../agent/recommend.mjs';
import {app} from '../server.mjs';
import cases from './evals.json' with {type:'json'};

const feed = [{t:' CHRISTMAS  IN EVERGREEN ',y:2017,watched:true,rating:5,private:'private-fixture-9731'},
  {t:'New arrival',y:2025,watched:false,k:'Holiday'}];
const movies = catalog(feed);
test('merge by normalized title and year with only public fields',()=>{
  assert.equal(movies.length,200);
  assert.equal(movies.filter(m=>m.watched)[0].t,'Christmas in Evergreen');
  assert.ok(!JSON.stringify(movies).includes('private-fixture-9731'));
});
for (const example of cases) {
  test('catalog filter: '+example.query,()=>{
    const hits = search(movies,{...example,status:'unseen'});
    assert.equal(!hits.length,!!example.empty);
    assert.ok(hits.every(m=>!m.watched));
    if (example.expected) assert.ok(hits.some(m=>m.t===example.expected));
    if (example.from) assert.ok(hits.every(m=>m.y>=1990 && m.y<=1999));
  });
}

function mockModel(terms) {
  return async (url,{body})=>{
    const payload = JSON.parse(body);
    let message;
    if (payload.tools) {
      assert.equal(payload.tools.length,1);
      message = {tool_calls:[{id:'abc',type:'function',function:{name:'search_catalog',
        arguments:JSON.stringify({terms,status:'unseen',from:null,to:null})}}]};
    } else {
      assert.equal(payload.response_format.json_schema.strict,true);
      const {favorites,candidates} = JSON.parse(payload.messages.find(m=>m.role==='tool').content);
      assert.equal(favorites[0].rating,5);
      assert.ok(!body.includes('private-fixture-9731'));
      const pick = {id:candidates[0].id,reason:'Try this one.'};
      message = {content:JSON.stringify({picks:[{id:99999,reason:'Invented'},pick,pick]})};
    }
    return Response.json({choices:[{message}]});
  };
}
test('only returns distinct, eligible server titles',async()=>{
  const result = await recommend(cases[0].query,feed,{request:mockModel(['reindeer'])});
  assert.deepEqual(result,[{title:'The Santa Clause',year:1994,watched:false,reason:'Try this one.'}]);
});

async function host(t,options) {
  let reads = 0;
  const server = app(async()=>{reads++;return feed},options);
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  t.after(()=>server.close());
  const base = 'http://127.0.0.1:'+server.address().port;
  return {base,reads:()=>reads,post:(query,type='application/json')=>fetch(base+'/api/recommendations',{
    method:'POST',headers:{'content-type':type},body:JSON.stringify({query})
  })};
}
test('validation, cache sharing, hourly cap',async t=>{
  const {post,base,reads} = await host(t,{key:'test',request:mockModel(['reindeer'])});
  await fetch(base+'/api/movies');
  assert.equal((await post(' ')).status,400);
  assert.equal((await post('a'.repeat(2050))).status,413);
  assert.equal((await post('a','text/plain')).status,415);
  for(let i=0;i<20;i++) assert.equal((await post('reindeer')).status,200);
  assert.equal((await post('again')).status,429);
  assert.equal(reads(),1);
});
test('missing key and upstream errors fail privately',async t=>{
  for(const key of ['', 'test']){
    const {post} = await host(t,{key,request:()=>{throw Error('private-fixture-9731')}});
    const response = await post('hi');
    assert.equal(response.status,503);
    assert.equal(await response.text(),'');
  }
});

test('favorite requests survive a planner searching for literal favorite keywords',async()=>{
  const picks = await recommend('Based on our favorites',feed,{request:mockModel(['favorites'])});
  assert.equal(picks.length,1);
  assert.equal(picks[0].watched,false);
});

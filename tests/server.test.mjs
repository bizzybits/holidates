import test from 'node:test';
import assert from 'node:assert/strict';
import {app, readMovies} from '../server.mjs';

const config = {AIRTABLE_BASE:'app00000000000000', AIRTABLE_TABLE:'tbl00000000000000', AIRTABLE_TOKEN:'fixture'};
test('only movie data is public, matched rows are ignored, unwatched scores stay hidden', async () => {
  const fields = {Title:'Example', Year:2021, 'Rating ★':5, 'Rated By':'Private', Note:'Private'};
  const records = await readMovies(config, async url => {
    const second = new URL(url).searchParams.has('offset');
    const rows = second ? [{...fields,Year:2022,'Watched ✓':true}] :
      [{...fields, 'Matched movie ID':'old'}, fields, {...fields,Title:' EXAMPLE ', 'Watched ✓':true}];
    return Response.json({records:rows.map(fields=>({fields})),offset:second ? undefined : 'next'});
  });
  assert.deepEqual(records, [
    {t:'Example',y:2021,k:'',watched:false,rating:0},
    {t:'Example',y:2022,k:'',watched:true,rating:5}
  ]);
  await assert.rejects(readMovies(config, async()=>new Response('',{status:403})));
});
test('read-only routes, shared cache, no access to server files', async t => {
  let requests = 0;
  const server = app(async () => {requests++; return [];});
  await new Promise(resolve => server.listen(0,'127.0.0.1',resolve));
  t.after(()=>server.close());
  const get = (path,method='GET') => fetch('http://127.0.0.1:'+server.address().port+path,{method});
  assert.equal((await get('/')).status,200);
  assert.equal((await get('/server.mjs')).status,404);
  assert.equal((await get('/api/movies','POST')).status,405);
  for(let i=0;i<2;i++) assert.deepEqual(await (await get('/api/movies')).json(),[]);
  assert.equal(requests,1);
});

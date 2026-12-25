import starter from './catalog.json' with {type:'json'};

const key = m => JSON.stringify([m.t.trim().toLowerCase().replace(/\s+/g,' '),m.y]);

// Only the public catalog and the feed's existing display fields are eligible.
export function catalog(records) {
  const movies = new Map(starter.map(m => [key(m), {...m,watched:false,rating:0}]));
  for (const {t,y,k,watched,rating} of records) {
    const id = key({t,y});
    const movie = movies.get(id) ?? {t,y,k,n:''};
    movies.set(id,{...movie, watched:!!watched, rating:watched ? rating || 0 : 0});
  }
  return [...movies.values()].map((movie,id) => ({...movie,id}));
}

export const searchTool = {
  type:'function', function:{
    name:'search_catalog', strict:true,
    description:'Find candidates. Use unseen by default. Use either for explicit rewatches or watched for watched-only. Use null years unless specified. Terms are alternative plot or title keywords, empty for broad requests.',
    parameters:{type:'object',additionalProperties:false,
      properties:{
        status:{type:'string',enum:['unseen','watched','either']},
        from:{type:['integer','null']}, to:{type:['integer','null']},
        terms:{type:'array',items:{type:'string'}}
      },required:['status','from','to','terms']}
  }
};

export function search(movies,{status,from,to,terms}) {
  const normalize = s => s.toLowerCase().replaceAll('-',' ');
  const keywords = terms.slice(0,10).map(normalize).filter(Boolean);
  return movies.filter(m =>
    (status === 'either' || m.watched === (status === 'watched')) &&
    (from == null || m.y >= from) && (to == null || m.y <= to) &&
    (!keywords.length || keywords.some(term => normalize([m.t,m.k,m.n,m.tags].join(' ')).includes(term)))
  );
}

// The files published by the Quarto site are also the source for every local pivot.
const el = id => document.getElementById(id);
const slug = type => type.replace(/^exercise-world-/, '');
const palette = ['#047a71','#3864be','#a95526','#8356b6','#ae3961','#25859e','#69802a','#b77615'];
const records = new Map(), links = [], atlasLinks = [];
const collections = new Map();
let graph, selected;

async function read(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(url + ' returned ' + response.status);
  return response.json();
}

function addNode(id, type, fields) {
  const group = collections.get(type);
  if (records.has(id)) throw new Error('Duplicate UUID ' + id);
  records.set(id, {id, data: {uuid:id, collection:group.name, galaxy:type, ...fields}});
  group.count++;
}

function addLink(from, role, to, atlas = false) {
  // A pair of records can have several distinct relationships, even in one direction.
  const layer = atlas ? 'Atlas' : 'Galaxy';
  const id = [layer, from, role, to].join(':');
  (atlas ? atlasLinks : links).push({id, from, to, data:{label:role, layer}});
}

async function load() {
  const index = await read('pivotick-index.json');
  const sources = Object.entries(index.collections);
  const files = await Promise.all(sources.map(([,source]) => read(source.url)));
  files.forEach(({type, values}, i) => {
    const [key, source] = sources[i];
    if (type !== key) throw new Error('Unexpected collection at ' + source.url);
    collections.set(type, {...source, count:0, color:palette[i % palette.length]});
    for (const {uuid, value, meta, description, related = []} of values) {
      addNode(uuid, type, {label:value, description, kind:meta['entity-type']?.[0] || type, meta});
      for (const link of related) addLink(uuid, link.type, link['dest-uuid']);
      for (const dest of meta['geographic-feature-id'] || []) {
        if (uuid !== dest) addLink(uuid, 'geographic-feature-id', dest, true);
      }
    }
  });
  if (links.length !== index.relationships || records.size !== index.records) {
    throw new Error('Collection totals differ from the index. Reload after the site finishes updating.');
  }
  const {features} = await read('../geography/nacre.geojson');
  collections.set('atlas', {name:'Atlas only', count:0, color:'#56647e'});
  for (const {id, properties, geometry} of features) {
    if (!records.has(id)) addNode(id, 'atlas', {label:properties.name, kind:properties.kind});
    records.get(id).data.atlas = {properties, geometry};
    for (const [field, value] of Object.entries(properties)) {
      // Short printed codes (e.g. route_id) are labels, not UUID references.
      if (!/_ids?$/.test(field)) continue;
      for (const target of [value].flat()) {
        if (/^[0-9a-f-]{36}$/.test(target)) addLink(id, field, target, true);
      }
    }
  }
  const seen = new Set();
  for (const edge of [...links, ...atlasLinks]) {
    if (seen.has(edge.id) || !records.has(edge.from) || !records.has(edge.to)) {
      throw new Error('Invalid relationship ' + edge.id);
    }
    seen.add(edge.id);
  }
}

function allEdges() {
  return el('geo').checked ? links.concat(atlasLinks) : links;
}

function fragment(ids, edges) {
  for (const {from,to} of edges) {
    ids.add(from);
    ids.add(to);
  }
  return structuredClone({nodes:Array.from(ids, id => records.get(id)), edges});
}

function scopeData() {
  const ids = new Set();
  for (const {id,data} of records.values()) {
    if (data.galaxy === 'atlas' && !el('geo').checked) continue;
    if (!selected.size || selected.has(data.galaxy)) ids.add(id);
  }
  const scope = el('scope').value;
  const edges = allEdges().filter(({from,to}) => {
    const a = ids.has(from), b = ids.has(to);
    if (scope === 'inside') return a && b;
    if (scope === 'in') return !a && b;
    if (scope === 'out') return a && !b;
    return a || b;
  });
  return fragment(ids, edges);
}

// Offer only links that are missing, including parallel links to an existing neighbour.
function pivot(direction, label) {
  function candidates(origin) {
    const ids = new Set(origin.map(node => node.id));
    const present = new Set(graph.getMutableEdges().map(edge => edge.id));
    return allEdges().filter(edge => ids.has(edge[direction]) && !present.has(edge.id));
  }
  return {
    id:'nacre-' + direction, label, autoIngest:false,
    summarize:async origin => ({total:candidates(origin).length}),
    fetch:async origin => fragment(new Set(), candidates(origin))
  };
}

function options() {
  const styles = Object.fromEntries([...collections.values()].map(c => [c.name, {color:c.color}]));
  const facet = (key, label) => ({
    key, label, type:'multiselect',
    options:g => [...new Set(g.getMutableNodes().map(n => n.getData()[key]).filter(Boolean))]
      .sort().map(value => ({value, label:value}))
  });
  return {
    isDirected:true,
    pivots:[pivot('from','Follow outgoing links'), pivot('to','Follow incoming links')],
    simulation:{fitViewOnExpandCollapse:true},
    render:{
      nodeTypeAccessor:n => n.getData().collection, nodeStyleMap:styles,
      edgeTypeAccessor:e => e.getData().layer,
      edgeStyleMap:{Atlas:{dashed:true, animateDash:false, strokeColor:'#bd8035'}},
      groupStyle:() => ({textMaxWidth:190, textTruncate:true}),
      defaultNodeStyle:{text:n => n.getData().label, textVerticalShift:-1, textMaxWidth:145},
      minLabelFontSize:9, defaultLabelStyle:{fontSize:7},
      defaultEdgeStyle:{markerEnd:'arrow', strokeWidth:1.5, strokeColor:'#7b9fbb'}
    },
    UI:{
      mode:'full', legend:{key:'collection', title:'Collections', collapsed:selected.size > 0 || matchMedia('(max-width: 760px)').matches},
      filter:{
        facets:[facet('collection','Collection'), facet('kind','Record type'), {key:'uuid',label:'UUID',type:'text',matchMode:'partial'}],
        edgeFacets:[{key:'label',label:'Relationship'}, {key:'layer',label:'Source'}]
      },
      simplify:{
        rules:[
          {kind:'custom', id:'collection', label:selected.size ? 'By record type' : 'By collection',
           enabled:el('fold').checked,
           description:'Group selected records by type and their neighbours by collection.',
           partition:view => new Map(view.nodes.filter(n => n.getData().galaxy).map(n => {
             const {galaxy,collection,kind} = n.getData();
             return [n.id, selected.has(galaxy) ? collection + ' / ' + kind : collection];
           })),
           title:name => {
             const [collection,kind] = name.split(' / ');
             if (!kind) return collection;
             const text = kind.replaceAll('-', ' ');
             return selected.size === 1 ? text[0].toUpperCase() + text.slice(1) : collection + ' · ' + text;
           }},
          {kind:'neighbours',minSize:3,enabled:false}, {kind:'chains',minSize:3,enabled:false},
          {kind:'degree',minDegree:2,enabled:false}, {kind:'kcore',k:2,enabled:false},
          {kind:'communities',level:4,enabled:false}
        ]
      }
    }
  };
}

function updateStats() {
  const {total,groups} = graph.simplify.summary();
  const edges = graph.getMutableVisibleEdges().length;
  el('totals').textContent = total.toLocaleString() + ' records  ·  ' + edges.toLocaleString() +
    ' relationships  ·  ' + groups + ' groups';
  el('fold').checked = graph.simplify.getRules().find(r => r.id === 'collection').enabled;
}

function draw() {
  const keys = [...selected];
  const params = new URLSearchParams();
  for (const key of keys) params.append('extension', slug(key));
  const all = !keys.length;
  if (all) el('scope').value = 'links';
  el('scope').disabled = all;
  if (el('scope').value !== 'links') params.set('scope', el('scope').value);
  if (el('geo').checked) params.set('atlas','1');
  history.replaceState(null, '', location.pathname + (params.size ? '?' + params : ''));
  const name = all ? 'All collections' : keys.map(k => collections.get(k).name).join(' + ');
  el('choose').querySelector('span').textContent = name;
  el('choose').title = name;
  el('explorer').href = keys.length === 1 && collections.get(keys[0]).url?.startsWith('../extensions/')
    ? 'explorer.html?extension=' + slug(keys[0]) : 'explorer.html';
  el('geo').disabled = selected.has('atlas');
  el('fold-label').textContent = all ? 'Group by collection' : 'Group by type';
  graph?.destroy();
  el('graph').replaceChildren();
  graph = new Pivotick(el('graph'), scopeData(), options());
  graph.onVisibleChange(updateStats);
  // Edge layers can change without running a layout or updating the visible node set.
  graph.queryEngine.on('filterChange',updateStats);
  updateStats();
}

function chooser() {
  const boxes = [];
  const checked = () => boxes.filter(box => box.checked).map(box => box.value);
  const update = () => {
    const n = checked().length;
    el('apply').textContent = !n ? 'Show all' : n === 1 ? 'Show collection' : 'Show ' + n + ' collections';
  };
  for (const [key,source] of [...collections].sort((a,b) => a[1].name.localeCompare(b[1].name))) {
    const row = document.createElement('label');
    const box = document.createElement('input');
    const count = document.createElement('small');
    box.type = 'checkbox';
    box.value = key;
    box.onchange = update;
    count.textContent = source.count;
    row.append(box,source.name,count);
    el('choices').append(row);
    boxes.push(box);
  }
  el('find').oninput = () => {
    for (const box of boxes) box.parentElement.hidden = !collections.get(box.value).name
      .toLowerCase().includes(el('find').value.trim().toLowerCase());
  };
  el('choose').onclick = () => {
    for (const box of boxes) box.checked = selected.has(box.value);
    el('find').value = '';
    el('find').oninput();
    update();
    el('pick').showModal();
  };
  el('clear').onclick = () => {
    for (const box of boxes) box.checked = false;
    update();
  };
  el('apply').onclick = () => {
    selected = new Set(checked());
    if (selected.has('atlas')) el('geo').checked = true;
    if (!selected.size) el('fold').checked = true;
    el('pick').close();
    draw();
  };
}

async function start() {
  await load();
  const params = new URLSearchParams(location.search);
  selected = new Set([...collections.keys()].filter(k => params.getAll('extension').includes(slug(k))));
  el('geo').checked = params.has('atlas') || selected.has('atlas');
  if (['inside','in','out'].includes(params.get('scope'))) el('scope').value = params.get('scope');
  el('fold').checked = el('scope').value !== 'inside';
  chooser();
  draw();
  el('controls').disabled = false;
  el('geo').onchange = draw;
  el('scope').onchange = () => {
    el('fold').checked = el('scope').value !== 'inside';
    draw();
  };
  el('fold').onchange = () => graph.simplify.setRuleEnabled('collection',el('fold').checked);
  el('reset').onclick = () => {
    el('scope').value = 'links';
    el('fold').checked = true;
    draw();
  };
  el('download').onclick = () => {
    el('selection').textContent = el('choose').title + ' · ' + el('totals').textContent;
    el('formats').querySelector('output').textContent = '';
    el('save').showModal();
  };
}

el('help').onclick = () => el('guide').showModal();
for (const b of document.querySelectorAll('[data-close]')) b.onclick = () => b.closest('dialog').close();
start().catch(error => {
  el('totals').textContent = 'Could not load Nacre';
  el('graph').textContent = error.message + ' · Reload to retry.';
  console.error(error);
});

// Export the live graph after filters and edits, never the temporary group nodes.
function snapshot() {
  const nodes = graph.getMutableVisibleNodes().map(n => ({id:n.id, data:n.getData(), x:n.x, y:n.y}));
  const ids = new Set(nodes.map(n => n.id));
  const edges = graph.getMutableVisibleEdges().filter(e => ids.has(e.from.id) && ids.has(e.to.id))
    .map(e => ({id:e.id, from:e.from.id, to:e.to.id, data:e.getData()}));
  const edgeIds = new Set(edges.map(e => e.id));
  const notes = graph.noteManager.getVisibleNotes().map(n => n.toJSON()).filter(({attachedElement:a}) =>
    !a || (a.type === 'node' ? ids : edgeIds).has(a.id));
  return {
    collections:[...new Set(nodes.map(n => n.data.galaxy).filter(Boolean))].sort(),
    scope:location.search, nodes, edges, notes
  };
}

function graphML({nodes, edges}) {
  const ns = 'http://graphml.graphdrawing.org/xmlns';
  const doc = document.implementation.createDocument(ns,'graphml');
  function add(parent, tag, attrs, value) {
    const child = doc.createElementNS(ns,tag);
    for (const [k,v] of Object.entries(attrs)) child.setAttribute(k,v);
    if (value !== undefined) child.textContent = value;
    parent.append(child);
    return child;
  }
  for (const [name,scope] of Object.entries({uuid:'node',label:'node',collection:'node',kind:'node',
    description:'node',relationship:'edge',layer:'edge',properties:'all'})) {
    add(doc.documentElement,'key',{id:name,for:scope,'attr.name':name,'attr.type':'string'});
  }
  const network = add(doc.documentElement,'graph',{edgedefault:'directed'});
  const ids = new Map();
  nodes.forEach(({id,data},i) => {
    ids.set(id,'n'+i);
    const node = add(network,'node',{id:ids.get(id)});
    add(node,'data',{key:'uuid'},id);
    for (const key of ['label','collection','kind','description']) {
      if (data[key]) add(node,'data',{key},data[key]);
    }
    add(node,'data',{key:'properties'},JSON.stringify(data));
  });
  edges.forEach(({from,to,data},i) => {
    const edge = add(network,'edge',{id:'e'+i,source:ids.get(from),target:ids.get(to)});
    add(edge,'data',{key:'relationship'},data.label);
    if (data.layer) add(edge,'data',{key:'layer'},data.layer);
    add(edge,'data',{key:'properties'},JSON.stringify(data));
  });
  return new XMLSerializer().serializeToString(doc);
}

el('formats').onsubmit = async event => {
  event.preventDefault();
  const form = event.target;
  const format = form.elements.format.value;
  const filename = 'nacre-' + ([...selected].map(slug).join('-').slice(0,120) || 'world');
  const submit = form.querySelector('.primary');
  submit.disabled = true;
  try {
    if (format === 'json' || format === 'graphml') {
      const current = snapshot();
      const blob = format === 'json'
        ? new Blob([JSON.stringify(current,null,2)], {type:'application/json'})
        : new Blob([graphML(current)], {type:'application/graphml+xml'});
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = filename + '.' + format;
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href),1000);
    } else {
      const area = form.elements.area.checked ? 'viewport' : 'graph';
      const saved = await graph.exporter.download({format, area, filename, scale:format === 'svg' ? 1 : 2});
      if (!saved) throw new Error('The browser could not save this image.');
    }
    el('save').close();
  } catch (error) {
    form.querySelector('output').textContent = error.message;
  } finally {
    submit.disabled = false;
  }
};

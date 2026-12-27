import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {prepareRest,prepareBody} from '../examples/javascript/prepare-rest.mjs';
const {services}=JSON.parse(readFileSync(new URL('../catalog.json',import.meta.url),'utf8'));
for(const name of ['gap-reference','gap-net','quote-watch','budget-plan','budget-audit']){
  const row=services.find(s=>s.id===name);
  test(name+' preflight checks plain JSON without substituting sample values',()=>{
    assert.deepEqual(prepareBody(name,{}).missing,Object.keys(row.exampleBody));
    assert.equal(prepareBody(name,row.exampleBody).url,row.endpoint);
    for(const k of Object.keys(row.exampleBody)){
      for(const bad of [null,'  '])assert.deepEqual(prepareBody(name,{...row.exampleBody,[k]:bad}).missing,[k]);
    }
    assert.equal(prepareBody(name,{...row.exampleBody,headers:{}}).error,'check_argument_keys');
  });
  const wrap=args=>({jsonrpc:'2.0',method:'tools/call',id:1,params:{name,arguments:args}});
  test(name+' preserves input and pins route',()=>{
    const args=structuredClone(row.exampleBody);
    const key=Object.keys(args)[0];
    args[key]={custom:1};
    assert.deepEqual(prepareRest(wrap(args)),{url:row.endpoint,method:'POST',body:args,autoRetry:false});
    delete args[key];
    assert.deepEqual(prepareRest(wrap(args)).missing,[key]);
  });
  test(name+' stops on unexpected envelopes without echoing input',()=>{
    for(const x of [null,wrap([]),wrap({...row.exampleBody,signature:'dummy'}),
      {...wrap(row.exampleBody),method:'tools/list'},{...wrap(row.exampleBody),headers:{}},
      wrap({}),wrap(null),wrap({params:{}}),wrap({jsonrpc:'2.0'}),
      {...wrap(row.exampleBody),params:{name:'describe_service',arguments:{}}}]){
      const r=prepareRest(x);
      assert.ok(r.error && !r.url && !r.body && r.autoRetry===false);
    }
  });
}

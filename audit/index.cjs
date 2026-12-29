/* Run in a distribution with Node.js. --compare additionally reads the local Git tag. */
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const {execFileSync} = require('node:child_process');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname,'..');
const read = f => fs.readFileSync(path.resolve(root,f),'utf8');
function collect(readSource) {
  const src = readSource("docs/examples.js")+"\n"+readSource("docs/lookup.js").split('const get=')[0];
  const matches = vm.runInNewContext(src+"\nmatches");
  const keys = [], short = [], files = new Set();
  for(const s of 'TCODI') {
    for(let i=1; i<=500; i++){
      const rows = matches(s,BigInt(i));
      const labels = rows.map(r=>r.label);
      const complete = labels.some(l=>['有限证书','完整实例'].includes(l));
      if(complete)short.push(s+i);
      if(i<=120 && (complete || labels.some(l=>['直接构造','对称构造','证明稿'].includes(l))))keys.push(s+i);
      for(const row of rows){
        files.add(row.path);
        if(row.data)files.add(row.data);
      }
    }
  }
  return {keys,short,files};
}

const table = read('份数表.csv').trim().split(/\r?\n/).slice(1).map(r=>r.split(','));
assert.equal(table.length,600);
for(const [i, row] of table.entries()){
  assert.equal(row.length,8);
  assert.equal(row[0],'TCODI'[Math.floor(i/120)]+String(1+i%120));
  assert(fs.statSync(path.join(root,row[7])).isFile());
}
const now = collect(read);
const index = vm.runInNewContext(read("docs/examples.js")+"\nexamples");
assert.equal(Object.values(index).flat().length,98);
for(const key of ["T16","T48","O32","O96"]){
  const row = index[key].find(r=>r.data==="certificates/4454aa/"+key+".json");
  assert(row && !row.proper && row.topology===0 && row.kind.includes("4454aa"));
}
assert.deepEqual(now.keys,table.filter(r=>r[5]).map(r=>r[0]));
assert.equal(now.keys.length,302);
assert.equal(now.short.length,48);
const catalog = Array.from(read('CATALOG.md').matchAll(/^\| (正四面体|正八面体|正二十面体) \| (\d+) \|/gm),
                           m=>(m[1]==='正四面体'?'T':m[1]==='正八面体'?'O':'I')+m[2]);
assert.deepEqual(now.short,catalog);
assert.equal(table.filter(r=>r[3]==='基准已覆盖').length,170);
assert.equal(table.filter(r=>r[3]==='有构造稿').length,132);
const open = read('问题清单.md').split('\n');
for(const s of 'TCODI'){
  const missing = table.filter(r=>r[0][0]===s && Number(r[2])<=30 && !r[5]).map(r=>r[2]);
  assert.ok(open.includes('| '+s+' | '+(missing.join('、')||'无')+' |'));
}
console.log("PASS catalog keys, baseline 170, additional 132, open lists through 30");
for(const file of now.files) assert(fs.statSync(path.join(root,file)).isFile());
console.log("PASS 600 ordered rows, 302 entries, 48 explicit cases, 98 records including 4 by 4454aa,",now.files.size,"linked files for 1..500");
if(process.argv.includes('--compare')){
  const old = collect(f=>execFileSync('git',['show','v0.2.0:'+f],{cwd:root,encoding:'utf8'}));
  assert.equal(old.keys.length,296);
  assert.equal(old.short.length,43);
  assert(old.keys.every(k=>now.keys.includes(k)) && old.short.every(k=>now.short.includes(k)));
  const extra = now.keys.filter(k=>!old.keys.includes(k));
  assert.deepEqual(extra,'D14 D28 D100 I28 I50 I100'.split(' '));
  assert.deepEqual(now.short.filter(k=>!old.short.includes(k)),['T8','T24','T28','I14','I28']);
  console.log('PASS v0.2.0 to v0.3.0: 296 to 302, 43 to 48. Additions:',extra.join(' '));
}

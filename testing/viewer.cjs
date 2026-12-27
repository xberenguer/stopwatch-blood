const fs=require("node:fs"),vm=require('node:vm'),assert=require("node:assert/strict");
class El{
 constructor(tag){this.tag=tag;this.children=[];this.style={setProperty(){}};this.dataset={};this.classList={toggle(){},add(){},remove(){}};this.offsetTop=0;this.clientWidth=800;this.clientHeight=470;}
 set id(v){D[v]=this}
 get firstChild(){return this.children[0]}
 get childElementCount(){return this.children.length}
 append(...els){this.children.push(...els)}
 prepend(...els){this.children.unshift(...els)}
 replaceChildren(){this.children=[]}
 setAttribute(){}
 getContext(){return {clearRect(){},fillRect(){}}}
}
const html=fs.readFileSync(require('node:path').join(__dirname,'../docs/firmware-explorer.html'),'utf8');
const D=Object.fromEntries([...html.slice(0,html.indexOf('id="payload"')).matchAll(/id="(.*?)"/g)].map(m=>[m[1],new El('div')]));
D.payload=new El();D.payload.textContent=html.split('id="payload">')[1].split('</script>')[0];
const globals={document:{getElementById:k=>D[k],createElement:k=>new El(k),createDocumentFragment:()=>new El('frag')},devicePixelRatio:1,window:{addEventListener(){}},atob,console,assert};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0]+`
assert.equal(at,4573);assert.equal(info(at).line,12);
assert.equal($('word').textContent,'l32i.n a2, a2, 60');
$('prev').onclick();assert.equal(at,4572);$('next').onclick();assert.equal(at,4573);
assert.equal(bCells.length,11424);assert.equal(aCells.length,11424);assert.equal(hexRows.length,714);
for(let i=0;i<data.length;i++)assert.equal(parseInt(bCells[i].textContent,16),data[i]);
$('map').clientWidth=3;
for(let i=0;i<rs.length;i++){
 const r=rs[i];
 go(r.off,false);assert.equal($('word').textContent,r.name);assert.equal($('path').textContent,sourceName(r.src)+' · line '+r.line+' ↗');
 assert.equal($('text').textContent,files[r.src][r.line-1].trim());
 assert.equal($('detail').children.length,r.n);
}
tab('source');for(let f of Object.keys(files)){
 go(first[f],true);assert.equal(openFile,f);assert.equal($('source').children.length,files[f].length)
}
assert.equal(at,first[openFile]);tab('hex');go(4567,true);$('jumps').firstChild.onclick();assert.equal(at,1004);
$('addr').value='2c9f';$('find').onsubmit({preventDefault(){}});assert.equal(at,11423);
$('addr').value='2ca0';$('find').onsubmit({preventDefault(){}});assert($('err').textContent.length>0);
console.log('Checked all 4,623 inspector entries, each source file, byte cells, jumps, range and keyboard controls.');
`,globals);

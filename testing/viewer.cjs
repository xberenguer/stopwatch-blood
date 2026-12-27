const fs=require("node:fs"),vm=require('node:vm'),assert=require("node:assert/strict");
class Classes extends Set {
 toggle(name,enabled){if(enabled)this.add(name);else this.delete(name)}
 remove(name){this.delete(name)}
 contains(name){return this.has(name)}
}
class El{
 constructor(tag){this.tag=tag;this.children=[];this.style={setProperty(){}};this.dataset={};this.classList=new Classes();this.offsetTop=0;this.clientWidth=800;this.clientHeight=470;}
 focus(){globals.document.activeElement=this}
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
// Check the shipped focus target separately from the simulated DOM below.
assert.match(html,/<div id="scroll"[^>]* tabindex="0"/,'The hex grid must be keyboard focusable');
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
// Route each event to the focused element and exercise the real viewer handler.
// Browser tab order and scrolling need separate UI testing.
const gridBox=$('scroll');
assert.equal(typeof gridBox.onkeydown,'function','Missing hex grid key handler');
function press(key,expected,consumed=true){
 const target=document.activeElement,previous=at;
 const event={key,target,currentTarget:target,defaultPrevented:false,
              preventDefault(){this.defaultPrevented=true}};
 target.onkeydown?.(event);
 assert.equal(document.activeElement,target,key+' changed focus');
 assert.equal(event.defaultPrevented,consumed,key+' default handling');
 assert.equal(at,expected,key+' selection');
 const offset='0x'+expected.toString(16).toUpperCase().padStart(4,'0');
 assert.equal($('addr').value,offset);
 assert.equal($('pos').textContent,offset);
 // The inspector arrows skip entire records. Byte keys still move inside one.
 const record=info(expected);
 assert.equal($('prev').disabled,record.off===0);
 assert.equal($('next').disabled,record.off+record.n===data.length);
 assert.equal($('word').textContent,record.name);
 for(const cells of [bCells,aCells]){
   assert(cells[expected].classList.contains('selected'));
   if(previous!==expected)assert(!cells[previous].classList.contains('selected'));
 }
}
$('addr').focus();press('ArrowLeft',0x11dd,false);
gridBox.focus();press('Tab',0x11dd,false);
press('ArrowRight',0x11de);press('ArrowLeft',0x11dd);
press('ArrowDown',0x11ed);press('ArrowUp',0x11dd);
press('Home',0);press('ArrowLeft',0);press('ArrowUp',0);
press('ArrowDown',16);press('ArrowLeft',15);press('ArrowRight',16);
press('End',0x2c9f);press('ArrowRight',0x2c9f);press('ArrowDown',0x2c9f);
press('ArrowUp',0x2c8f);press('ArrowDown',0x2c9f);
$('srcBtn').onclick();gridBox.focus();
press('ArrowLeft',0x2c9f,false);press('Home',0x2c9f,false);
$('hexBtn').onclick();gridBox.focus();press('ArrowLeft',0x2c9e);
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
console.log('Checked all 4,623 inspector entries, each source file, byte cells, jumps, range and hex keyboard handling in a simulated DOM.');
`,globals);

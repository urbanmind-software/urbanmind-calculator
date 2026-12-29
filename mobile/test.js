const fs=require('node:fs');
const vm=require('node:vm');
const assert=require('node:assert/strict');
const src=fs.readFileSync(__dirname+'/index.html','utf8').split('<script>')[1].split('</script>')[0];
const moduleShim={exports:{}};
vm.runInNewContext(src,{module:moduleShim});
const m=moduleShim.exports;
for(const [e,v] of [["2+3*4",14],["sin(30)+sqrt(144)",12.5],["2^3^2",512],["-2^2",-4],["200/10%",2000],["fact(5)",120],["log(1000)",3],["ln(e)",1],["1e-5",.00001]])assert.ok(Math.abs(m.evaluate(e)-v)<1e-10,e);
for(const e of ["1/0","sqrt(-1)","tan(90)","alert(1)","fact(171)","(2","2foo"])assert.throws(()=>m.evaluate(e));
assert.equal(m.describe([1,2,3,4,5])["Variância amostral"],2.5);
assert.equal(m.model([1,2,3],[3,5,7])["Inclinação (b)"],2);
assert.equal(JSON.stringify(m.csvRows('x;y\n"a;b";4',';')),JSON.stringify([['x','y'],['a;b','4']]));
assert.equal(JSON.stringify(m.values("1,5;2,5",true)),JSON.stringify([1.5,2.5]));
console.log("Mobile tests passed.");

// Drive the keypad with minimal DOM stand-ins, including the result state.
const elements = {};
const buttons = [];
element("keys").replaceChildren = () => {buttons.length = 0};
element("keys").append = b => buttons.push(b);
function element(id) {
  return elements[id] ??= {value:"",style:{},append(){},replaceChildren(){},addEventListener(){}};
}
const context = {
  document:{getElementById:element,createElement:()=>({style:{}}),querySelectorAll:()=>[]},
  window:{addEventListener(){}},
  run(keys){for(const k of keys) buttons.find(b=>b.textContent===k).onclick()}
};
vm.runInNewContext(src,context);
for (const [keys, expected] of [
  [["2","−","5","=","x²","="],"9"],
  [["2","−","5","=","xʸ","2","="],"9"],
  [["00","5","+","2","="],"7"],
  [["1",".","5","+","2","="],"3.5"]
]) {
  context.run(["AC",...keys]);
  assert.equal(element("answer").textContent,expected);
}
element("expr").value="1,5+2";
context.run(["="]);
assert.equal(element("answer").textContent,"3.5");
console.log("Keypad tests passed.");

function switchMode(mode) {
  element("keypadMode").value = mode;
  element("keypadMode").onchange();
}
context.run(["AC","MC","5","M+","AC","2","+"]);
switchMode("standard");
assert.equal(buttons.length,24);
assert.ok(!buttons.some(b=>b.textContent==="sin"));
assert.equal(element("expr").value,"2+");
context.run(["MR","="]);
assert.equal(element("answer").textContent,"7");
switchMode("scientific");
assert.ok(buttons.some(b=>b.textContent==="sin"));
context.run(["x²","="]);
assert.equal(element("answer").textContent,"49");
context.run(["DEG"]);
switchMode("standard");
switchMode("scientific");
assert.ok(buttons.some(b=>b.textContent==="RAD"));
console.log("Mode switching tests passed.");

for(const mode of [0,1]){
  for(const months of [1,12,360,600]){
    for(const rate of [0,1,"2,75"]){
      const rows=m.finance(mode,"10000,01",rate,months).slice(5);
      assert.equal(rows.length,months);
      assert.equal(rows[months-1][4],"0,00");
      assert.equal(rows.reduce((s,row)=>s+Number(row[3].replace(",","")),0),1000001);
    }
  }
}
assert.equal(m.finance(0,10000,1,12)[0][1],"888,49");
assert.equal(m.finance(1,10000,1,12)[0][1],"933,33");
assert.equal(m.finance(5,10000,1,12,100)[2][1],"12536,50");
assert.equal(m.finance(5,100,0,12,10)[2][1],"220,00");
assert.throws(()=>m.finance(0,100,1,0));
assert.throws(()=>m.finance(9,100,110,0));
console.log("Finance tests passed.");

context.document.createElement=()=>({append(child){this.firstChild??=child}});
let copied="";
context.window.UrbanMindNative={copy:t=>{copied=t}};
for(const [id,v] of Object.entries({finMode:"1",finAmount:"10000",finRate:"1",finMonths:"12",finDeposit:"0"})){
  element(id).value=v;
}
element("finMode").onchange();
element("finCopy").onclick();
assert.ok(copied.includes("Financiamento SAC"));
assert.ok(copied.endsWith(";0,00"));
element("finMonths").oninput();
assert.equal(element("finCopy").disabled,true);
console.log("CSV copy test passed.");

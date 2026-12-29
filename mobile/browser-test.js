const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const {pathToFileURL}=require("node:url");
const path=require("node:path");

(async()=>{
 const browser=await chromium.launch();
 try{
  for(const width of [360,1280]){
   const p=await browser.newPage({viewport:{width,height:800}});
   const errors=[];
   p.on("pageerror",e=>errors.push(e.message));
   p.setDefaultTimeout(5000);
   await p.goto(pathToFileURL(path.join(__dirname,"index.html")).href);
   const mode=v=>p.selectOption("#keypadMode",v);
   await mode("standard");
   for(const name of ["2","+","3","="])await p.locator("#keys").getByRole("button",{name,exact:true}).click();
   assert.equal(await p.innerText("#answer"),"5");
   for(const layout of ["standard","scientific"]){
     await mode(layout);
     for(const name of ["AC","1","0","0","−","1","0","%","="]){
       await p.locator("#keys").getByRole("button",{name,exact:true}).click();
     }
     assert.equal(await p.innerText("#answer"),"90");
   }
   await mode("fin");
   await p.click("#finGo");
   assert.ok((await p.innerText("#finResults")).includes("888,49"));
   await p.click("#compareBox summary");
   assert.equal(await p.locator("#compare svg").count(),3);
   await mode("stats");
   await p.click("#example");
   await mode("plots");
   await p.click("#draw");
   await mode("scientific");
   assert.equal(await p.innerText("#answer"),"90");
   await p.click("#openMenu");
   await p.getByText("Ferramentas",{exact:true}).click();
   await p.click("#solve");
   assert.ok((await p.innerText("#solved")).includes("km"));
   assert.deepEqual(errors,[]);
   await p.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

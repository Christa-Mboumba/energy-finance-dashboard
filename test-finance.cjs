const assert=require("node:assert/strict"),F=require("./finance-core.js"),X=require("./finance-xlsx.js");
const d=F.empty(),add=(t,r)=>d[t].push(F.validate(t,r,d));
add("sites",{site:"S1",name:"Site test"});add("sites",{site:"S2",name:"Site test 2"});
for(let m=1;m<=12;m++){const month="2026-"+String(m).padStart(2,"0");add("budgets",{site:"S1",energy:"Électricité",month,q:1000,price:200,fixed:30,tax:20})}
const inv={site:"S1",energy:"Électricité",month:"2026-01",ref:"F1",supplier:"Test",start:"2026-01-01",end:"2026-01-31",q:1200,price:250,fixed:40,tax:30,amount:375};
add("invoices",inv);
let a=F.analyze(d,"2026",1,"S1");
assert.equal(a.annual,3000);assert.equal(a.actual,375);assert.equal(a.variance,125);assert.equal(a.volume,40);assert.equal(a.price,60);assert.equal(a.charges,20);assert.equal(a.residual,5);assert.equal(a.volume+a.price+a.charges+a.residual,a.variance);assert.equal(a.forecast,4500);assert.equal(a.groups[0].status,"Critique");
a=F.analyze(d,"2026",2,"S1");assert.equal(a.missing,1);assert.equal(a.forecast,null);assert.equal(a.groups[0].status,"À contrôler");
assert.throws(()=>F.validate("invoices",inv,d),/Doublon/);assert.throws(()=>F.validate("invoices",{...inv,ref:"F2",end:"2026-02-01"},d),/Ventilez/);assert.throws(()=>F.validate("budgets",{...d.budgets[0],site:"UNKNOWN"},d),/inconnu/);
a=F.analyze(F.empty(),"2026",1);assert.equal(a.actual,0);assert.equal(a.annual,0);assert.equal(a.variance,null);assert.equal(a.forecast,null);
const fs=require("fs");fs.writeFileSync("/tmp/finance-test.xlsx",X.build(["Sites","Budgets"],[F.schemas.sites.map(f=>f[0]),F.schemas.budgets.map(f=>f[0])].map(r=>[r])));
console.log("Calculs, ventilation des écarts, complétude, alertes, prévision, validation et démarrage vide : OK");

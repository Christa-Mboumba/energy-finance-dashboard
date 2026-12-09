(function(root,factory){if(typeof module==="object"&&module.exports)module.exports=factory();else root.Finance=factory()})(typeof globalThis==="object"?globalThis:this,()=>{
"use strict";
const energies=["Électricité","Gaz naturel","Réseau de chaleur","Réseau de froid","Fioul","Propane","Autre"];
const schemas={
sites:[["site","Code site","text",true],["name","Nom du bâtiment","text",true],["area","Surface (m²)","number"],["city","Localisation","text"],["contact","Responsable","text"]],
budgets:[["site","Code site","site",true],["energy","Énergie","energy",true],["month","Mois (AAAA-MM)","month",true],["q","Volume (kWh)","number",true],["price","Tarif variable (€/MWh HTVA)","number",true],["fixed","Charges fixes (€ HTVA)","number",true],["tax","Autres charges et taxes (€ HTVA)","number",true]],
invoices:[["site","Code site","site",true],["energy","Énergie","energy",true],["month","Mois d'affectation (AAAA-MM)","month",true],["ref","Référence facture / ligne","text",true],["supplier","Fournisseur","text",true],["start","Début de période","date",true],["end","Fin de période","date",true],["q","Volume (kWh)","number",true],["price","Tarif variable (€/MWh HTVA)","number",true],["fixed","Charges fixes (€ HTVA)","number",true],["tax","Autres charges et taxes (€ HTVA)","number",true],["amount","Total facture HTVA (€)","number",true],["demand","Puissance maximale mesurée","number"],["unit","Unité puissance (kW / kVA)","unit"],["notes","Justificatif / remarques","text"]],
contracts:[["site","Code site","site",true],["energy","Énergie","energy",true],["supplier","Fournisseur","text",true],["ref","Référence contrat / compteur","text",true],["start","Début contrat","date",true],["end","Échéance contrat","date",true],["power","Puissance souscrite","number"],["unit","Unité puissance (kW / kVA)","unit"],["annual","Abonnement annuel (€ HTVA)","number"],["notes","Conditions / source","text"]],
actions:[["site","Code site","site",true],["title","Action","text",true],["owner","Responsable","text"],["due","Échéance","date"],["status","Statut","status",true],["saving","Économies annuelles visées (€)","number"],["notes","Commentaires","text"]]
};
const labels={sites:"Sites",budgets:"Budgets",invoices:"Factures",contracts:"Contrats",actions:"Actions"};
const empty=()=>({sites:[],budgets:[],invoices:[],contracts:[],actions:[],threshold:10,tolerance:1});
const key=r=>[r.site,r.energy,r.month].join("\u001f");
const id=(t,r)=>t==="sites"?r.site:t==="budgets"?key(r):t==="invoices"?[r.site,r.energy,r.supplier,r.ref,r.month].join("\u001f"):t==="contracts"?[r.site,r.energy,r.ref].join("\u001f"):r.id;
const validDate=v=>/^\d{4}-\d{2}-\d{2}$/.test(v)&&!isNaN(Date.parse(v))&&new Date(v).toISOString().slice(0,10)===v;
const monthOk=v=>/^\d{4}-(0[1-9]|1[0-2])$/.test(v);
function validate(t,r,data,ignore=-1){let clean={};for(const [k,l,kind,required] of schemas[t]){let v=r[k]; if(v===null||v===undefined||String(v).trim()===""){if(required)throw Error(l+" : obligatoire.");clean[k]="";continue}if(kind==="number"){v=Number(String(v).trim().replace(",", "."));if(!Number.isFinite(v)||v<0)throw Error(l+" : nombre positif ou nul attendu.")}else{v=String(v).trim();if(kind==="site"&&!data.sites.some(s=>s.site===v))throw Error("Code site inconnu : "+v);if(kind==="energy"&&!energies.includes(v))throw Error("Énergie inconnue : "+v);if(kind==="month"&&!monthOk(v))throw Error(l+" : format AAAA-MM.");if(kind==="date"&&!validDate(v))throw Error(l+" : date AAAA-MM-JJ.");if(kind==="unit"&&!["kW","kVA"].includes(v))throw Error(l+" : kW ou kVA.");if(kind==="status"&&!["À faire","En cours","Terminé"].includes(v))throw Error("Statut inconnu.");}clean[k]=v}
if(clean.start&&clean.end&&clean.end<clean.start)throw Error("Fin antérieure au début.");
if(t==="invoices"&&(clean.start.slice(0,7)!==clean.month||clean.end.slice(0,7)!==clean.month))throw Error("Ventilez la facture en lignes mensuelles : dates dans le mois d'affectation.");
if((t==="contracts"&&clean.power!==""||t==="invoices"&&clean.demand!=="")&&!clean.unit)throw Error("Précisez l’unité de puissance.");
if(t==="actions")clean.id=r.id||Math.random().toString(36).slice(2);
if(data[t].some((x,i)=>i!==ignore&&id(t,x)===id(t,clean)))throw Error("Doublon : même identifiant.");
return clean}
const total=r=>r.q*r.price/1000+r.fixed+r.tax;
const sum=(rows,fn)=>rows.reduce((s,r)=>s+fn(r),0);
function analyze(data,year,cutoff,site="",energy=""){
const select=r=>r.month.startsWith(year+"-")&&(!site||r.site===site)&&(!energy||r.energy===energy);
const budgets=data.budgets.filter(select), invoices=data.invoices.filter(select);
const early=r=>Number(r.month.slice(5))<=cutoff;
const bmap=new Map(budgets.map(b=>[key(b),b])),imap=new Map();
for(const i of invoices){if(!imap.has(key(i)))imap.set(key(i),[]);imap.get(key(i)).push(i)}
const keys=new Set([...bmap.keys(),...imap.keys()]);
const rows=[...keys].map(k=>{
const b=bmap.get(k), inv=imap.get(k)||[], meta=b||inv[0], q=sum(inv,i=>i.q), variable=sum(inv,i=>i.q*i.price/1000), fixed=sum(inv,i=>i.fixed),tax=sum(inv,i=>i.tax), actual=sum(inv,i=>i.amount), expected=b?total(b):null, matched=!!b&&inv.length>0, calc=variable+fixed+tax;
return {site:meta.site,energy:meta.energy,month:meta.month,budget:expected,actual:inv.length?actual:null,qBudget:b?b.q:null,qActual:inv.length?q:null,volume:matched?(q-b.q)*b.price/1000:null,price:matched?variable-q*b.price/1000:null,charges:matched?fixed+tax-b.fixed-b.tax:null,residual:matched?actual-calc:null,variance:matched?actual-expected:null,matched,missing:!!b&&!inv.length,unbudgeted:!b&&!!inv.length,closed:early(meta)}
}).sort((a,b)=>a.month.localeCompare(b.month)||a.site.localeCompare(b.site));
const closed=rows.filter(r=>r.closed), compare=closed.filter(r=>r.matched);
const aggregate=(rs)=>{
const c=rs.filter(r=>r.matched), expected=rs.filter(r=>r.budget!==null), actual=rs.filter(r=>r.actual!==null), comparableBudget=sum(c,r=>r.budget), comparableActual=sum(c,r=>r.actual);
return {budget:sum(expected,r=>r.budget),actual:sum(actual,r=>r.actual),comparableBudget,comparableActual,variance:c.length?comparableActual-comparableBudget:null,pct:comparableBudget>0?100*(comparableActual-comparableBudget)/comparableBudget:null,missing:rs.filter(r=>r.missing).length,unbudgeted:rs.filter(r=>r.unbudgeted).length,expected:expected.length,received:c.length,volume:sum(c,r=>r.volume),price:sum(c,r=>r.price),charges:sum(c,r=>r.charges),residual:sum(c,r=>r.residual),kwh:sum(actual,r=>r.qActual),count:actual.length}}
const summary=aggregate(closed), annual=sum(budgets,total);
const groups=data.sites.filter(s=>!site||site===s.site).map(s=>{
const all=rows.filter(r=>r.site===s.site), past=all.filter(r=>r.closed), a=aggregate(past), annual=sum(all.filter(r=>r.budget!==null),r=>r.budget);
const active=new Set(all.map(r=>r.energy)),complete=active.size>0&&[...active].every(e=>Array.from({length:12},(_,i)=>String(i+1).padStart(2,"0")).every(m=>all.some(r=>r.energy===e&&r.month===year+"-"+m&&r.budget!==null)));
const recent=past.filter(r=>Number(r.month.slice(5))>Math.max(0,cutoff-3)&&r.matched), recentBudget=sum(recent,r=>r.budget), futureBudget=sum(all.filter(r=>!r.closed&&r.budget!==null),r=>r.budget);
const forecast=complete&&!a.missing&&!a.unbudgeted&&(cutoff===12||recentBudget>0)?a.actual+futureBudget*(cutoff===12?1:sum(recent,r=>r.actual)/recentBudget):null;
const status=!a.expected&&!a.count?"Sans données":a.missing||a.unbudgeted?"À contrôler":a.variance===null?"Sans données":a.variance>0&&(a.pct===null||a.pct>data.threshold)?"Critique":a.variance>0?"Vigilance":forecast!==null&&forecast>annual?"À risque":"Maîtrisé";
return {...a,site:s.site,name:s.name,annual,forecast,status}
}).sort((a,b)=>(b.variance??-Infinity)-(a.variance??-Infinity));
const forecast=groups.length&&groups.every(g=>g.forecast!==null)?sum(groups,g=>g.forecast):null;
const monthly=Array.from({length:12},(_,i)=>{const a=aggregate(rows.filter(r=>r.month===year+"-"+String(i+1).padStart(2,"0")));return {...a,month:i+1}});
return {...summary,annual,forecast,rows,groups,monthly,comparableCount:compare.length}}
return {empty,schemas,labels,energies,validate,id,total,analyze,validDate,monthOk};
});

/* Dependency-free browser-event simulation against the real directory controller. */
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const match = require("./search.js");
const controller = fs.readFileSync(require("node:path").join(__dirname, "organizations.js"), "utf8");
class E {
  constructor(dataset={}) { this.dataset=dataset; this.handlers={}; this.value=""; this.hidden=false; this.open=false; this.attrs={}; }
  addEventListener(name, fn) { this.handlers[name]=fn; }
  dispatch(name, detail={}) { this.handlers[name]?.(detail); }
  replaceChildren(...c) { this.children=c; }
  setAttribute(k,v) { this.attrs[k]=v; }
  focus() { document.activeElement=this; }
}
const status=new E({results:"Showing {shown} of {total}"}), reset=new E(), emptyReset=new E(), empty=new E(), query=new E(), chips=new E({remove:"Remove filter:"}), controls=new E(), advanced=new E();
const fields=["province","service","status","scope","recordType","kind","condition","disability"].map(k=>new E({facet:k}));
for (const field of fields) { field.id="org-"+field.dataset.facet; Object.defineProperty(field,"selectedOptions",{get:()=>[{textContent:field.value}]}); }
const [province,service,statusField,scope,type,kind,condition,disability]=fields;
const cards=[
 new E({search:"广东 失语症 rehabilitation",province:"guangdong",service:"rehabilitation peer-support",status:"historical",scope:"stroke-specific",recordType:"program",kind:"hospital",condition:"stroke",disability:"aphasia"}),
 new E({search:"广西 吞咽困难 home rehabilitation",province:"guangxi",service:"home-rehabilitation",status:"unverified-intake",scope:"stroke-inclusive",recordType:"service",kind:"community",condition:"stroke",disability:"dysphagia"}),
 new E({search:"北京 失語 aphasia peer support",province:"beijing",service:"peer-support",status:"public-information",scope:"general-support",recordType:"organization",kind:"association",condition:"",disability:"aphasia"})
];
const objects={"org-count":status,"org-reset":reset,"org-empty-reset":emptyReset,"org-empty":empty,"org-query":query,"org-chips":chips,"org-filters":controls,"org-more":advanced};
controls.querySelectorAll=()=>fields;
advanced.contains=e=>fields.slice(2).includes(e);
const document={getElementById:k=>objects[k],querySelectorAll:()=>cards,createElement:()=>new E()};
vm.runInNewContext(controller,{window:{ChinaStrokeSearch:match},document});
const count=n=>assert.equal(status.textContent,"Showing "+n+" of 3");
count(3);
query.dispatch("compositionstart");query.value="失";query.dispatch("input",{isComposing:true});count(3);
query.value="失语";query.dispatch("compositionend");count(2);
query.value="shiyu";query.dispatch("input");count(2);
province.value="guangdong";province.dispatch("change");count(1);
assert.equal(chips.children[0].attrs["aria-label"],"Remove filter: guangdong");
statusField.value="unverified-intake";statusField.dispatch("change");count(0);
assert.equal(empty.hidden,false);
chips.children[1].dispatch("click");count(1);assert.equal(document.activeElement,statusField);assert.equal(advanced.open,true);
reset.dispatch("click");count(3);assert.equal(document.activeElement,query);assert.equal(advanced.open,false);assert.equal(chips.hidden,true);
for (const [field,value] of [[service,"rehabilitation"],[scope,"stroke-specific"],[type,"program"],[kind,"hospital"],[condition,"stroke"],[disability,"aphasia"]]) { field.value=value;field.dispatch("change"); }
count(1);assert.equal(cards[0].hidden,false);
service.value="rehab";service.dispatch("change");count(0);assert.equal(empty.hidden,false);
emptyReset.dispatch("click");count(3);assert.equal(empty.hidden,true);assert.ok(fields.every(x=>!x.value));
console.log("Directory flow passed: eight exact facets, IME, bilingual aliases, reset, chips, focus and empty-state recovery");

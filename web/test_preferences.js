const assert = require("node:assert/strict");
const {test} = require("node:test");
const {safeProfile, order} = require("./preferences.js");
const group = [
  {id:"original", category:"awareness", provinces:[]},
  {id:"national", category:"benefits", provinces:[], national:true},
  {id:"different", category:"benefits", provinces:["guangxi"]},
  {id:"preferred", category:"hospital", provinces:["guangdong"]},
  {id:"both", category:"benefits", provinces:["guangdong","beijing"]},
  {id:"tie", category:"benefits", provinces:["guangdong"]},
  {id:"local-unrelated", category:"research", provinces:["guangdong"]},
];
test("default keeps original order and never mutates the catalog", () => {
  assert.deepEqual(order(group, {}), group);
  assert.notEqual(order(group, {}), group);
});
test("exact region first; relevant topic first within region; national before other provinces", () => {
  assert.deepEqual(order(group,{role:"caregiver",province:"guangdong"}).map(x=>x.id),
    ["both","tie","preferred","local-unrelated","national","different","original"]);
});
test("persona-only uses topic order without guessing or changing region", () => {
  assert.deepEqual(order(group,{role:"researcher",province:""}).map(x=>x.id),
    ["local-unrelated","original","national","different","preferred","both","tie"]);
});
test("stored role and region must match allowlisted IDs; no arbitrary user fields", () => {
  const provinces = new Set(["guangdong"]);
  for(const invalid of [null, "guangdong", [], {role:"__proto__",province:"yue",ip:"1.2.3.4"}]) {
    assert.deepEqual(safeProfile(invalid,provinces),{role:"",province:""});
  }
  assert.deepEqual(safeProfile({role:"caregiver",province:"guangdong",name:"ignored"},provinces),
    {role:"caregiver",province:"guangdong"});
});

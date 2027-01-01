const assert = require('node:assert/strict');
const {tokenize,matches}=require('./search.js');
const cases=[
 ['深圳康复医院 / Shenzhen rehabilitation hospital','深圳康复',true],
 ['广州 rehabilitation hospital Guangdong','廣東康復醫院',true],
 ['脑卒中教育 / Stroke guidance','中風',true],
 ['脑卒中教育 / Stroke guidance','zhong feng',true],
 ['Aphasia resources / 失语','失語',true],
 ['吞咽困难 / Dysphagia','吞嚥困難',true],
 ['Shenzhen Guangdong','shen zhen',true],
 ['河北 / Hebei hospital','深圳医院',false],
 ['陕西 / Shaanxi','山西',false],
 ['山西 / Shanxi','陝西',false],
 ['rehabilitation','ＲＥＨＡＢ',true],
 ['上海 / Shanghai','上海，深圳',false],
 ['unknown scope','新疆',false],
 ['中国大陆 / Mainland China','北京',false],
 ['Some source','',true],
];
for(const [text,query,expected] of cases)assert.equal(matches(text,query),expected,query);
assert.deepEqual(tokenize('深圳康复医院'),['深圳','康复','医院']);
console.log(cases.length+1+' search fixtures passed');

// Actual source-card metadata only; no provider content or personal records.
// Check target identity, geographic negatives, and script equivalence. The corpus
// can grow: positives assert inclusion rather than freeze the entire result set.
const catalog = require('../catalog/sources.json');
const benefits = catalog.filter(row => row.category === 'benefits');
const cardText = row => ['id','title_zh','title_en','jurisdiction','evidence_type','scope_note'].map(key=>row[key]).join(' ');
const resultIds = query => benefits.filter(row=>matches(cardText(row),query)).map(row=>row.id);
const benefitCases = [["父母护理假",["sz-hrss-older-parent-leave","gd-parental-care-leave-pay"]],["父母護理假",["sz-hrss-older-parent-leave","gd-parental-care-leave-pay"]],["深圳照护假",["sz-hrss-older-parent-leave"]],["深圳照護假",["sz-hrss-older-parent-leave"]],["深圳父母護理假",["sz-hrss-older-parent-leave"]],["shenzhen hukou parental care leave",["sz-hrss-older-parent-leave"]],["天津長護險",["tianjin-ltc-consultation-2026"]],["香港 长护险",[]],["香港 長護險",[]],["Jingjiang long-term care insurance",["jingjiang-ltc-service-desks-2024"]],["靖江長護險",["jingjiang-ltc-family-care-payee-2024","jingjiang-ltc-service-desks-2024"]],["深圳长护险",["sz-ltc-consultation-2026"]]];
for (const [query, expected] of benefitCases) {
  const actual = resultIds(query);
  if (!expected.length) assert.deepEqual(actual,[],query);
  else for (const id of expected) assert.ok(actual.includes(id),query + ': ' + id);
}
assert.deepEqual(resultIds('長護險'), resultIds('长护险'));
assert.ok(!resultIds('深圳戶籍父母護理假').includes('gd-parental-care-leave-pay'));
assert.ok(resultIds('深圳戶籍父母護理假').includes('sz-hrss-older-parent-leave'));
for(const [query, id, evidence] of [
 ['天津長護險','tianjin-ltc-consultation-2026','draft'],
 ['靖江長護險','jingjiang-ltc-service-desks-2024','before traveling']
]) {
  const row=benefits.find(r=>r.id===id);
  assert.ok(resultIds(query).includes(id) && row.reuse==='link-only' && row.scope_note.includes(evidence));
}
console.log(benefitCases.length+5+' benefit alias and source-scope fixtures passed');

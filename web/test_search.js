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

/* Local retrieval only: explicit starter aliases, not automatic translation or diagnosis. */
(function () {
  const normalize = text => text.normalize('NFKC').toLowerCase().trim();
  const groups = [
    ['中风','中風','卒中','脑卒中','腦卒中','stroke','zhongfeng','zhong feng','naocuzhong','nao cu zhong'],
    ['失语症','失語症','失语','失語','aphasia','shiyu','shi yu'],
    ['吞咽困难','吞嚥困難','吞咽障碍','吞嚥障礙','dysphagia','tunyan'],
    ['康复','康復','rehab','rehabilitation','kangfu','kang fu'],
    ['医院','醫院','hospital','yiyuan','yi yuan'],
    ['护理','護理','nursing','huli'], ['照护','照護','caregiving','zhaohu'],
    ['长护险','長護險','长期护理保险','長期護理保險','long-term care insurance','long term care insurance','changhuxian'],
    ['户籍','戶籍','hukou','household registration'],
    ['辅具','輔具','assistive device','fuju'], ['医保','醫保','health insurance','yibao'],
    ['脑机接口','腦機介面','腦機接口','brain computer interface','bci'],
    ['深圳','shenzhen','shen zhen'], ['北京','beijing','bei jing'],
    ['上海','shanghai','shang hai'], ['广州','廣州','guangzhou','guang zhou'],
    ['广东','廣東','guangdong','guang dong'], ['广西','廣西','guangxi'],
    ['浙江','zhejiang'], ['江苏','江蘇','jiangsu'], ['山东','山東','shandong'],
    ['河北','hebei'], ['河南','henan'], ['湖北','hubei'], ['湖南','hunan'],
    ['四川','sichuan'], ['重庆','重慶','chongqing'], ['贵州','貴州','guizhou'],
    ['云南','雲南','yunnan'], ['福建','fujian'], ['安徽','anhui'],
    ['江西','jiangxi'], ['辽宁','遼寧','liaoning'], ['吉林','jilin'],
    ['黑龙江','黑龍江','heilongjiang'], ['内蒙古','內蒙古','inner mongolia'],
    ['山西','shanxi'], ['陕西','陝西','shaanxi'], ['甘肃','甘肅','gansu'],
    ['青海','qinghai'], ['宁夏','寧夏','ningxia'], ['新疆','xinjiang'],
    ['西藏','tibet','xizang'], ['天津','tianjin'], ['海南','hainan'],
  ];
  const lookup = new Map(groups.flatMap(group => group.map(alias => [alias,group])));
  const knownHan = [...lookup.keys()].filter(s => /^\p{Script=Han}+$/u.test(s)).sort((a,b)=>b.length-a.length);
  function splitHan(chunk) {
    const output = [];
    let index=0, unmatched='';
    while(index<chunk.length){
      const known=knownHan.find(term=>chunk.startsWith(term,index));
      if(known){if(unmatched){output.push(unmatched);unmatched='';}output.push(known);index+=known.length;}
      else{unmatched+=chunk[index++];}
    }
    if(unmatched)output.push(unmatched);
    return output;
  }
  function tokenize(value) {
    const normalized = normalize(value);
    if(lookup.has(normalized))return [normalized];
    const chunks = normalized.match(/\p{Script=Han}+|[\p{L}\p{N}]+/gu)||[];
    return chunks.flatMap(chunk => /^\p{Script=Han}+$/u.test(chunk)?splitHan(chunk):[chunk]);
  }
  function matches(text, value) {
    const content=normalize(text);
    return tokenize(value).every(word=>(lookup.get(word)||[word]).some(term=>content.includes(term)));
  }
  if(typeof module==='object' && module.exports){module.exports={tokenize,matches};return;}
  window.ChinaStrokeSearch = Object.freeze({tokenize,matches});
  const filters = document.querySelector('.filters');
  const query = document.querySelector('#query');
  const category = document.querySelector('#category');
  const reset = document.querySelector('#reset');
  const count = document.querySelector('#count');
  const empty = document.querySelector('#empty');
  if(!filters||!query||!category||!reset||!count||!empty)return;
  const cards = [...document.querySelectorAll('.source')].map(el => ({el, text:el.dataset.query}));
  function apply(){
    let visible = 0;
    for (const {el,text} of cards) {
      el.hidden = !(matches(text,query.value) && (!category.value || el.dataset.category === category.value));
      if (!el.hidden) visible++;
    }
    const label = visible + ' ' + count.dataset.of;
    if (count.textContent !== label) count.textContent = label;
    empty.hidden = visible !== 0;
  }
  filters.hidden = false;
  let composing = false;
  query.addEventListener('compositionstart', () => { composing = true; });
  query.addEventListener('compositionend', () => { composing = false; apply(); });
  query.addEventListener('input', event => { if (!composing && !event.isComposing) apply(); });
  category.addEventListener('change', apply);
  reset.addEventListener('click', () => {query.value='';category.value='';apply();query.focus();});
  // No query transmission, persistence, URL parameters, model calls or analytics.
})();

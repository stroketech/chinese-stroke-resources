# 贡献指南 / Contributing

## 我能帮什么？ / Where to start
- **中文与英语编辑 / Language:** improve plain-language terminology; native reviewer signs off independently.
- **临床审阅 / Clinical:** a locally qualified clinician checks applicability, source, emergency wording and any risk of self-treatment. Separate reviewer from author where possible.
- **目录核实 / Directory:** report issuer URL, jurisdiction, date checked, evidence type, exact limitation, and next check. Verify current service before changing a record from historical or untested.
- **无障碍 / Accessibility:** verify keyboard, zoom, contrast, linear reading order, readable printed black-and-white page, and optional audio transcript.
- **工具 / Tools:** use fictional fixtures and keep education separate from triage, dosing and individual medical advice.

## 从草稿到发布 / Review gates
1. Add stable ID, original Chinese and English text, short evidence notes, exact source, region and checked date. Prefer authorities, regulators, hospitals, professional standards and primary research. For product listings state **publisher claim**, not outcomes.
2. Link out unless reuse or translation rights are verified for the specific asset. Do not copy provider text, screenshots, logos or instruments into this resource directory. The original project materials' reuse license remains an owner decision.
3. Require an independent language check. Require a local clinical check for new/changed health guidance; a licence/benefit specialist for an eligibility claim. “Source checked” is not a clinical endorsement.
4. Test both languages, mobile/print, links, abbreviations, relevant emergency numbers and dates. Record review disposition; keep a draft marked until approved. Correct unsafe information promptly and keep a simple, dated changelog.
5. Never post identifiable patient information, photos, case records, contact lists, logins, prescription labels or filled checklists. Use fake names and neutral examples. Do not contact patients or collect health data via this repo.

## 建议议题 / Good first contributions
Verify a city’s current stroke-network notice, improve the first-week checklist wording, review the difference between aphasia and dysphagia, or test the print layout. Include one proposed change per pull request, with links and any questions. For more languages, follow [the locale checklist](guides/languages.md).


## 专题提交通道 / Choose a contribution form

- [器械或开源硬件 / Hardware proposal](https://github.com/stroketech/chinese-stroke-resources/issues/new?template=hardware-source.yml)
- [康复资源 / Rehab resource](https://github.com/stroketech/chinese-stroke-resources/issues/new?template=recovery-resource.yml)
- [急救、科普或预防 / Public education](https://github.com/stroketech/chinese-stroke-resources/issues/new?template=emergency-awareness.yml)
- [研究或卒中史 / Research or history](https://github.com/stroketech/chinese-stroke-resources/issues/new?template=research-history.yml)

Start with one resource or correction. Hardware entries need an evidence stage and licensing details or “unknown.” Keep clinical content marked for independent local clinical and language review.

### 领取一个任务 / Pick an open task

- [康复转诊资源 / Recovery referrals #1](https://github.com/stroketech/chinese-stroke-resources/issues/1)
- [数据与里程碑 / Population data and milestones #2](https://github.com/stroketech/chinese-stroke-resources/issues/2)
- [急救双语审阅 / Bilingual emergency review #3](https://github.com/stroketech/chinese-stroke-resources/issues/3)
- [开放硬件核实 / Open hardware inventory #4](https://github.com/stroketech/chinese-stroke-resources/issues/4)

## 本地检查，不消耗 CI 分钟 / Local checks, no hosted CI

文档、来源目录和议题模板在本地检查，不添加每次提交自动运行的工作流，也不触发应用构建、原生测试、部署或付费运行器。临床与语言审阅仍然必需。

Validate documentation, catalog and issue templates locally. Do not add push/PR workflows or trigger app builds, native tests, deployments or paid runners for this repository’s content changes. Preserve any required checks in other Stroke Technology repos; this policy is not a bypass.

```sh
python3 tools/find_sources.py --check
python3 -m unittest discover -s tests -v
git diff --check
```

Check the exact changed links and both languages manually before publishing. If hosted CI becomes necessary for a future code change, first agree on a narrowly scoped, budgeted check instead of an automatic matrix or repeated reruns.


For [dataset/tool or community/partnership submissions](GET_INVOLVED.md), keep repository licenses, data-use terms, device approval and clinical outcomes as separate fields. Preserve current/candidate status and only include publicly authorized organizational contact channels.

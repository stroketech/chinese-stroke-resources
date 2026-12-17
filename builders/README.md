# 在中国建设卒中工具 / Building stroke tools for mainland China

**更新 / Source check:** 2026-12-17. 面向设计、软件、硬件和临床合作团队，不是法律意见、产品合规认证或个体诊疗建议。中国大陆以外的中文版本须分别核查。  
This is an engineering and compliance scoping guide, not legal advice, regulatory clearance, or clinical guidance. Verify requirements and editions with local counsel, a qualified testing partner, and the relevant authority before any clinical release. Chinese-language editions outside mainland China require independent jurisdiction review.

[机器可读清单 / Machine-readable checklist](checklist.json) · [开源工具总表 / Existing open tool catalogue](../research/open-tools/README.md) · [硬件目录 / Hardware directory](../hardware/README.md) · [教育AI / Educational AI safeguards](../guides/education-ai.md) · [本地语言试点 / Regional language pilot](https://github.com/stroketech/chinese-stroke-resources/issues/54)

**建议先交付 / Recommended first build:** a bilingual, offline first-week-home card that stores nothing. Give it a print version, a large-text version, picture and plain-text prompts, and a clear emergency route; test it on a low-end phone and with caregivers and survivors first. Do not add a symptom classifier or automatic emergency alert to the pilot.  
**建议**：先发布不收集资料、支持离线和打印的中英双语出院首周卡片；大字、图片提示、急救入口并存。先测试真实使用任务，不把自动分诊或报警塞进首版。

## 1. 先判断用途，再写功能 / Classify the intended use first

教育、随访记录、医疗器械和互联网诊疗不是同一条路径。  
Education, caregiver logging, medical devices and internet diagnosis follow different paths.

- 先写清使用人群、场景、使用者、输入、输出、宣传用语和误判后果。用法、功能和宣传可能决定监管分类；免费或开源不等于豁免。  
  Write down users, intended purpose, setting, inputs, outputs, marketing claims and consequences of error. Actual functions and claims matter; free or open source is not an exemption.
- 低风险起步：提供经审核的离线知识卡、手动记录和照护交接模板；不根据个体症状做诊断、分诊或给出剂量建议。  
  Start with reviewed offline education, manual records and handoff templates. Do not diagnose, triage, or recommend a dose from someone's symptoms.
- CT读片、卒中风险预测、治疗决策、自动急救触发、医疗用途的监测或主动康复硬件都应先核对分类目录与正式界定途径；不要自行推定器械类别。第一类备案，第二、三类注册。  
  Review the catalogue and formal classification pathway before offering CT interpretation, stroke risk prediction, treatment decisions, automatic emergency dispatch, medical monitoring or active rehab hardware. Do not self-assign a device class. Class I is filed; Classes II/III are registered.
- 涉及互联网诊疗时，人工智能不得冒用或替代医师；不得用AI自动生成处方。研究伦理、器械分类与机构资质分别核查。  
  For internet diagnosis and treatment, AI cannot impersonate or replace the physician; AI-generated prescriptions are prohibited under the trial supervisory rules. Ethics, device classification, and provider authorization are separate checks.

**原始来源 / Sources:** [医疗器械监督管理条例（现行整合文本） / Medical device ordinance, consolidated](https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2023/art_70607fc4160041a383e68ff6bfb2826f.html) · [药监局医疗器械分类界定服务 / NMPA classification service](https://zwfw.nmpa.gov.cn/web/taskview/11100000MB0341032Y100207202300001) · [国家卫健委互联网诊疗监管细则 / NHC trial internet diagnosis rules](https://www.nhc.gov.cn/yzygj/c100068/202203/2072f0e8988249e59d942e1b2a933916.shtml)

## 2. 数据、医院试点与跨境 / Health data, pilots and cross-border processing

医疗健康信息属于敏感个人信息；从不收集患者数据的原型开始。  
Health information is sensitive personal information. Build prototypes without patient records.

- 先画数据流：身份、处方、影像、语音、运动视频、跌倒或血压记录分别标明用途、处理者、访问角色、保留和删除规则。日志、崩溃报告、模型调用、支持后台及备份也算。  
  Map identity, prescriptions, images, voice, video, fall and BP records. For each, name the purpose, controller/processor roles, access and retention. Include logs, crash reports, AI calls, support access and backups.
- 使用虚构数据做回归测试；不要把病历、去标识但仍可关联的病例、语音或截图写进公开代码库。真实试点请先核对处理依据、单独同意适用性、告知、最小权限、影响评估和机构伦理流程。  
  Use fictional fixtures. Never paste records, still-linkable de-identified cases, voice or screenshots into public repositories. Before a real-data pilot, review legal basis, applicable separate consent, notices, least privilege, impact assessment and institutional ethics.
- 在确认合法路径前阻止境外API、境外支持、日志和备份接触健康数据。除个保法外，核查现行网信办出境规则、适用行业要求和医院合同；不能把普通个人信息的数量门槛套给敏感健康信息。  
  Block overseas AI, support, logs and backup access until the route is approved. Review PIPL, CAC transfer rules, applicable sector obligations and hospital contracts. Ordinary-data thresholds do not establish an exemption for sensitive health data.
- 面向中国境内个人提供服务的境外处理者应核查个保法域外适用及境内代表等要求。询问机构谁批准研究、可撤销访问以及事件上报。  
  An overseas processor targeting mainland individuals should evaluate PIPL’s extraterritorial reach and possible local representative requirements. Name the institutional approver, access revocation process and incident owner.

**原始来源 / Sources:** [个人信息保护法（第3、28—30、38—40、53、55—56条） / PIPL: scope, sensitive data, transfer and assessment](https://www.cac.gov.cn/2021-08/20/c_1631050028355286.htm) · [促进和规范数据跨境流动规定 / CAC cross-border data provisions](https://www.cac.gov.cn/2024-03/22/c_1712776611775634.htm) · [涉及人的生命科学和医学研究伦理审查办法 / Ethics review for human research](https://www.nhc.gov.cn/bgt/c100257/202305/c4ffbee411f84edb83b8e19681d9882c/files/1733795771237_39944.pdf#page=27) · [国家健康医疗大数据标准、安全和服务管理办法（试行） / NHC trial health-data sector rules](https://www.cac.gov.cn/2018-09/15/c_1123432498.htm)

## 3. 医疗AI：先验证，后上线 / Healthcare AI: evaluate before launch

先做引文可查的资料检索和人工审核；不要把助手做成远程诊断。  
Start with source-linked retrieval and human review, not an automated clinician.

- 急症提示不能依赖生成模型是否有响应；固定展示当地急救入口，避免追问拖延。非急症内容标明出处、适用范围、更新日期与限制。  
  Never depend on the model responding to show emergency instructions. Keep the local emergency route visible without follow-up questions. For non-emergency answers, show sources, scope, last review and limitations.
- 建立普通话、地区话、失语和构音障碍用例。以危险漏报、错误安抚、虚构来源、错药或剂量、跨境泄露为阻断条件；离线、低置信度或服务失败回退到人工审核内容。  
  Test Mandarin, local varieties, aphasia and dysarthria examples. Block release on missed red flags, unsafe reassurance, fabricated citations, dose errors or data leakage. Fall back to reviewed content offline or when confidence is low.
- 评估面向中国境内公众的生成式AI规则、标识及相应备案或应用登记；使用已经备案的模型不等于你的应用已合规。可能属于器械的软件另按药监用途核查。  
  Evaluate public mainland GenAI rules, labeling, and applicable filing or app registration. A filed upstream model does not settle your app’s obligations. Software with a medical purpose requires separate device review.
- 冻结模型、提示词、知识库和测试集版本；按医院、口音、设备、年龄和功能需求核查误差，验证终点并设立停用和回滚。考试题分数不是临床有效性的证据。  
  Version the model, prompts, corpus and evaluation. Check errors across sites, accents, devices, ages and functional needs. Define outcomes, shutdown and rollback. An exam score is not clinical validation.

**原始来源 / Sources:** [生成式人工智能服务管理暂行办法 / CAC interim GenAI measures](https://www.cac.gov.cn/2023-07/13/c_1690898327029107.htm) · [人工智能生成合成内容标识办法 / CAC AI-generated content labeling](https://www.cac.gov.cn/2025-03/14/c_1743654684782215.htm) · [生成式人工智能服务备案与应用登记公告 / CAC service and application filing bulletin](https://www.cac.gov.cn/2026-11/20/c_1796918603542950.htm) · [器审中心医疗器械软件、人工智能与网络安全指导原则 / Medical-device software, AI and cybersecurity guidance index](https://amr.hainan.gov.cn/himpa/HICDME/zdyz/ylqx/202203/t20220323_3159674.html)

## 4. 开放硬件、安全与医疗器械 / Open hardware, safety and device review

开放设计有助于复查和维修；许可证不是安全背书，也不是注册批准。  
Open designs help inspection and repair. A license is not safety validation or regulatory clearance.

- 首选低风险：输入开关、平板支架、操作辅助或非承重夹具。为开关替代、断电、夹点、锐边、清洁、磨损和固定松脱建立测试；不要把原型宣传为医疗报警。  
  Start with lower-risk access switches, tablet mounts, interface aids or non-load-bearing fixtures. Test alternate activation, power loss, pinch points, edges, cleaning, wear and loose mounts. Do not market a prototype as a medical alarm.
- 外骨骼、主动手部康复、脑机接口、医疗级血压监测和急救告警各有特定风险。在合适的台架与专业监督下核查失效、安全停机、力或刺激限制、电气风险、数据偏差和生产公差。未审核的设备不用于人体。  
  Exoskeletons, powered hand rehab, BCI, medical blood-pressure monitoring and emergency alerting have distinct hazards. With qualified oversight, plan bench tests for fail-safe behavior, force or stimulation limits, electrical hazards, data bias and manufacturing variation. Do not put unreviewed devices on people.
- 人工智能是否参与是部分脑机接口器械类别的变量。先查药监局最新分类，再核对适用的电气、报警、家用、电磁兼容和接触材料标准；不要把一份通用标准视为完整清单。  
  AI use can affect classification for some BCI products. Check current NMPA guidance and applicable electrical, alarm, home-use, EMC and contact-material standards. No single general standard is a complete list.
- 分别声明CAD、机械图纸、固件、文档的许可证与第三方权利；保留物料与版本、检查记录、召回/漏洞报告渠道。不要在未验证的设备上许诺疗效。  
  License CAD, mechanical drawings, firmware and documentation explicitly, with third-party rights noted. Keep a versioned parts list, verification records and safety reporting route. Do not claim efficacy for an unverified device.
- 按2026年第24号公告，符合特定定义的非侵入式功能补偿／康复脑机接口通常为第三类；仅用于卒中肢体运动康复训练且不使用该指导原则所指人工智能的非侵入式器械，是所列第二类窄例外。单向脑电或肌电设备不应直接套用该指南。  
  Under 2026 No. 24, covered non-invasive BCI for functional compensation or rehabilitation is generally Class III. A narrow Class II case covers non-invasive stroke limb motor-rehab training without AI as defined by the guidance. Do not apply this BCI-specific guidance directly to one-way EEG or EMG equipment.

**原始来源 / Sources:** [国家药监局脑机接口医疗器械分类及命名指导原则 / NMPA BCI device classification and naming](https://www.nifdc.org.cn/nifdc/xxgk/zcfg/flfg/202607011610522105080.html) · [GB 9706.1-2020 医用电气设备 / GB 9706.1-2020 medical electrical equipment](https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=74E8A9884B75808BF9369E2E25196F53) · [新版医疗器械生产质量管理规范 / Updated medical-device manufacturing quality rules](https://app.www.gov.cn/govdata/gov/202511/06/539701/article.html) · [CERN开放硬件许可 / CERN Open Hardware Licence](https://ohwr.org/cernohl/)

## 5. 按障碍类型设计与实测 / Design and test by disability and access need

不是只有字体放大。把真实任务交给不同功能障碍的使用者验证。  
Accessibility is not just bigger text. Test real tasks with people who have different access needs.

- 失语或构音障碍：一屏一项任务；图标加短文、是／否和文字或图片输入；别把声控当作唯一途径。重点验证能否表达需求、撤销选择和联系照护者。  
  Aphasia and dysarthria: one task per screen, icons with short labels, yes/no choices and text or picture input. Never require voice. Test communicating a need, undoing a selection and reaching a caregiver.
- 偏瘫、震颤、痉挛或单手操作：给左右手都能按到的大按钮；避免拖拽、长按和双指是唯一操作。验证外接开关、键盘和误触撤销。  
  Hemiparesis, tremor, spasticity and one-handed use: provide large reachable controls for either hand. Offer alternatives to dragging, holds and two-finger gestures. Test switches, keyboard and recovery from accidental taps.
- 低视力、失明、视野缺损或空间忽略：屏幕阅读顺序清楚；关键信息可放大，不只用颜色或只放屏幕一侧。针对视野缺损或忽略需验证，不将界面设置冒充治疗。  
  Low vision, blindness, field loss and spatial neglect: use a clear reading order, allow zoom, and don’t rely on color or one side of the screen for critical information. Test with affected users; don’t claim interface settings treat field loss or neglect.
- 记忆、认知或疲劳：步骤可暂停、继续、检查和回退；用清晰命名和固定位置。吞咽障碍：不要通过普通页面建议个体的饮食等级、药物处理或进食练习。  
  Memory, cognition and fatigue: keep steps stable, resumable and reversible. For dysphagia, a generic interface should not choose food texture, medication handling or a swallowing exercise for the individual.
- 失聪或听力下降：关键信息同时用文字和视觉信号，不只用声音。视频用字幕，考虑经复核的国家通用手语材料；单独检验语言版本与急救辖区。  
  Deafness and hearing loss: provide text and visual signals, not sound alone. Caption video and consider reviewed Chinese national common sign language resources. Verify language and emergency jurisdiction separately.
- 测试系统放大、阅读器、高对比、低网速和离线，覆盖主流安卓设备及用户实际所用读屏器。照护者委托需最小权限、可审计和可撤销；不能默认替代本人选择。  
  Test zoom, screen readers, high contrast, weak connectivity and offline use on the Android devices and assistive tech users have. Caregiver delegation must be scoped, auditable and revocable without overriding the survivor’s choice.
- 无障碍环境建设法第32条区分财政资金建设的服务，与鼓励逐步符合标准的医疗健康网站和应用。核对上线时适用版本，不将WCAG测试写成中国合规认证。  
  Article 32 distinguishes publicly funded services from the encouragement for health websites/apps to meet accessibility standards progressively. Verify which standards apply at launch; a WCAG test is not Chinese compliance certification.
- 截至2026年12月核查，GB/T 37668-2019仍为现行版；GB/T 37668-2026将于2027年2月1日实施。  
  As checked in December 2026, GB/T 37668-2019 remains current; GB/T 37668-2026 is scheduled to take effect February 1, 2027.

**原始来源 / Sources:** [无障碍环境建设法 / China’s barrier-free environment law](https://www.spp.gov.cn/spp/fl/202306/t20230628_618991.shtml) · [国家标准检索：GB/T 37668 / SAMR catalogue: GB/T 37668](https://std.samr.gov.cn/search/stdPage?q=GB%2FT37668) · [WCAG 2.2 / WCAG 2.2](https://www.w3.org/TR/WCAG22/) · [W3C 认知与学习无障碍设计指南 / W3C cognitive and learning accessibility patterns](https://www.w3.org/TR/coga-usable/)

## 6. 可复用工具与原型 / Reusable tools and prototypes

先选能减少重复工作的工具；代码、设计、权重、数据与临床证据分开核查。  
Reuse tools where they save work; assess code, designs, model weights, datasets and evidence separately.

- 无障碍：用 axe-core 找自动可检测问题，再由读屏、开关、键盘和实际使用者检验。  
  Accessibility: use axe-core for detectable failures, then check manually using screen readers, switches, a keyboard and real users.
- 互操作：用 Synthea 的虚构FHIR记录验证导入导出；和医院核对本地字段、值域、术语与接口，参考卫健委WS/T标准。不是中国医院的真实数据或通用认证。  
  Interoperability: test import/export with fictional Synthea FHIR records. Agree on local fields, codes and interfaces with the hospital using NHC standards. It is not real Chinese clinical data or universal conformance.
- AI：CMExam 和 CMB 用于早期中文文本回归，不用于批准临床功能。MONAI用于医学影像研究；单独核查模型和训练数据的授权。  
  AI: CMExam and CMB are early Chinese text baselines only. MONAI is for imaging research here. Verify rights to weights and training data separately.
- 硬件：低力触发开关可以借鉴 Light Proximity Switch；OpenBCI 是科研比较对象，不用于诊疗或治疗。  
  Hardware: the Light Proximity Switch can inform low-force computer access; OpenBCI is a research comparison, not diagnostic or therapeutic equipment.

**原始来源 / Sources:** [axe-core 无障碍测试 / axe-core accessibility testing](https://github.com/dequelabs/axe-core) · [Synthea 虚构健康记录 / Synthea synthetic health records](https://synthetichealth.github.io/synthea/) · [卫健委 WS/T 数据元和代码标准 / NHC WS/T data elements and value sets](https://wsbz.nhc.gov.cn/wsbzw/article/7/2023/10/409002818aac250b018b5f46522b001f.html) · [CMExam 中文医学题库研究 / CMExam Chinese medical exam research](https://github.com/williamliujl/CMExam) · [CMB 中文医学基准 / CMB Chinese medical benchmark](https://github.com/FreedomIntelligence/CMB) · [MONAI 影像研究代码 / MONAI imaging research code](https://github.com/Project-MONAI/MONAI) · [低力触发接近开关设计 / Light Proximity Switch design](https://github.com/makersmakingchange/Light-Proximity-Switch) · [OpenBCI 非医疗用途声明 / OpenBCI non-medical-use notice](https://docs.openbci.com/FAQ/Liability/)

## 上线检查 / Release handoff

- [ ] 产品负责人 / Product owner: intended use, prohibited claims, locale/jurisdiction, feature limits, latest authority decision or written classification opinion when applicable.
- [ ] 临床负责人 / Clinical lead: high-risk cases reviewed; escalation, monitoring, stop rules, on-call owner; ethics approvals if required.
- [ ] 隐私负责人 / Privacy lead: processor map, retention and deletion, no hidden AI/log transfers, consent and impact assessments if applicable.
- [ ] 无障碍负责人 / Accessibility lead: keyboard, screen reader, no-audio use, one-handed use, zoom and recovery from mistakes, tested with paid/consenting participants where possible.
- [ ] 硬件负责人 / Hardware lead: documented hazard analysis, fixtures, configuration, service manual, failure behavior and review evidence; never use a prototype as an emergency or patient-care device.
- [ ] 发布负责人 / Release owner: versioned evidence, contact route, rollback and publicly readable limitations.

Issue reports must use synthetic or permission-cleared non-sensitive evidence. No patient records, photographs, voice samples, IDs or private contact details in GitHub issues.

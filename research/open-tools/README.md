# 开源工具与可审阅项目 / Open tools and inspectable projects

下面是开发与研究组件，不是获批卒中设备。本地化、临床证据与开源许可分开记录。 / These are development and research components, not cleared stroke devices. Localization, clinical evidence and licensing are separate checks.

| 方向 / Track | 工具 / Tool | 范围 / Origin or language | 许可说明 / License note | 用途与局限 / Use and boundary |
| --- | --- | --- | --- | --- |
| signal | [BrainFlow](https://github.com/brainflow-dev/brainflow) | 国际 / International | MIT core per upstream; separate third-party notices | 信号采集 SDK / Biosignal SDK; not a diagnostic tool |
| signal | [MNE-Python](https://github.com/mne-tools/mne-python) | 国际 / International | BSD-3-Clause | 研究分析与复现 / Research analysis; no device approval |
| movement | [OpenSim Core](https://github.com/opensim-org/opensim-core) | 国际 / International | Apache-2.0 | 运动生物力学仿真 / Biomechanics and simulation; validate models separately |
| movement | [OpenCap](https://github.com/opencap-org/opencap-core) | 国际 / International | Component terms; verify exact release before use | 处理流程；云端服务与源码不同 / Processing pipeline; service and source rights differ |
| movement | [MediaPipe](https://github.com/google-ai-edge/mediapipe) | 国际 / International | Apache-2.0 repository; verify model terms | 姿态或手部感知原型 / Camera-based hand or pose research, not exercise clearance |
| robotics | [ROS 2](https://github.com/ros2/ros2) | 国际 / International | Meta-repository; per package | 机器人软件生态 / Robotics tooling, not a safety controller |
| communication | [Cboard](https://github.com/cboard-org/cboard) | 国际 / International | GPL v3 as upstream states; symbols/voices separate | 辅助沟通软件；普通话语音、符号和卒中适配需核验 / AAC; verify Mandarin voices, symbols and stroke fit |
| rehab-learning | [RehabTrainerHub](https://github.com/ian030590/RehabTrainerHub) | 繁体中文与英文 / Traditional Chinese and English | AGPL-3.0-only for original source; other assets not inferred | 居家活动档案与游戏，非卒中临床验证 / Browser practice archive; not clinical proof |
| accessible-input | [Open Wobble Switch](https://github.com/makersmakingchange/Open-Wobble-Switch) | 加拿大 / Canada | Check design and documentation license per artifact | 非紧急辅助输入 / Accessible input, not an emergency alarm |
| education | [Awesome EEG Learning](https://github.com/ZHMM1216/awesome-eeg-learning) | 简体中文 / Simplified Chinese | MIT repository; referenced datasets have independent terms | 中文教育线索 / Educational examples; no clinical performance claim |

**待核验 / Leads under review.** [REHAB source repo](https://github.com/zzzzz-123/REHAB) describes movement classification; software license is not confirmed, and [its proposed ScienceDB link](https://www.scidb.cn/en/s/YrUnie) was not independently readable in this pass. Do not label it open source or treat that record as verified or clinically validated. [Neurovascular research platform](https://www.stroke.ac.cn/) is an accessible landing page, but operator identity, patient-data access terms, and reuse have not been confirmed; do not access restricted records, register or send patient data. Gitee, OSHWHub, ScienceDB, ModelScope, ChiCTR, SinoMed and CNKI are discovery channels, not blanket licenses.

[中文入口](README.zh-CN.md) · [研究数据 / Datasets](../datasets/README.md) · [BCI guardrails](../../hardware/bci/README.md)

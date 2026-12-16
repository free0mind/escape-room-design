# 使用指南与工具参考

**对应协议：0.4 讨论稿** · 2026-10-31

[中文版协议](agreement.zh.md) · [仓库接入说明](repository-adoption.zh.md) · [配置模板](repository-config.template.zh.md) · [English guide](usage.en.md) · [文件索引](README.md)

本指南说明采用方式、结算示例和可选工具，不增加协议义务，也不替代正式条款。示例中的金额、权重和技术选型均不构成未填写参数的默认值。

新建或接入仓库时，应将所采用版本的协议全文与本仓库的采用配置一并附带，具体见[仓库创建与接入说明](repository-adoption.zh.md)。此项要求由[第8条a款](agreement.zh.md#clause-8-a)规定；配置模板仍须填写并完成有效接受。

## 1. 建议采用流程

1. 阅读[正式条款及附录 A](agreement.zh.md#license-terms)，填写收益阈值 T、净收入核算、结算、通知、法域和必要的语言规则。
2. 整理本作品上下文，固定作品标识、版本和清单。取得第三方材料的必要授权。
3. 查看全部直接父作品的挂载许可、继承条件及行为记录。只要一个父作品要求单级挂载，新作品就必须为受限叶子；不能通过自己的多级挂载设置解除这一限制。
4. 取得并接受各父作品完整协议、参数及有效继承条件；无需获取全部上下文。核验所使用素材的授权和版本，并检查各父节点授权地域的交集。可在授权范围内修改上下文；差异较小时建议设为受限叶子。
5. 完成无环、挂载、继承条件、授权及参数核验，再登记引用关系。创建方与接收方分别核验；批量或并发登记也须保证提交后的整体图无环。
6. 明确本节点要求后代采用的比例 r、直接父节点比例快照及有效权重。向上比例 q 取直接父节点中的最高值，只扣除一次分成池；本节点 r 不得低于 q。
7. 持续记录本作品相关净收入及收到的子节点分成，按有效权重结算。累计计费收入 R 首次达到或超过 T 时，通知全部直接父节点所有人并启动协商。
8. 在行为记录公开必要信息；无法公示的子节点事项，与每个直接父节点单独商议保密披露并保存完整记录。未解决时按原权重结算；新方案仅向后生效。4 个月届满仍无一致方案，进入自该时点起算的 1 年违规整改窗口；届满仍未解决，按协议下架或转为免费。

本目录提供的是协议草案与辅助材料，未部署登记服务、校验器或收款系统。下面的命令是使用示例，未替使用人安装软件、创建密钥或执行上链。

## 2. 结算与挂载示例

### 单路径递归

A 为根，B 引用 A，C 引用 B，比例均为 10%。假设 C 有 100 元相关外部净收入，各节点没有其他收入：

| 节点 | 本层计费收入 | 向父节点支付 | 本层留存 |
| --- | ---: | ---: | ---: |
| C | 100 元 | 10 元给 B | 90 元 |
| B | 收到 C 的 10 元 | 1 元给 A | 9 元 |
| A | 收到 B 的 1 元 | 0 元 | 1 元 |

这里的“留存”只表示扣除本层向上分成后的余额，不另行假设税务处理。

### 多父节点

C 引用 A、B，父节点要求的比例分别为 10% 和 20%，有效权重分别为 60% 和 40%。当 C 的计费收入为 1,000 元：

- q = max(10%, 20%) = 20%，向上分成池为 200 元。
- A 获得 120 元，B 获得 80 元，C 留存 800 元。B 虽设定 20% 的 r，但实际获得收入的 8%；r 参与确定分成池比例，不是各父节点的最低保证比例。
- C 为其直接子节点设定的 r 至少为 20%。A、B 收到分成后，仍按各自父节点关系继续结算。

### 单级挂载与作品拆分

只要 A 要求单级挂载，引用 A 的 C 就必须为受限叶子，即使它同时引用允许多级挂载的 B。C 仍需就自身相关收入向 A、B 分成，但不能再被 D 用作创作引用来源，也不接收后续子节点分成。

若拆分前后总收入、q 以及分配给某父作品的有效权重 w 均相同，则该父作品所得均为 q × w × 总收入。拆成十个叶子本身不改变结果；只保持 q 相同而改变 w，不能保证同一父作品收益不变。引用自有作品、增加父节点或拆分作品，本身不等于违规。

## 3. 权重的人工指定与辅助计算

权重必须非负且合计为 100%。以下方法只是提案工具；阈值前的自主决定、阈值后的全体直接父节点所有人同意，以及有效继承条件，仍按协议执行。

| 方法 | 如何生成建议 | 适用边界 |
| --- | --- | --- |
| 人工指定 | 为每个父作品分配百分比，或分配总计 100 分后换算；附贡献说明与依据 | 可以协商，不要求等权；保留提案版本与有效时间 |
| 使用记录评分 | 对约定的素材使用量、关键角色、结构贡献等打分，合成非负分数 s；总分大于 0 时，以 w = s / Σs 归一化 | 计量单位与合成办法须先说清；文件数、时长、token 数不自动等于创作价值 |
| 留一消融或上下文归因 | 在约定模型、提示、随机种子和评价任务下，比较保留或移除某父作品时的结果差异 | 结果依赖任务和模型，多模态与不可替代素材需要另行评价 |
| Shapley 类估值 | 对不同父作品组合的边际贡献取平均，或用抽样近似 | 父节点多时计算成本高；效用函数和样本选择会影响结果 |

若出现负分、总分为零或结果无法复现，应披露情况并协商处理，不自动按等权、零权重或某个未约定规则结算。对同一权利人或同一来源进行归组，可以作为自愿提案，但不因节点数量多就强制合并或认定作弊。

可参考的研究实现：

- [ContextCite](https://github.com/MadryLab/context-cite) 与[论文](https://arxiv.org/html/2409.00729v2)：面向语言模型文本上下文归因，可辅助形成证据，不能直接视为已同意的收益权重，也不代表已验证多模态估值。
- [DataShapley](https://github.com/amiratag/DataShapley) 与[论文](https://proceedings.mlr.press/v97/ghorbani19c.html)：训练数据估值研究，不能直接等同于作品引用分成；仓库包含旧研究依赖，采用前需适配和核验。

## 4. 上下文打包、来源和完整性

| 工具或标准 | 用途 | 使用时需区分的事项 |
| --- | --- | --- |
| [RO-Crate / ro-crate-py](https://github.com/ResearchObject/ro-crate-py) | 描述文件、作者、工作流及关联元数据 | 描述远程 URL 不代表已下载；协议不要求获取全部父作品上下文 |
| [BagIt / bagit-python](https://github.com/LibraryOfCongress/bagit-python) | 打包文件、生成校验清单并验证完整性 | 在目录副本上操作；打包会调整目录结构 |
| [W3C PROV-O](https://www.w3.org/TR/prov-o/) | 表达实体、活动、作者及衍生关系 | 来源关系模型不自动执行挂载和分成规则 |
| [C2PA / c2pa-rs](https://github.com/contentauth/c2pa-rs) | 为支持的媒体格式记录来源和签名信息 | 不能独自证明版权、事实真实性或整个上下文集合已获取 |

BagIt 命令示例：

```bash
python3 -m pip install bagit
python3 -m bagit --sha256 ./context-package-copy
python3 -m bagit --validate ./context-package-copy
```

如选择打包，可对实际提供的最终包进行完整校验并核对其清单。完整性校验不证明使用人阅读或理解了所有内容，也不替代授权核验。

## 5. 签署、引用图与同步

### 签署确切版本

[Minisign](https://github.com/jedisct1/minisign) 可以签署最终登记文件：

```bash
minisign -G
minisign -S -m work-manifest.json
minisign -Vm work-manifest.json -p minisign.pub
```

先补全文件，再由相应主体签署；私钥自行保管。保留可信公钥与主体权限的对应记录、原文件和签名。文件改变后，旧签名不覆盖新版本。

### 无环与挂载检查

[NetworkX 的 is_directed_acyclic_graph](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.dag.is_directed_acyclic_graph.html) 可检查有向图是否无环。

引用边方向为“子节点 → 父节点”。协议语义上的受限叶子可以有向父节点的边，但不得被其他作品作为父节点引用。无环检查还须与挂载限制、条件继承、版本、同意及提交一致性检查配合，单一函数不能完成全部准入验证。

### 分发与同步

普通数据库、签名文件、Git 仓库、公开登记页或平台接口均可使用。[IPFS Kubo](https://github.com/ipfs/kubo) 是可选分发方式；持续可获取需另行安排[固定保存与保存服务](https://docs.ipfs.tech/how-to/pin-files/)。

[区块链及智能合约](https://ethereum.org/developers/docs/intro-to-ethereum/#what-are-smart-contracts) 可以作为可选存证与结算技术，不是许可成立的必要条件。即使选择广播，接收方仍需独立验证；不可访问的哈希不能代替应保存并向相关父节点提供的实质商议记录。

## 6. 登记信息示例

以下为可复制到独立文件的 JSON 示例，而非强制 schema。比例采用万分位、权重采用百万份，仅是本示例的存储选择；协议不强制该精度。

两个父节点的比例为 10% 与 20%，权重为 60% 与 40%，子节点 r 为 20%。阈值、授权证据、通知和结算等仍为空，`example_only: true` 表示此记录不能直接作为已经完成采用的证明。应分别记录父节点自身的挂载模式和子作品因父条件产生的受限状态，不能用本地模式覆盖后者。

```json
{
  "example_only": true,
  "agreement": {
    "title": "人工智能二次创作上下文集合许可与收益分配协议",
    "version": "0.4-draft",
    "adoption_parameters_completed": false,
    "acceptance_evidence": null,
    "prevailing_language": null,
    "license_text_file": "licenses/ai-context/agreement.zh.md",
    "repository_adoption_file": "WORK-ADOPTION.md"
  },
  "work": {
    "id": "urn:example:child-work",
    "version": "1",
    "title": "待填写作品名称",
    "owner_id": "urn:example:creator",
    "owner_authorization_evidence": null,
    "context_manifest": "context-manifest.json",
    "context_manifest_sha256": null,
    "license_and_inherited_terms_acceptance_evidence": [],
    "authorized_territories": null,
    "context_difference_assessment": null
  },
  "mount": {
    "mode_for_direct_children": "multi_level",
    "terminal_due_to_parent_conditions": false,
    "inherited_conditions": [],
    "local_additional_conditions": []
  },
  "parents": [
    {
      "id": "urn:example:parent-a",
      "version": "1",
      "owner_id": "urn:example:owner-a",
      "accepted_terms_sha256": null,
      "mount_mode_snapshot": "multi_level",
      "royalty_rate_bps_snapshot": 1000,
      "weight_parts": 600000
    },
    {
      "id": "urn:example:parent-b",
      "version": "1",
      "owner_id": "urn:example:owner-b",
      "accepted_terms_sha256": null,
      "mount_mode_snapshot": "multi_level",
      "royalty_rate_bps_snapshot": 2000,
      "weight_parts": 400000
    }
  ],
  "royalties": {
    "rate_denominator": 10000,
    "rate_requested_from_direct_children_bps": 2000,
    "weight_denominator": 1000000,
    "weight_method": "creator_proposal",
    "weight_proposal_version": "1",
    "effective_at": null,
    "net_income_policy": null,
    "settlement_policy": null
  },
  "governance": {
    "revenue_threshold_amount": null,
    "revenue_threshold_currency": null,
    "revenue_threshold_basis": "cumulative_related_external_net_income_plus_received_child_shares_before_upstream_deduction",
    "consent_scope": "direct_parent_owners",
    "negotiation_window_calendar_months": 4,
    "violation_window_calendar_years": 1,
    "violation_clock_starts": "initial_negotiation_window_end",
    "interim_settlement": "previous_effective_weights",
    "new_scheme_effect": "prospective_only",
    "verified_notice_policy": null,
    "time_zone_and_deadline_policy": null,
    "behavior_record_url": null,
    "governing_law_and_dispute_policy": null
  },
  "recording": {
    "backend": "signed_registry",
    "blockchain_required": false,
    "optional_blockchain_reference": null,
    "graph_validation_evidence": null,
    "receiver_validation_evidence": null
  }
}
```

实际实施还应能关联完整上下文清单、逐项继承条件、各父节点行为记录、提案版本、有效通知和接受证据。示例字段不是已部署系统的接口承诺。

## 7. 中英文术语对照

| 中文 | English |
| --- | --- |
| 作品／完整上下文集合 | Work / complete context collection |
| 创作引用 | Reference |
| 父节点／子节点／祖先节点 | Parent Node / Child Node / Ancestor Node |
| 受限叶子 | Restricted Leaf |
| 单级挂载／多级挂载 | Single-Level Mounting / Multi-Level Mounting |
| 本层计费收入 | Assessable Income |
| 权重 | Weights |
| 默认同意 | Deemed Consent |
| 违规整改窗口 | Remediation Period |
| 采用声明／继承条件 | Adoption Statement / Inherited Conditions |

## 8. 文本与采用说明

会计基准参见 IFRS 基金会的[国际财务报告准则与各法域采用说明](https://www.ifrs.org/use-around-the-world/adoption-and-copyright/)及适用时的 [IFRS 15 收入准则](https://www.ifrs.org/issued-standards/list-of-standards/ifrs-15-revenue-from-contracts-with-customers/)。具体分成基数、收入分摊及披露方式仍须按协议约定，并遵守当地强制规则。

本协议按[CC 英文法律文本](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en)和[中文法律文本](https://creativecommons.org/licenses/by-sa/4.0/legalcode.zh-hans)常见的摘要、分级条款形式编排。它保留独立的收费和治理规则，不是 CC 许可；名称与标识边界见[CC 官方说明](https://creativecommons.org/faq/#can-i-change-the-license-terms-or-conditions)。

采用时应核对所选法域对通知、沉默意思表示、持续义务及收入约定的要求。例如，[中国《民法典》第140条](https://www.lbca.gov.cn/page120?article_id=217)对沉默作为意思表示设有适用条件；本示例未因此选定中国法为适用法。是否符合“开源”定义也应与具体文本分别判断，参见[OSI 开源定义](https://opensource.org/osd)。

外部工具分别适用其自身许可。算法分数、签名、哈希或链上记录各有证明范围，不能自动证明授权、收入完整性或权重公平。

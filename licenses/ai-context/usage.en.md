# Usage Guide and Tool References

**Corresponding License: Version 0.4 Draft** · 31 October 2026

[English License](agreement.en.md) · [Repository adoption](repository-adoption.en.md) · [Configuration template](repository-config.template.en.md) · [中文版指南](usage.zh.md) · [Document index](README.md)

This guide explains adoption, settlement examples, and optional tools. It adds no obligations and does not replace the License Terms. Example amounts, Weights, and technologies do not supply defaults for uncompleted adoption parameters.

When creating or adopting a repository, include the full adopted License and that repository's adoption configuration. See the [repository creation and adoption guide](repository-adoption.en.md). This requirement is established by [Section 8(a)](agreement.en.md#clause-8-a); a template still requires completion and valid acceptance.

## 1. Suggested Adoption Process

1. Read the [License Terms and Appendix A](agreement.en.md#license-terms). Complete the income threshold T, net-income accounting, settlement, notices, jurisdiction, and any required language rule.
2. Organize this Work’s context and fix its identifier, version, and manifest. Obtain necessary permissions for third-party materials.
3. Review every direct Parent Work's mounting permissions, Inherited Conditions, and Behavior Records. If any parent requires Single-Level Mounting, the new Work must be a Restricted Leaf; its own Multi-Level Mounting setting cannot remove that restriction.
4. Obtain and accept each Parent Work’s full License, parameters, and effective Inherited Conditions; acquiring all context is unnecessary. Check permissions and versions for materials used and the intersection of authorized parent territories. Context may be modified within the grant; a Restricted Leaf is recommended when the difference is small.
5. Check acyclicity, mounting permissions, Inherited Conditions, authority, and parameters before registering references. The creator and receiver each validate independently; batch and concurrent admissions must also leave the committed graph acyclic.
6. Specify the node's rate r requested from its children, direct-parent rate snapshots, and effective Weights. The upstream rate q is the highest direct-parent rate and produces one deduction pool; the node's own r must be at least q.
7. Record net income related to this Work and received Child Node payments, and settle using effective Weights. When cumulative Assessable Income R first reaches or exceeds T, notify every direct Parent Node owner and initiate consultation.
8. Disclose necessary information in Behavior Records; separately consult each direct parent about confidential disclosure for Child Node matters that cannot be published, and retain complete records. Continue settlement under previous Weights while unresolved; a new arrangement applies prospectively. If there is no unanimous arrangement after 4 months, a separate 1-year Remediation Period begins at that expiry. If unresolved at its end, take down the Work or convert it to free availability as provided in the License.

This directory supplies a draft License and supporting materials. It does not deploy a registry, validator, or payment system. The commands below are examples; no software installation, key generation, or blockchain transaction has been performed for the user.

## 2. Settlement and Mounting Examples

### A Single Reference Path

A is a root, B references A, and C references B. All rates are 10%. Suppose C has 100 currency units of related External Net Income and the nodes have no other income:

| Node | Assessable Income at this node | Upstream payment | Amount retained |
| --- | ---: | ---: | ---: |
| C | 100 | 10 to B | 90 |
| B | 10 received from C | 1 to A | 9 |
| A | 1 received from B | 0 | 1 |

“Retained” means the balance after the current node's upstream deduction; it makes no separate assumption about tax treatment.

### Multiple Parent Nodes

C references A and B. Their required rates are 10% and 20%, and their effective Weights are 60% and 40%. For 1,000 units of C's Assessable Income:

- q = max(10%, 20%) = 20%, creating one upstream pool of 200.
- A receives 120, B receives 80, and C retains 800. Although B sets r at 20%, B actually receives 8% of income: r contributes to the pool rate, not an individual parent’s guaranteed minimum.
- C's own rate r requested from its direct children must be at least 20%. A and B continue settling received payments through their own parent relationships.

### Single-Level Mounting and Work Splitting

If A requires Single-Level Mounting, C must be a Restricted Leaf even if it also references B, which allows Multi-Level Mounting. C still shares its own related income with A and B, but D cannot use C as a creative Reference source, and C receives no subsequent Child Node payments.

If total income, q, and the effective Weight w for a particular Parent Work remain the same, that parent receives q × w × total income whether the income comes from one leaf or ten. Keeping q unchanged while changing w does not guarantee the same payment to a particular parent. Referencing one's own Works, adding parents, or splitting Works is not itself non-compliance.

## 3. Manual Weights and Computational Aids

Weights must be non-negative and total 100%. These methods only help prepare proposals. The License still governs autonomy before the threshold, consent from every direct Parent Node owner afterwards, and applicable Inherited Conditions.

| Method | How to produce a suggestion | Limits |
| --- | --- | --- |
| Manual allocation | Allocate percentages to Parent Works, or assign a total of 100 points and convert; attach reasons and evidence | Negotiable, without a requirement for equal Weights; retain the proposal version and effective time |
| Usage-record scoring | Score agreed factors such as material use, key characters, and structural contribution; combine non-negative scores s and, when their sum is positive, normalize as w = s / Σs | Define units and aggregation first; file counts, duration, and token counts do not automatically measure creative value |
| Leave-one-out ablation or context attribution | Compare results with and without a Parent Work using agreed models, prompts, random seeds, and evaluation tasks | Results depend on the task and model; multimodal or irreplaceable materials require separate evaluation |
| Shapley-style valuation | Average marginal contributions across combinations of Parent Works, or approximate by sampling | Computational cost grows with the number of parents; the utility function and sampling affect results |

Disclose negative scores, zero totals, and results that cannot be reproduced, then agree how to handle them. Do not automatically settle by equal Weights, zero Weights, or another unagreed rule. Grouping Works by owner or source may be a voluntary proposal; node count alone does not mandate grouping or establish cheating.

Research implementations include:

- [ContextCite](https://github.com/MadryLab/context-cite) and its [paper](https://arxiv.org/html/2409.00729v2): language-model text-context attribution that may support evidence. Its scores are not agreed revenue Weights and do not establish validated multimodal valuation.
- [DataShapley](https://github.com/amiratag/DataShapley) and its [paper](https://proceedings.mlr.press/v97/ghorbani19c.html): training-data valuation research, rather than a ready-made Work-reference royalty system. The repository includes older research dependencies that need adaptation and verification.

## 4. Context Packaging, Provenance, and Integrity

| Tool or standard | Purpose | Distinction to retain |
| --- | --- | --- |
| [RO-Crate / ro-crate-py](https://github.com/ResearchObject/ro-crate-py) | Describe files, authors, workflows, and related metadata | Describing a remote URL does not download it; the License does not require acquisition of all parent context |
| [BagIt / bagit-python](https://github.com/LibraryOfCongress/bagit-python) | Package files, generate checksum manifests, and verify integrity | Operate on a copy because bag creation changes the directory layout |
| [W3C PROV-O](https://www.w3.org/TR/prov-o/) | Express entities, activities, agents, and derivations | A provenance model does not itself enforce mounting or payment rules |
| [C2PA / c2pa-rs](https://github.com/contentauth/c2pa-rs) | Record provenance and signatures for supported media formats | It cannot alone establish copyright, factual truth, or acquisition of the entire context collection |

Example BagIt commands:

```bash
python3 -m pip install bagit
python3 -m bagit --sha256 ./context-package-copy
python3 -m bagit --validate ./context-package-copy
```

If packaging is chosen, validate the final package and check its manifest. Integrity checks do not establish that the user read or understood all content, and do not replace permission checks.

## 5. Signatures, Reference Graphs, and Synchronization

### Sign an Exact Version

[Minisign](https://github.com/jedisct1/minisign) can sign the final registration file:

```bash
minisign -G
minisign -S -m work-manifest.json
minisign -Vm work-manifest.json -p minisign.pub
```

Complete the file before the relevant party signs it; retain private keys securely. Preserve the trusted public-key-to-party authority record, original file, and signature. A signature on an old file does not cover a changed version.

### Check Acyclicity and Mounting

[NetworkX's is_directed_acyclic_graph](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.dag.is_directed_acyclic_graph.html) checks whether a directed graph is acyclic.

Reference edges point from child to parent. A Restricted Leaf in this License may have edges to its own parents, but may not be referenced as a parent by another Work. Combine acyclicity checks with mounting, inheritance, version, consent, and commit-consistency checks; one graph function does not implement the entire admission process.

### Distribute and Synchronize

Ordinary databases, signed files, Git repositories, public registry pages, and platform APIs may be used. [IPFS Kubo](https://github.com/ipfs/kubo) is an optional distribution mechanism; continued availability requires a separate [pinning and retention arrangement](https://docs.ipfs.tech/how-to/pin-files/).

[Blockchains and smart contracts](https://ethereum.org/developers/docs/intro-to-ethereum/#what-are-smart-contracts) are optional recording and settlement technologies, not a condition of the License taking effect. A receiver must still validate independently if broadcasting is chosen. An inaccessible hash cannot replace substantive consultation records that must be retained and provided to relevant parents.

## 6. Example Registration Record

The following JSON may be copied into a separate file. It is an example, not a mandatory schema. Rates use basis points and Weights use millionths only as example storage choices; the License does not prescribe that precision.

The parent rates are 10% and 20%, their Weights are 60% and 40%, and the child's own r is 20%. The threshold, authority evidence, notice arrangements, and settlement policy remain uncompleted. The flag `example_only: true` means the record is not evidence of completed adoption. Record parents' own mounting modes separately from the child's restricted status inherited from parent conditions; a local mode cannot override that restriction.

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

An implementation should also link complete context manifests, individual Inherited Conditions, each parent's Behavior Records, proposal versions, and valid notice and acceptance evidence. These example fields are not an interface commitment by a deployed system.

## 7. Bilingual Terminology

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

## 8. Presentation and Adoption Notes

For the accounting baseline, see the IFRS Foundation’s [standards and jurisdictional adoption guidance](https://www.ifrs.org/use-around-the-world/adoption-and-copyright/) and, where applicable, [IFRS 15 on revenue](https://www.ifrs.org/issued-standards/list-of-standards/ifrs-15-revenue-from-contracts-with-customers/). The sharing base, income allocation, and disclosure arrangements still require agreement under this License and compliance with mandatory local rules.

The License follows the familiar summary and hierarchical clause presentation of the [CC English legal text](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en) and [Chinese legal text](https://creativecommons.org/licenses/by-sa/4.0/legalcode.zh-hans). It retains independent payment and governance rules and is not a CC license; see [CC's official guidance on changes and labeling](https://creativecommons.org/faq/#can-i-change-the-license-terms-or-conditions).

Check the chosen jurisdiction's rules on notice, silence as assent, continuing obligations, and income arrangements. For example, [Article 140 of China's Civil Code](https://www.lbca.gov.cn/page120?article_id=217) sets conditions for treating silence as an expression of intent; this example does not select Chinese governing law. Assess any claim to meet an “open source” definition separately against the actual terms; see the [OSI Open Source Definition](https://opensource.org/osd).

External tools retain their own licenses. Algorithmic scores, signatures, hashes, and blockchain records each have a limited evidentiary scope; none automatically establishes permission, complete income reporting, or fair Weights.

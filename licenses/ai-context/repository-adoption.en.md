# Repository Creation and Adoption Guide

**Corresponding License: Version 0.4 Draft** · 31 October 2026

[English License](agreement.en.md) · [Configuration template](repository-config.template.en.md) · [中文版](repository-adoption.zh.md) · [Tools guide](usage.en.md)

## 1. Adoption Requirements

When a new, existing, or derivative repository hosts Works under this License, [Section 8(a)](agreement.en.md#clause-8-a) requires:

1. **Including the full adopted version of the License in the repository**, including its terms and appendix. A website link, repository URL, or summary alone is insufficient.
2. **Providing repository adoption configuration** that identifies the covered Works and content, mounting restrictions, sharing rates, Parent Nodes and Weights, Inherited Conditions, and other Appendix A parameters.

The License records the common rules; repository configuration records the particular Work's adoption parameters and effective Additional Conditions. Configuration cannot weaken inherited restrictions or rewrite the License's acyclicity, rate floors, recursive sharing, or consultation process. An uncompleted template, missing necessary parameters, or incomplete acceptance must be marked “pending configuration / acceptance,” rather than presented as completed adoption.

This guide explains the repository-provision requirement in the License Terms. The filenames and layout below are recommendations. Another layout may be used if the full text, configuration, and corresponding Work versions remain clearly identifiable.

## 2. Recommended File Layout

```text
repository/
├── README.md
├── WORK-ADOPTION.md
├── licenses/
│   └── ai-context/
│       ├── agreement.zh.md
│       ├── agreement.en.md
│       └── ... accompanying Markdown guides and templates
└── ... Work context and existing files
```

- Copying this License directory's Markdown files into `licenses/ai-context/` preserves the accompanying navigation. At minimum, include the full version and language actually adopted. If navigation needs adjustment, change links without rewriting the terms.
- Copy the [English configuration template](repository-config.template.en.md) to `WORK-ADOPTION.md` at the repository root and complete it. The [Chinese template](repository-config.template.zh.md) is also available.
- Identify the License, adoption configuration, and complete context in the repository README. Retain existing software `LICENSE` files as applicable, and identify which permissions apply to each part.
- This configuration does not automatically license third-party software, models, fonts, or materials. Identify their separate conditions in the scope statement and context manifest.
- Include the full License and matching configuration when distributing the relevant repository version or its packaged copies.

A repository may contain multiple Works and is not automatically one protocol node. Works may have separate identifiers, context manifests, and adoption configurations, with a root index mapping them. If the whole context collection is registered as one Work, state that scope. A mirror or ordinary Git fork does not automatically create a creative Reference node merely through copying; apply the License's Reference definition to the actual conduct.

## 3. Creating a New Repository

1. Define the Work's scope, identifier, version, Licensor, and payment recipient, and assemble its context manifest.
2. Include the full License and complete a copy of `WORK-ADOPTION.md`.
3. If there are no creative References, state “no Parent Nodes”; upstream rate q is 0. The Licensor must still specify the Work's own r requested from its children; 10% is recommended.
4. If there are Parent Works, obtain and accept their complete Licenses, parameters, and effective Inherited Conditions; check authorized territories and mounting, record parent rate snapshots and Weights, then complete acyclicity validation and registration.
5. Complete the threshold, net-income policy, settlement, notices, Behavior Records, and dispute parameters. Retain valid acceptance evidence before confirming adoption status and effective time.
6. Link the License, configuration, Work version, and registration record in the release.

## 4. Existing and Derivative Repositories

For an existing repository, identify the content and version you are authorized to place under this License, retaining earlier permissions and third-party notices. Adding a file does not relicense another rights holder's content or impose new conditions retrospectively on established References.

When creating a new Derivative Work from a parent repository, include the License and establish **configuration for the new Work itself**. Do not use the parent's unchanged configuration as the new Work's Adoption Statement, or simply substitute the parent's parents for the new Work's actual parents. Register actual References and retain all applicable Inherited Conditions.

Changes to Parent Nodes, context versions, mounting settings, r, or Weights require a new configuration version and effective record, with relevant authorization, acyclicity checks, and applicable consultation. Do not overwrite earlier configurations or settlement history. On and after reaching the threshold, new weight arrangements require every direct Parent Node owner's agreement; previous Weights continue until the new arrangement becomes effective.

## 5. Key Configuration Fields

| Field | How to complete it |
| --- | --- |
| License and content scope | License version and in-repository full-text path, Work identifier and version, covered context, and separately licensed content |
| Mounting mode for children | Choose Single-Level or Multi-Level Mounting; Single-Level Mounting requires direct children to become Restricted Leaves that cannot serve as further creative Reference sources |
| This Work's Restricted Leaf status | Determine it from parent conditions and record the source; it must be “yes” if any direct parent requires Single-Level Mounting |
| This Work's own rate r | Rate requested from direct children, between 0 and 100%; 10% is recommended, subject to the highest direct-parent r as a minimum |
| Current upstream rate q | Calculate it as the highest direct-parent r rather than choosing it independently; 0 without parents |
| Parents and effective Weights | Record identifiers, versions, owners, accepted terms, rate snapshots, mounting conditions, Weights, notices, and Behavior Record access |
| Inherited and Additional Conditions | Record origins, content, scope, and reporting methods separately; “none” for local additions does not erase Inherited Conditions |
| Income and governance | Specify T and currency, deductions, settlement, notices, and records without hidden monetary or accounting defaults |

A Restricted Leaf cannot gain permission to be referenced by choosing Multi-Level Mounting locally. Its stated r does not authorize children, and its own related commercial net income remains subject to upstream sharing.

For example, if parents A and B have r of 10% and 20%, this Work's q is 20% and its own r must be at least 20%. With Weights of 60% and 40%, Assessable Income of 1,000 creates a single pool of 200, paying A 120 and B 80.

## 6. Example README Statement

Use this snippet after completing configuration and acceptance, replacing the placeholders:

```markdown
## Work License and Adoption Configuration

[Specify the covered content] in this repository is licensed under Version 0.4 Draft of the Context Collection License for AI Derivative Creation and Revenue Sharing.

- [Full License](licenses/ai-context/agreement.en.md)
- [Repository adoption configuration](WORK-ADOPTION.md)
- Complete context: [specify repository path or accessible location]
- Work identifier and version: [complete]
- Configuration version and effective time: [complete]

Mounting restrictions, sharing rates, Parent Node Weights, Inherited Conditions, and accounting are governed by the effective configuration for the corresponding Work version.
Separately licensed code, models, and materials retain the permissions identified in the configuration.
```

## 7. Before Release

- The full License is accessible in the repository and relevant release copies, matching the configuration version.
- Content scope, Work version, authorized territories, and context manifest are clear; complete Parent Work Licenses and applicable Inherited Conditions have been obtained and accepted.
- Parent registration is complete, acyclicity and mounting checks pass, and Inherited Conditions have no unresolved conflict.
- r satisfies parent rate floors, and q is calculated correctly. Parent Weights are non-negative and sum to 100%; without parents, mark Weights not applicable.
- Necessary parameters, including T and currency, net-income accounting, settlement, notices, records, and responsibility for expiry actions, are determined.
- Required consent and acceptance evidence exist, with clear status and effective time. A pending template is not labeled completed adoption.
- The README or equivalent entry locates the full License, effective configuration, and context. Changes retain history so later References can obtain the correct version.

Wallets, tokens, and blockchain broadcasting are not required. Ordinary files, Git, databases, or another verifiable registry may be used. A receiver must still validate independently if broadcasting is chosen.

Reference: [GitHub's official guidance on repository license files and README notices](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository). The layout above is this License's recommendation and does not depend on GitHub.

# Repository Work Adoption Configuration

**Template status: pending configuration; this is not an effective Adoption Statement.**

Copy this file to `WORK-ADOPTION.md` in the target repository, replace every “[complete]” and selection, and remove this template note. The guide may be retained at `licenses/ai-context/repository-adoption.en.md`. Mark adoption completed and state an effective time only after configuration and valid acceptance evidence are complete. Required parameters must not remain blank or be treated as zero.

## 1. Configuration and License

| Field | Repository arrangement |
| --- | --- |
| Adoption status | Pending configuration / pending acceptance / adopted [select] |
| Configuration version | [complete] |
| Effective time and time zone | [complete; explicitly record if not effective] |
| License title | Context Collection License for AI Derivative Creation and Revenue Sharing |
| Adopted License version | 0.4-draft [replace if a different version is actually adopted] |
| In-repository full License path | `licenses/ai-context/agreement.en.md` [specify actual path] |
| Corresponding Chinese text path | `licenses/ai-context/agreement.zh.md` [specify actual path if included] |
| Language rule | [complete; explicitly state “no prevailing language agreed” if applicable] |
| Repository URL | [complete] |
| Corresponding Work release reference and registration | [complete with a locatable version reference and record access] |
| Content covered by this configuration | [specify directories, files, context collection, or another clear scope; do not presume authority over all content] |
| Index of other Work configurations | [complete; mark not applicable if only this Work is hosted] |

## 2. Work and Authorized Parties

| Field | Repository arrangement |
| --- | --- |
| Work identifier, title, and version | [complete] |
| Licensor / rights holder | [complete with verifiable party identifiers] |
| Creator | [complete] |
| Authorized representative and authority evidence | [complete; state if no representative] |
| Payment recipient and settlement contact | [complete with verifiable information and agreed channels] |
| Authorized countries and territories and intersection of parent grants | [list; unlisted or ineligible territories are not authorized] |
| Authorized uses, duration, and exclusive or non-exclusive grant | [complete] |
| Third-party and separately licensed content | [identify content, authority, and license locations; state “none” if applicable] |

A branch name alone does not identify a specific Work version. Hosting location or maintainer identity does not itself establish authority over all files.

## 3. Complete Context

Full manifest location: [identify this section or an in-repository manifest].

| Content identifier or path | Version | Required / optional | File count or collection scope | Agreed integrity information |
| --- | --- | --- | --- | --- |
| [complete] | [complete] | [select] | [complete] | [specify agreed algorithm, checksum, or manifest location] |

A referencing party must obtain and accept the full License and applicable Inherited Conditions; acquisition of all context is not required. Access and authorization arrangements for materials used: [complete]. Context may be modified within the grant; a Restricted Leaf is recommended where the difference is small.

## 4. Mounting Restrictions and This Work's Rate

| Field | Repository arrangement |
| --- | --- |
| Mounting mode for this Work's direct children | [choose Single-Level `single_level` or Multi-Level `multi_level`] |
| Whether this Work is a Restricted Leaf | [yes / no, validated against parent conditions] |
| Source of Restricted Leaf conditions | [identify Parent Work, version, and terms; state “none” if applicable] |
| This Work's own rate r requested from direct children | [specify a rate from 0 to 100%; 10% recommended, subject to parent rate floors] |
| Current upstream payment rate q | [highest direct-parent r; 0 without parents] |
| Rate snapshots, versions, and effective records | [complete; explicitly state if there are no parent snapshots] |

If any direct parent requires Single-Level Mounting, this Work must be a Restricted Leaf. It cannot serve as a further creative Reference source or receive Child Node payments, but still shares its own related net income upstream. Local mounting settings and r cannot remove that restriction. Otherwise, the Single-Level / Multi-Level setting governs this Work's direct children.

## 5. Direct Parents and Weights

Parent status: [state “no Parent Nodes” or “the following direct Parent Nodes”; without parents, remove placeholder rows and mark weight fields not applicable].

| Parent Work identifier | Version | Owner and representative | Parent r snapshot | Effective Weight | Mounting mode | Terms and Behavior Record access |
| --- | --- | --- | --- | --- | --- | --- |
| [complete] | [complete] | [complete] | [complete] | [complete] | [complete] | [complete] |

For each parent, also link the accepted complete License and configuration versions, authorization evidence for materials used, Inherited Conditions, verifiable notice channel, and necessary authority and consent evidence. These may be linked attachments.

| Field | Repository arrangement |
| --- | --- |
| Weight determination method and reasons | [specify creator determination / agreed proposal; optional algorithm and report] |
| Current weight arrangement version and effective time | [complete] |
| Authority or consultation basis for current Weights | [record threshold status and applicable decision / consent evidence] |
| Reference admission, acyclicity, and mounting validation records | [complete; without parents, state the new root's registration status] |

With parents, Weights must be non-negative and total 100%. Deduct q once to form a pool and divide it by Weights. This Work's own r must be at least q. A parent’s r contributes to the pool rate rather than guaranteeing its individual return; its actual share of this node’s income is q × its Weight, subject to any effectively accepted minimum. Omitting actual parents does not remove Reference obligations.

## 6. Inherited and Local Additional Conditions

### Inherited Conditions

| Originating Work and version | Specific terms and content | Covered parties and scope | Reporting method and recipient | Further inheritance |
| --- | --- | --- | --- | --- |
| [complete; explicitly state “none” only if applicable] | [complete] | [complete] | [complete] | [complete] |

### This Work's Additional Conditions

| Condition identifier and content | Covered parties and scope | Reporting content, schedule, and method | Further inheritance |
| --- | --- | --- | --- |
| [complete; explicitly state “none” if no local additions] | [complete] | [complete] | [complete] |

No local additions does not erase Inherited Conditions. References cannot be marked validated while a material conflict between parent conditions remains unresolved. Additional Conditions cannot unilaterally change accepted References retrospectively.

## 7. Income Accounting and Settlement

| Field | Repository arrangement |
| --- | --- |
| Cumulative Assessable Income threshold T | [specify amount] |
| Threshold currency and cross-currency accumulation | [complete] |
| Identifying related external income | [specify related sales, licensing, advertising, sponsorship, and other categories] |
| Applicable IFRS version, mandatory local rules, and recognition-to-cash reconciliation | [complete] |
| Mixed-income allocation and settlement timing | [complete] |
| Allowable costs and taxes | [specify deductions and evidence; state if none are deductible] |
| Refunds, negative net income, and period adjustments | [complete] |
| Recording Child Node payments and preventing duplicate entries | [specify method] |
| Income reporting and settlement periods | [complete] |
| Payment methods, exchange rates, and rounding | [complete] |
| Accounting evidence and agreed verification | [complete] |

Fixed accounting basis: Assessable Income comprises creator-attributable External Net Income related to this Work plus received Child Node payments. External Net Income is calculated before the current upstream deduction. Unrelated personal or project income is excluded. Cumulative R uses the same assessable basis; R equal to or greater than T triggers consultation. A blank T means neither zero nor infinity.

## 8. Notices, Behavior Records, and Required Action

| Field | Repository arrangement |
| --- | --- |
| Valid notice channel and delivery standard for each direct parent | [complete] |
| Public access to necessary information, complete-proposal delivery, and response channel | [complete] |
| Common time zone, consultation start, and end-of-month rules | [complete] |
| This Work's Behavior Record location and maintainer | [complete] |
| Linking each parent's Behavior Records | [specify method; without parents, mark not applicable] |
| Separate confidential consultation, disclosure, and verification with each direct parent for non-public matters | [complete] |
| Retention and appended corrections for substantive communications, attachments, objections, and consent | [complete] |
| Export and continuing-access arrangements | [complete] |
| Registration and receiver validation method | [complete; blockchain is optional] |
| Parties and channels responsible for takedown or free-availability actions | [complete] |
| Handling remaining related income after expiry | [complete; without a valid arrangement, apply the License's takedown requirement] |

Fixed governance rules: weight arrangements on and after reaching the threshold require every direct Parent Node owner's consent. Non-response may constitute Deemed Consent only under the License's prerequisites, including prior acceptance, complete valid notice, and a full opportunity to respond. Consultation lasts 4 months; if unresolved, a separate 1-year Remediation Period starts at its end, totaling approximately 16 months at most. Previous effective Weights continue in the meantime, and a new arrangement applies prospectively. If unresolved at expiry, take down the Work or validly convert it to free availability under the License. Local configuration cannot extend fixed deadlines or waive accrued income obligations.

## 9. Jurisdiction, Acceptance, and Effectiveness

| Field | Repository arrangement |
| --- | --- |
| Governing law and dispute-resolution body | [complete] |
| Licensor or representative confirmation | [specify party, authority, confirmation method, evidence, and date] |
| Accepting party or representative confirmation | [specify party, authority, confirmation method, evidence, and date] |
| Accepted License, Work, and configuration versions | [identify the exact corresponding versions] |
| Prior acceptance evidence for the Deemed Consent procedure | [record necessary participants' evidence; non-response alone is insufficient] |
| Valid adoption / Reference registration and confirmation status | [complete] |

Adoption statement: I, or the entity I represent, confirm that I have the authority needed for this licensing or acceptance act, have received the full License version, complete adoption parameters, and applicable conditions identified above, and agree to its License inheritance, registration, income-reporting, recursive-sharing, consultation, Deemed Consent, disclosure, and expiry obligations.

Copying a template, publishing a repository, or making an ordinary fork does not replace acceptance or the Reference assessment.

## 10. Configuration Change History

| Configuration version | Work version | Changes | Effective time | Authority / consultation evidence and earlier version location |
| --- | --- | --- | --- | --- |
| [complete] | [complete] | [complete] | [complete] | [complete] |

Retain earlier versions and settlement records. Specify effects of rate or permission changes on existing References and obtain necessary authorization. Weight changes on and after reaching the threshold require every direct Parent Node owner's agreement and prospective effect; rewriting configuration must not erase pending objections or history.

# Registry brief for Apply for the Household Support Grant

## 0. Decision summary

**Build inputs recorded for alpha.** Build decisions are scoped to **alpha**. The design hand-off is v1 at **alpha**.

**Target.** Registry Stack **v0.52.0**, source `71ea8a6ab185cdb546abb3f0c28b16bd14c3c336` (S-2).

**Service owner.** Social Protection Agency (SPA) (S-1).

**Alpha boundary.** Local runtime, synthetic data, demo identity and explicitly bounded access. External identity, data sharing and real-world side effects need separately reviewed scope.

## 1. Purpose and scope

The fictional Social Protection Agency (SPA) receives a Household Support Grant application and decides afterwards. The integrated alpha shows a synthetic applicant seeing a verified indicative assessment, filing, and checking the status of the resulting Record. A separate SPA intake officer opens and claims the Casework task tied to that exact Record revision. Award, decline, payout execution and real institutional policy stay outside this proof. [DOCUMENT] S-1 `pages/outcome`, `pages/check`, `pages/confirmation`, `back_office/decide-application` [ASSUMPTION] S-3, D-1, D-2, D-3, D-11

| Product | Responsibility in the proof | Source |
| --- | --- | --- |
| BReg | SPA owns application intake through `apply-for-hsg` and the applicant's own `hsg-application` status. | [PRODUCT] S-3 demo `workspace/records/spa/registry.yaml`, D-4, D-6 |
| Evidence | Local SPA assertion `hsg-assessment` supplies a signed indicative outcome to the host. | [PRODUCT] S-3 demo `workspace/evidence-spa/evidence.yaml`, D-7 |
| Casework | Policy `hsg-intake` version 1 receives a dedicated producer's ReviewRequest after the Record exists. Queue `hsg-intake` supports the officer's open and claim. | [PRODUCT] S-3 demo `workspace/casework/casework.yaml`, D-2, D-10 |
| App Kit | The host uses the citizen's access for intake and status, its own scoped credentials for fact edit and case handoff, and the signed-in officer's Casework profile for staff work. | [PRODUCT] S-3 demo `host/src/hsg.ts` for the citizen flow and fact edit. [ASSUMPTION] S-3 for case handoff and the staff journey, D-2, D-6, D-13 |

Use the authored synthetic demo workspace with local fixtures. That workspace is unpublished and sits outside this repository. The `workspace/`, `host/` and `runtime/` paths cited with S-3 are relative to it and record what the authoring team inspected there. Verify those claims again in the workspace you build from. Broader register adoption needs the separately supplied PublicSchema population-register workspace and its identifier and address changes. Assisted digital, correction and survey journeys, programme switches, notifications, payout provider calls, and production identity or roles are excluded. The v1 hand-off remains the design evidence for those branches. [DOCUMENT] S-1 [ASSUMPTION] S-3, D-5, D-8, D-9, D-11, D-13

## 2. People

| Person or service | Acts for | Authority in this proof |
| --- | --- | --- |
| Synthetic applicant | Self | Citizen credential under `citizen-self`, with a verified `person_reference` claim for the applicant's own rows. |
| App Kit fact editor | SPA's intake host | Separate service token with `spa:hsg:apply` and `benefit-application` for `hsg-applications`. Its authority is for the Action's facts only. |
| App Kit household reader | SPA's intake host | Separate service token with `spa:households:read` and `benefit-application` for `hsg-households`, from the same host client as the fact editor. It reads the signed-in applicant's surveyed household and writes nothing. |
| App Kit people reader | SPA's intake host | Separate population register credential with `kestria:people:benefit` and `benefit-application` for `hsg-people`. It reads names and places for the signed-in applicant and their household and writes nothing. |
| SPA Evidence | Synthetic SPA source | The `hsg-assessment` definition, its source mapping and signing authority. The host requests the outcome for the verified applicant. |
| `spa-intake` producer | SPA's intake host | Casework `spa-intake-requester`, scope `casework:spa:request`, trusted for `spa-hsg` and `hsg-intake`. |
| SPA intake officer | SPA's staffed queue | A distinct authenticated human in the `hsg-intake` queue's staff directory with `spa-intake-officer` and `casework:spa:intake`. The stage excludes its initiator. |
| Casework administrator | SPA's Casework setup | A human credential with `casework:admin` under Casework's `administrator` access profile. Before the run it creates team `hsg-intake-team` for the `hsg-intake` queue, with the intake officer as staff and itself as supervisor. The open and claim journey does not use it. |
| Unrelated test identities | Self | A second citizen has their own `person_reference`. A separate unrelated staff identity has no standing in the `hsg-intake` queue. |

Profile and scope names come from the synthetic demo authoring. Real staff responsibilities, separation of duties and review decisions remain with SPA (D-2). [PRODUCT] S-3 `workspace/records/spa/registry.yaml`, `workspace/records/population/registry.yaml`, `workspace/casework/casework.yaml`, `host/src/hsg.ts`, `runtime/casework/directory.sh` [ASSUMPTION] S-3, D-6, D-10

## 3. Records

### `hsg-application`

One BReg Record on `hsg-applications` means SPA received a synthetic application. BReg generates the `HSG-` reference at application, sets the intake status to `received` and links the exact Record from the applied Proposal. The citizen receipt shows the Record's reference and status. The status lookup also shows the existing payout route label. [PRODUCT] S-3 `workspace/records/spa/registry.yaml`, `host/src/hsg.ts`, D-4, D-12

Keep the draft's authored synthetic inputs and validation. Citizen inputs are `applicant-uin`, `recipient-uin`, `payout-route`, optional `payout-phone` and `reported-changes`, and `declaration`. The host fills only `household-number`, `applicant-member` and `recipient-member`. The register retains the authored application fields. Staff receive the Casework projection below. [PRODUCT] S-3 `workspace/records/spa/registry.yaml`, D-6, D-10, D-11

### Casework subject and snapshot

The native ReviewRequest binds `subject.source` to `spa-hsg`, `subject.type` to `hsg-application`, and `subject.id` and `subject.version` to the exact BReg Record ID and revision read after application. The Casework policy's closed submitted context is exactly `{reference, status}`, carrying the Record's HSG reference and `received`. Use the `sha256:` digest of the canonical JSON snapshot for `subject.digest`, following the pinned licensing example. Household, person and payment details and Evidence bytes stay outside that projection. Casework carries the subject binding alongside the task. [PRODUCT] S-2 `docs/site/src/content/docs/reference/apis/registry-casework.mdx`, `products/platform/examples/licensing/dev-journeys.yaml` and S-3 `workspace/casework/casework.yaml` [ASSUMPTION] S-3 for the handoff from the created Record, D-2, D-10

## 4. Requests and lifecycle

### `apply-for-hsg`

The applicant Starts the Proposal as `citizen-self`. The host uses the verified session and proposal just started for that session to Get and Edit the three register facts through `hsg-applications`. The applicant Submits as the owner. BReg's scripted Action and commit guards check the declared inputs and target membership, and automatic application creates the intake Record. The Proposal uses `review.type: none`. Recover the applied result link with the citizen's own Proposal read. [PRODUCT] S-3 `workspace/records/spa/registry.yaml`, `host/src/hsg.ts`, D-4, D-6

### `hsg-intake` review

After BReg confirms application, prepare one native `POST /v1/review-requests` for the exact Record binding and submitted snapshot above. Use `spa-intake` and the `hsg-intake` policy. Keep the prepared request body and its `Idempotency-Key` together. A retry sends that same key and body and recovers the same `requestId`. Prove that a repeated send creates one case for the application. Casework delivery and claim leave the BReg submission and its applicant-visible `received` status intact, including when delivery needs recovery. [PRODUCT] S-2 `docs/site/src/content/docs/reference/apis/registry-casework.mdx` [ASSUMPTION] S-3, D-2, D-4, D-10

The officer opens the eligible task and its submitted context, then claims the same task with its observed revision (`If-Match`) and a claim idempotency key. Verify the task ID and the resulting holder. The configured `acknowledged` intake answer is outside the open and claim journey. The proof gives Casework no grant effect, and no approved policy for award or decline. [PRODUCT] S-2 `docs/site/src/content/docs/reference/apis/registry-casework.mdx` and S-3 `workspace/casework/casework.yaml` [ASSUMPTION] S-3, D-2, D-3

## 5. Access and disclosure

| Identity or profile | Operation and boundary |
| --- | --- |
| `citizen-self` | The only profile that Starts `apply-for-hsg`. `party: owner` bounds Proposal Get and Submit. The `hsg-application` target and direct Get/List bound `applicant-uin` to the verified `person_reference` claim. `reference` is filterable within those rows. The status UI projects only `reference`, `status` and `payoutRoute`, narrower than the profile's Record projection. `apply-for-hsg` also names `household-member` as a second target, with unrestricted rows on both the Action Start grant and the Proposal Get and Submit grant. |
| `hsg-applications` | Separate host service scope `spa:hsg:apply` and purpose `benefit-application`. Get and Edit for `apply-for-hsg` only. A named allow-list confines writes to `household-number`, `applicant-member` and `recipient-member`. The native synthetic service grant spans the Action's target rows, so the host must bind the Edit to the draft it started under the authenticated applicant's authority. Start, Submit, Apply and direct Record reads are outside this grant. |
| `hsg-households` | Separate host service scope `spa:households:read` and purpose `benefit-application`. Lookup of `household` by number, lookup of `household-member` by UIN and list of `household-member` and `programme-enrolment` filtered by household number. Readable fields are named: `number`, `district`, `village`, `last-surveyed` and `registered-person-uin` on `household`, `household-number`, `uin`, `relationship`, `age-at-survey` and `surveyed-name` on `household-member`, and `household-number`, `programme`, `member-uin`, `status` and `since` on `programme-enrolment`. It reads no welfare band and writes nothing. Its rows are unrestricted in BReg, so the host must ask only for the household of the signed-in applicant. |
| `hsg-people` | Population register profile with scope `kestria:people:benefit` and purpose `benefit-application`, behind J-1's confirmed records. Lookup of `person` by UIN only, reading `uin`, `given-name`, `family-name`, `region`, `district` and `village`, with no date of birth or street address. It writes nothing. Its rows are unrestricted, so the host must look up only the signed-in applicant, the members of their surveyed household and the household's registered person. |
| SPA Evidence caller | The host uses the local Evidence-audience credential for `hsg-assessment`. It derives the request's applicant from the session and checks the response signature, audience, request nonce, validity and concept before using the indicative value. SPA Evidence's separate source profile reads the underlying facts. |
| `spa-intake-requester` | Separate Casework credential for producer `spa-intake`, limited as a trusted producer to source `spa-hsg` and policy `hsg-intake`. Submit the closed snapshot from the host with the Record ID, revision and digest. |
| `spa-intake-officer` | Staff profile and `hsg-intake` staffing are both required to open the task/context and claim. Use the officer's own credential. The submitted snapshot supplies the display without delegating BReg authority or forwarding the applicant's token. |

`bregctl check` reports four warnings for unrestricted target rows: the two `household-member` targets on `citizen-self`, and the `hsg-application` and `household-member` targets on `hsg-applications`. The Action's plan writes only the `hsg-application` create, so the `household-member` targets are referenced and never written. At commit the guards require the applicant member's `uin` to equal `applicant-uin`, the recipient member's `uin` to equal `recipient-uin`, both members' `household-number` to equal the `household-number` input, and the recipient's `age-at-survey` to be at least 18. The plan refuses an application without the declaration and a mobile money payout without a phone number. [PRODUCT] S-3 `workspace/records/spa/registry.yaml`, `workspace/records/spa/scripts/apply-for-hsg.rhai`

Use the public BReg and Casework service interfaces with server-side credentials. Test two citizen identities and an unrelated staff identity. BReg owns cross-applicant Record refusal and Casework owns the staff profile and queue check. The trial uses synthetic data while the institutional data, identity and review authorities remain open. [PRODUCT] S-2 `docs/site/src/content/docs/configure/casework-directory.mdx` and S-3 `workspace/records/spa/registry.yaml`, `workspace/records/population/registry.yaml`, `workspace/casework/casework.yaml`, `host/src/hsg.ts` [ASSUMPTION] S-3, D-2, D-6, D-7, D-10

## 6. Apps and journeys

| Journey ID | Person | Trigger and action | Confirmed outcome | Source |
| --- | --- | --- | --- | --- |
| J-1 | Applicant | Sign in as a demo citizen, use confirmed records and the signed indicative `hsg-assessment` outcome, confirm the declaration and submit. | Confirm the applied BReg Record's generated HSG reference and show `received`. | [DOCUMENT] S-1 `pages/notice`, `pages/outcome`, `pages/declaration`, `pages/check`, `pages/confirmation`. [PRODUCT] S-3 `host/src/hsg.ts`, D-3, D-4, D-7 |
| J-2 | Applicant | Enter the HSG reference on the App Kit status path. BReg filters in the admitted own rows. | Read the same reference, `received` and the existing payout route label. The second citizen gets the same unavailable response for that reference as for a well-formed unknown reference. | [PRODUCT] S-3 `host/src/hsg.ts`, `workspace/records/spa/registry.yaml`, D-6, D-10, D-12 |
| J-3 | SPA intake officer | After J-1 and the producer's native handoff, open and claim the task through the App Kit staff queue. | The task refers to the same BReg Record ID and revision and shows the same HSG reference and status. A read-back shows this officer holds the task. Unrelated staff cannot open, read the context or claim it. | [PRODUCT] S-3 `workspace/casework/casework.yaml`. [ASSUMPTION] S-3 for the integrated runtime journey, D-2, D-10 |

**Integration proof to run (D-13).** Use two citizens, a distinct staffed SPA officer and an unrelated staff identity. Trace the applicant's Start, host fact Edit, applicant Submit, applied Record and verified Evidence outcome. Compare the Record binding, reference and status to the Casework receipt and the task's closed `{reference, status}` context. Replay a Casework create with the same key and body and assert the same request ID. Reopen the applicant status after claim and verify it still reads `received`. Check both refusal paths and verify they disclose no case context or foreign status. A Casework outage or uncertain receipt must leave the citizen able to read their BReg receipt and recover the same case request. [ASSUMPTION] S-3

**Interface evidence.** SPA's registry and Evidence definition and the citizen host flow were inspected in the demo authoring sources listed above. The Casework authoring check accepted the policy and snapshot through the v0.52.0 CLI. The native delivery, joined browser flow, staff queue seating and refusal checks still need runtime verification on the matched App Kit and Stack. [PRODUCT] S-3, D-13

## 7. Decision log

| ID | Decision | Status | Source | Owner | Review trigger | Affects |
| --- | --- | --- | --- | --- | --- | --- |
| D-1 | Scope all reads and writes to synthetic intake and staff demonstration. Obtain SPA's purpose and legal basis for each real use before enabling it. | proposed | [DOCUMENT] S-1 `pages/notice`, `open_items/oi-11`, `open_items/oi-15`, `open_items/oi-31`; [ASSUMPTION] S-3 | Service policy lead | Before using real data or approving declaration wording | S-1 `gaps/1` |
| D-2 | Use the authored Casework intake officer and dedicated SPA producer for open and claim of the same case. Real maker, checker, reviewer and decision authority require SPA confirmation. | proposed | [DOCUMENT] S-1 `back_office/decide-application`; [PRODUCT] S-3 `workspace/casework/casework.yaml`; [ASSUMPTION] S-3 | SPA operations lead | When a staffed runtime is verified or before modelling a real review or decision | S-1 `gaps/2` |
| D-3 | Present the verified synthetic Evidence result as indicative and end the staff journey at claim. Award, decline, outcomes after intake and the effective-dated eligibility policy stay with SPA. | proposed | [DOCUMENT] S-1 `questions/hsg-assessment`, `open_items/oi-10`, `open_items/oi-22`; [PRODUCT] S-3 `workspace/evidence-spa/evidence.yaml` | Service policy lead | Before enabling adjudication or treating the assessment as a service decision | S-1 `gaps/3` |
| D-4 | BReg captures an owned Proposal and creates the received Record. The applicant can reopen receipt status independently of Casework. Decide official retention, deletion and review lifecycle before retaining real cases. | proposed | [PRODUCT] S-3 `workspace/records/spa/registry.yaml`, `host/src/hsg.ts`; [ASSUMPTION] S-3 | SPA records owner | Before retaining real applications or changing intake status from a review result | S-1 `gaps/4` |
| D-5 | Keep survey, corrections, appeal and reconsideration routes outside the integrated proof. SPA supplies the routes and responsible offices. | deferred | [DOCUMENT] S-1 `pages/outcome`, `back_office/change-payout-at-csc`; [ASSUMPTION] S-3 | SPA operations lead | Before bringing those routes into scope or deciding real applications | S-1 `gaps/5` |
| D-6 | Use the verified synthetic person reference for application rows and an owner-bound applicant Proposal. Bind the service fact edit to the authenticated applicant's draft and the native case to the exact resulting Record ID and revision. | proposed | [PRODUCT] S-3 `workspace/records/spa/registry.yaml`, `host/src/hsg.ts`; [ASSUMPTION] S-3 | Identity integration owner | Before real identity matching or changing the host's draft authority | S-1 `gaps/6` |
| D-7 | Use SPA's signed synthetic hsg-assessment and display only its verified indicative value. Settle approved issuers, minimum projection, fallback and freshness rules for real source use. | proposed | [DOCUMENT] S-1 `questions/hsg-assessment`, `open_items/oi-13`; [PRODUCT] S-3 `workspace/evidence-spa/evidence.yaml`, `host/src/hsg.ts` | Data and evidence owner | Before admitting a real Evidence issuer or fact source | S-1 `gaps/7` |
| D-8 | The applicant acts for themselves in the proof. The service owner must establish how intermediary authority starts, is checked and ends before adding assisted filing. | excluded | [DOCUMENT] S-1 `open_items/oi-45`; [ASSUMPTION] S-3 | Service policy lead | When the assisted journey enters scope | S-1 `gaps/8` |
| D-9 | Use App Kit's receipt and own-row status. Leave SMS and other notifications to a later delivery decision. | deferred | [DOCUMENT] S-1 `back_office/confirmation-text`, `back_office/registered-person-text`, `open_items/oi-28`; [ASSUMPTION] S-3 | SPA communications lead | Before connecting any external delivery channel | S-1 `gaps/9` |
| D-10 | Trace the native receipt and claim with the Casework subject binding and a closed reference and status snapshot. Verify cross-citizen and unrelated staff refusal. SPA must confirm audit readers and data access visibility before real use. | proposed | [PRODUCT] S-2 `docs/site/src/content/docs/reference/apis/registry-casework.mdx`, S-3 `workspace/casework/casework.yaml`; [ASSUMPTION] S-3 | SPA privacy lead | Before admitting another queue, expanding the snapshot or using personal data | S-1 `gaps/10` |
| D-11 | Preserve synthetic intake details and the displayed payout route label. Exclude payment effects, a payout provider and any grant disbursement or change. | excluded | [DOCUMENT] S-1 `back_office/monthly-payout`, `open_items/oi-40`; [PRODUCT] S-3 `host/src/hsg.ts`; [ASSUMPTION] S-3 | SPA payments lead | Before adding a payout provider or any payment action | S-1 `gaps/11` |
| D-12 | Show the BReg-generated HSG reference and intake status to its owner. Decide any separately issued receipt or verification service with the adopter. | proposed | [DOCUMENT] S-1 `pages/confirmation`; [PRODUCT] S-3 `host/src/hsg.ts` | SPA service owner | When the service needs a separately issued or verifiable output | S-1 `gaps/12` |
| D-13 | Use the local synthetic Registry Stack and App Kit workspace for the pilot. Verify accepted product configuration, host and client compatibility, identity separation, and the three integrated journeys before reporting runtime success. | proposed | [PRODUCT] S-2 `docs/site/src/content/docs/configure/run-a-project-with-rstack-dev.mdx`; [ASSUMPTION] S-3 | Integration lead | Before claiming integration proof or exposing a real service | S-1 `gaps/13` |

### Phase requirements and design evidence

| Gap | Decision | Hand-off evidence (S-1) | Trust boundary | Alpha | Beta | Live |
| --- | --- | --- | --- | --- | --- | --- |
| Purpose and legal basis | D-1 | `designed`. The notice gives the purpose and says the lookup is public task, not consent. Still tagged for policy. `pages/notice`, `open_items/oi-11` | yes | Default purpose | Purpose stated for each use of data | Legal basis cited for each use of data |
| Who decides, and staff roles | D-2 | `default`. The design names SPA and CSC officers but no staff roles or maker and checker. Starter roles. `back_office/decide-application` | yes | Starter roles | The service's real roles | Maker and checker verified |
| Decision rules | D-3 | `designed`. The service sheet gives the eligibility rules. The prototype only reads the assessment, so alpha runs a simplified rule. `questions/hsg-assessment`, `sources/service_sheet` | yes | Simplified rules | Exact rules | Versioned and effective-dated rules |
| Record life cycle | D-4 | `default`. The four assessment outcomes and a survey request are described. No application statuses, validity or retention. Starter statuses. | no | Starter statuses | Statuses and validity | Retention and deletion |
| Appeals and corrections | D-5 | `designed`. A household can ask for a new survey visit, and a wrong name or account is fixed at a CSC or the provider. No formal reconsideration route. `pages/outcome`, `back_office/change-payout-at-csc` | yes | None, shown in the phase banner | A route exists | Required |
| Identifiers and matching | D-6 | `designed`. The person is matched by the KestriaID sign-in. Without one, the village committee confirms the household. Synthetic identifiers at alpha. `questions/has-kestria-id`, `back_office/village-committee-check` | yes | Synthetic identifiers | The real identifier scheme | Rules for no match and for duplicates |
| Evidence details | D-7 | `designed`. Every known fact names its register and a fallback. How recent a fact must be is not stated, except the 3-year survey rule. `questions/address`, `questions/household`, `questions/programmes` | yes | Lookup | How recent a fact must be | Fallback when the source is unavailable |
| Acting for someone else | D-8 | `open`. Authorised intermediaries are in the service sheet but not modelled in this prototype. Out of scope at alpha. `open_items/oi-45` | yes | Out of scope | Answered if in scope | Required where assisted digital applies |
| Notifications | D-9 | `designed`. Text messages with fixed rules (no amount, outcome or link, ends with the PIN warning) and an HSG reference. `back_office/confirmation-text`, `back_office/registered-person-text` | no | None | Channel | Wording reviewed |
| Audit and access for the person | D-10 | `designed`. The person can see every lookup under "Who has used my data". Who reads the audit is not stated. `pages/notice` | yes | Audit on | Who reads the audit | The person can see who accessed their data |
| Money | D-11 | `open`. Monthly payout is designed, but the mock has no payout contract. Simulator at alpha. `back_office/monthly-payout`, `open_items/oi-40` | yes | Simulator | Sandbox | Real payment channel |
| What the service issues | D-12 | `default`. The service issues a reference number and a text. No document or credential is designed. Starter default. `pages/confirmation` | no | PDF | As designed | A verification route |
| Runtime | D-13 | `default`. KestriaID level 2 sign-in in the design. Demo identity at alpha. `questions/has-kestria-id` | yes | Local runtime with demo identity | Real identity provider in a test environment | Production hosting |

## 8. Sources and validation

| Ref | Source | Establishes |
| --- | --- | --- |
| S-1 | `service-handoff.yaml` (SHA-256 `5df2a0dfda547e9009e5b13154cd89402edada2f05e747effb6598884169305b`), XStack source `63232ff` | v1 design evidence, including the full questions, pages, back-office work and open items. |
| S-2 | [Registry Stack v0.52.0](https://github.com/registrystack/registry-stack/tree/71ea8a6ab185cdb546abb3f0c28b16bd14c3c336) | The target source for product capabilities. See the selected interfaces in the scope. |
| S-3 | `brief-decisions.yaml` | The scope and gap dispositions authored for this brief. |

The bridge validated the v1 hand-off structure, references and brief decision inputs. Product configuration, product versions on disk, policy authority and runtime behaviour need their own checks.

### Missing design inputs

| Part | Note (S-1) |
| --- | --- |
| form-spec | The paper form SPA/HSG-1 has not been turned into a form spec, so there is no form coverage and form_items is empty. |

## 9. Open questions

No phase blockers in the supplied decisions. Review the design evidence below before expanding scope.

### Unresolved design rows

| Design ref (S-1) | Reason | Owner | Required from | Disposition |
| --- | --- | --- | --- | --- |
| `questions/nearest-csc` | The profile has no list of Citizen Service Centres, so the nearest one has no source to derive it from. | Social Protection Agency (SPA) | beta | open |

### Design questions to verify

The service owner coordinates these questions. D-1 through D-13 name the owners of the corresponding build decisions.

| Design ref (S-1) | Question | Design tags | Triage owner |
| --- | --- | --- | --- |
| `open_items/oi-1` | Kestrian is an invented language and never stands in for translation by real speakers | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-2` | Some text built at runtime may be missed by the Kestrian switcher | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-3` | The Kestrian strings put the page over the 100 KB budget | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-4` | People can find and use the language switcher, including on a shared phone | [VERIFY WITH USERS] | Social Protection Agency (SPA) |
| `open_items/oi-5` | People with a smartphone and a working KestriaID phone can sign in at level 2 and finish in about 10 minutes | [VERIFY WITH USERS] | Social Protection Agency (SPA) |
| `open_items/oi-6` | The start page works as the landing page for a neutral SPA text, and people trust it | [VERIFY WITH USERS] | Social Protection Agency (SPA) |
| `open_items/oi-7` | Asking about KestriaID first does not make people without one feel second-class | [VERIFY WITH USERS] | Social Protection Agency (SPA) |
| `open_items/oi-8` | The no-KestriaID page helps people who are not sure | [VERIFY WITH USERS] | Social Protection Agency (SPA) |
| `open_items/oi-9` | About 10 minutes is realistic for an 11-page happy path | [VERIFY WITH DEPARTMENT] | Social Protection Agency (SPA) |
| `open_items/oi-10` | Showing probably does not create a legal expectation | [VERIFY WITH POLICY] | Social Protection Agency (SPA) |
| `open_items/oi-11` | The lookup is public task and needs a notice, not consent, and every lookup is visible to the person | [VERIFY WITH POLICY] | Social Protection Agency (SPA) |
| `open_items/oi-12` | People read and understand the data-use notice | [VERIFY WITH USERS] | Social Protection Agency (SPA) |
| `open_items/oi-13` | SPA can call its own National Social Registry over the data exchange and a usage record is written for each lookup | [VERIFY WITH PLATFORM] | Social Protection Agency (SPA) |
| `open_items/oi-14` | About 17% of phone numbers on record no longer work, so the number is always confirmed | [VERIFY WITH DATA] | Social Protection Agency (SPA) |
| `open_items/oi-15` | It is lawful to show household members' names, including children, to the applicant | [VERIFY WITH POLICY] | Social Protection Agency (SPA) |
| `open_items/oi-16` | People can tell if the household list is right | [VERIFY WITH USERS] | Social Protection Agency (SPA) |
| `open_items/oi-17` | Saying the household list or district is wrong makes the household need a survey visit | [VERIFY WITH DEPARTMENT] | Social Protection Agency (SPA) |
| `open_items/oi-18` | People report changes honestly and understand the five options | [VERIFY WITH USERS] | Social Protection Agency (SPA) |
| `open_items/oi-19` | An unavailable programmes lookup never blocks an application | [VERIFY WITH DEPARTMENT] | Social Protection Agency (SPA) |
| `open_items/oi-20` | A missing assessment is treated as needing a survey visit | [VERIFY WITH DEPARTMENT] | Social Protection Agency (SPA) |
| `open_items/oi-21` | A probably-not outcome is read as based on the records held, not a final no | [VERIFY WITH USERS] | Social Protection Agency (SPA) |
| `open_items/oi-22` | A not-likely household can only ask for a new survey visit, not apply without one | [VERIFY WITH POLICY] | Social Protection Agency (SPA) |
| `open_items/oi-23` | Other help for a not-likely household is the helpline, the USSD code and a CSC | [VERIFY WITH DEPARTMENT] | Social Protection Agency (SPA) |
| `open_items/oi-24` | Preselecting the applicant as recipient does not push people to name themselves | [VERIFY WITH USERS] | Social Protection Agency (SPA) |
| `open_items/oi-25` | When someone else is the recipient, what the applicant sees and whether that person confirms for themselves | [VERIFY WITH PLATFORM], [VERIFY WITH POLICY] | Social Protection Agency (SPA) |
| `open_items/oi-26` | Before a decision, a level 2 applicant can choose a wallet phone or cash instead of the account found | [VERIFY WITH POLICY] | Social Protection Agency (SPA) |
| `open_items/oi-27` | A wallet can be found from a phone number alone at payout time | [VERIFY WITH PLATFORM] | Social Protection Agency (SPA) |
| `open_items/oi-28` | The wording of the neutral text to the registered person | [VERIFY WITH DEPARTMENT] | Social Protection Agency (SPA) |
| `open_items/oi-29` | Cash voucher number and code sent by text or printed at a CSC | [VERIFY WITH PLATFORM] | Social Protection Agency (SPA) |
| `open_items/oi-30` | The rainy-season note is shown to every household in the affected regions that needs a visit | [VERIFY WITH DEPARTMENT] | Social Protection Agency (SPA) |
| `open_items/oi-31` | The declaration is shown word for word until SPA agrees a reworded version | [VERIFY WITH POLICY] | Social Protection Agency (SPA) |
| `open_items/oi-32` | Age 18 or over is told, not checked, because date of birth is not pulled | [VERIFY WITH POLICY] | Social Protection Agency (SPA) |
| `open_items/oi-33` | The person who looks after the money may not own the phone that gets the texts | [VERIFY WITH USERS] | Social Protection Agency (SPA) |
| `open_items/oi-34` | The page works at 320px and on 2G or 3G within the size budget, not yet measured | [VERIFY WITH DATA] | Social Protection Agency (SPA) |
| `open_items/oi-35` | No Back link on the confirmation page, so nobody sends twice | [VERIFY WITH USERS] | Social Protection Agency (SPA) |
| `open_items/oi-36` | The nearest CSC can be worked out from the district, but the profile has no list of CSCs | [VERIFY WITH DEPARTMENT] | Social Protection Agency (SPA) |
| `open_items/oi-37` | Section tags help people see where they are in a branching journey | [VERIFY WITH USERS] | Social Protection Agency (SPA) |
| `open_items/oi-38` | A grey information line is enough to show a status | [VERIFY WITH USERS] | Social Protection Agency (SPA) |
| `open_items/oi-39` | The USSD code is allowed in copy under the phone number rule | [VERIFY WITH DEPARTMENT] | Social Protection Agency (SPA) |
| `open_items/oi-40` | Payouts have no contract in the mock, so payout pages use fake data | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-41` | The mock shows a consent screen where the service needs a notice | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-42` | The mock always signs in at level 2, so level 3 at a CSC is only described | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-43` | Vell and Sora show a notice. Kestrian is now covered by iteration 4. | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-44` | The payout account comes in the same mock call as other facts, though it comes from the Treasury disbursement service | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-45` | Authorised intermediaries are not modelled, so nothing stops one naming themselves as recipient | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-46` | Changing the recipient or route after a decision is described in text only | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-47` | Privacy, accessibility and find-a-CSC pages are not built | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-48` | No checkbox component | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-49` | No date input | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-50` | No summary list | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-51` | No select | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-52` | No narrow width classes | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-53` | No conditional reveal and no inset text | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-54` | No neutral information notice | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-55` | No multi-language switcher | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-56` | The language switcher is under the 48px target | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-57` | No phase banner | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-58` | Never preselect a radio conflicts with the service sheet's default recipient | [KNOWN GAP] | Social Protection Agency (SPA) |
| `open_items/oi-59` | Simulated platform screens keep the mock's own styling | [KNOWN GAP] | Social Protection Agency (SPA) |

## 10. Production readiness

Use the phase requirements in section 7 and close the questions that affect the proposed build. Before using real records or credentials, verify the reviewed authority, the exact release and the deployed journeys.

## Changelog

Derived from the v1 design hand-off and the alpha scope in S-3 for v0.52.0.

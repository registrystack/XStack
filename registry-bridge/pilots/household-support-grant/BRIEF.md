# Registry brief for Apply for the Household Support Grant

## 0. Decision summary

**Build inputs recorded for alpha.** Build decisions are scoped to **alpha**. The design hand-off is v1 at **alpha**.

**Target.** Registry Stack **v0.52.0**, source `71ea8a6ab185cdb546abb3f0c28b16bd14c3c336` (S-2).

**Service owner.** Social Protection Agency (SPA) (S-1).

**Alpha boundary.** Local runtime, synthetic data, demo identity and explicitly bounded access. External identity, data sharing and real-world side effects need separately reviewed scope.

## 1. Purpose and scope

The Social Protection Agency owns the fictional grant service. Its chosen self-service design ends with SPA receiving an application (`pages/check`, `pages/confirmation`). SPA decides afterwards (`back_office/decide-application`). [DOCUMENT] S-1

**First build (D-1, D-3, D-13).** A local, synthetic App Kit journey for a person with a demo identity applying for their own household. Confirm the fixture's district, show the fixture's indicative result, review the synthetic declaration and record one application for intake. The confirmation shows an application reference. [ASSUMPTION] S-3

| Product | Selection | Interface or boundary |
| --- | --- | --- |
| BReg | Selected | One owned Proposal Action creates an intake Record. The pinned release's `products/breg/examples/minimal/registry.yaml` demonstrates the Action, Proposal and target-grant shape. [PRODUCT] S-2 |
| App Kit | Selected for the portal | Use the owned-request journey pattern in `registry-apps` (J-self-2). The conditional intake page needs an assembled journey if the configured app cannot express it. Verify the App Kit host and client against the v0.52.0 target before runtime use. [ASSUMPTION] S-3 |
| Evidence and Discovery | Deferred | One server-side synthetic fixture supplies the alpha lookup and indicative result. Provider selection and use of live facts stay with D-7. |
| Casework | Deferred | SPA's decision, its queue, staff policy and review authority stay with D-2 and D-3. |
| Messaging, Documents and payout integration | Excluded for this slice | Use the in-app reference. Confirm channels and outputs under D-9, D-11 and D-12. |

**Starter (D-13).** The intended base for population data is a PublicSchema population-register workspace with the service's identifier and address changes supplied and reviewed by its owner. The pinned BReg CLI embeds `minimal-directory` and `facility-registry` (`crates/registry-bregctl/src/starters.rs`). Treat the population workspace and its change set as integration inputs. This alpha intake uses the BReg minimal example as an interface reference and a separate synthetic fixture for displayed facts. [PRODUCT] S-2 [ASSUMPTION] S-3

The no-identity, profile corrections, survey, existing-benefit switch, representation and alternate recipient branches remain design evidence. This slice also excludes field visits, applicant and staff status services, notifications and all payment effects. [DOCUMENT] S-1 [ASSUMPTION] S-3

## 2. People

| ID | Who | Acting for | Identity and profile | Source |
| --- | --- | --- | --- | --- |
| `applicant` | One of two named synthetic applicants | Self | The local development issuer signs a unique `hsg_subject` claim for each. Use the `hsg-applicant` BReg profile and the `registry:hsg:intake` scope in the BReg audience. | [ASSUMPTION] S-3, D-6, D-13 |
| SPA decision-maker | Service's institutional decision owner | SPA | Staff profile and who can decide remain open for a later slice. | [DOCUMENT] S-1 `back_office/decide-application`, D-2 |

The portal host uses the verified applicant session for the BReg call and fixture selection. The subject and staff authority questions return to the service owners in D-2, D-6 and D-8. [ASSUMPTION] S-3

## 3. Records

### `hsg-application`

One Record is a synthetic application received for intake. BReg assigns its Record ID. The Proposal ID is the alpha receipt reference, shown to its owner after successful application of the intake effect. [ASSUMPTION] S-3, D-4, D-12

| Field | Meaning | Required | Source |
| --- | --- | --- | --- |
| `subject-ref` | Opaque synthetic applicant reference from verified session authority | yes | [ASSUMPTION] S-3, D-6 |
| `district` | Confirmed district from the synthetic address fixture | yes | [DOCUMENT] S-1 `questions/address`, D-7 |
| `declaration-confirmed` | The `confirmed` code from the demo declaration step | yes | [DOCUMENT] S-1 `questions/declaration`, D-1 |

Retain only these application fields for the local run. Retention after the alpha is open (D-4). Household member names, phone, welfare band, financial account data and source response bytes are outside the Record and the Action inputs. [ASSUMPTION] S-3

## 4. Requests and lifecycle

### `submit-hsg-application`

Use a BReg Proposal Action with subject input `subject-ref` and a fixed, single create effect for `hsg-application`. Use `review.type: none` with automatic application for intake. BReg stores the draft and applies the create; SPA's eligibility decision stays outside this slice. Use the `start`, `edit` and `submit` operations and the owned `get` read for recovery. [PRODUCT] S-2 `docs/site/src/content/docs/configure/breg-proposals.mdx` [ASSUMPTION] S-3, D-3, D-4, D-6

The only application fields in the draft are `subject-ref`, `district` and `declaration-confirmed`. The host supplies the subject from the verified session. Use a required vocabulary-code input whose sole value is `confirmed`. The alpha input contract must refuse absence or any other value at submission. Authored wording and policy review of the declaration stay with SPA (D-1). [ASSUMPTION] S-3

Draft, submitted and applied are intake states. Display the receipt after BReg confirms the create. On a timeout, recover using the owned Proposal and its state. A retry reuses the same bounded write attempt and Proposal. [PRODUCT] S-2 [ASSUMPTION] S-3, D-4, D-12

## 5. Access and disclosure

| Profile | Grant | Allowed inputs or output | Boundary |
| --- | --- | --- | --- |
| `hsg-applicant` | Action `submit-hsg-application`: `start` | Exactly `subject-ref`, `district`, `declaration-confirmed` | Target `hsg-application`, with `subject-ref` equal to the verified `hsg_subject` claim |
| `hsg-applicant` | Proposals for that Action: `get`, `edit`, `submit` | Explicit readable and writable allow-lists of the same three inputs | `party: owner`. The separate Proposal target also binds `hsg-application.subject-ref` to the `hsg_subject` claim. The submitter must match the Action's subject. |
| BReg application executor | Apply the frozen create from this submitted Proposal | The one declared create effect | BReg's built-in automatic application authority for the exact submission |

For this scope the named applicant profile is admitted by the demo issuer and uses `principalClaim: hsg_subject`. Narrow access to the Action and owned Proposal. Direct Record access, cross-owner access, public lookups and standing staff or machine grants are excluded. The browser holds the app session; the host holds the BReg credential. Route checks supplement the BReg owner, subject and target rules. Test a foreign subject and a foreign Proposal using the second named applicant. [PRODUCT] S-2 `docs/site/src/content/docs/configure/breg-actions.mdx` and `breg-proposals.mdx` [ASSUMPTION] S-3, D-2, D-6, D-10, D-13

## 6. Apps and journeys

| Journey ID | Person | Purpose | Channel | Trigger | Confirmed outcome | Readiness | Source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| J-1 | `applicant` | Submit a synthetic grant application | App Kit self-service | Sign in as a demo applicant linked to an available fixture | See the Proposal's reference after BReg applies the intake create | Scoped for synthetic alpha, runtime proof pending | [DOCUMENT] S-1 `pages/start`, `pages/notice`, `pages/confirm-you`, `pages/outcome`, `pages/declaration`, `pages/check`, `pages/confirmation`; D-1, D-3, D-4, D-7, D-12 |

J-1 reads a local fixture keyed by the verified subject. Show a clearly labelled simulated fact source and indicative result. The applicant confirms the district (`questions/address`), sees the sample outcome (`questions/hsg-assessment`), reviews the answers and confirms the declaration before submitting. A missing session offers sign-in. A missing fixture stops the synthetic path and explains that its alternate route is outside this build. [ASSUMPTION] S-3, D-3, D-6, D-7

For integration proof, run the authored local BReg project with the verified v0.52.0 binaries. Confirm one accepted request and one intake Record, recover the same outcome after retry, refuse a foreign subject at submit, and conceal another applicant's Proposal. Show the exact applied reference in the portal. The extra prototype branches can be inspected in S-1. [ASSUMPTION] S-3, D-4, D-6, D-10, D-13

## 7. Decision log

| ID | Decision | Status | Source | Owner | Review trigger | Affects |
| --- | --- | --- | --- | --- | --- | --- |
| D-1 | Enable the local synthetic intake purpose. Obtain a purpose and legal basis for each real data use before enabling it. | proposed | [DOCUMENT] S-1 `pages/notice`, `open_items/oi-11`, `open_items/oi-15`, `open_items/oi-31`; [ASSUMPTION] S-3 | Service policy lead | Before processing real applications or approving declaration wording | S-1 `gaps/1` |
| D-2 | Alpha grants one self-service role. SPA must name the operational roles, decision authority and separation of duties for any review flow. | deferred | [DOCUMENT] S-1 `back_office/decide-application`; [ASSUMPTION] S-3 | SPA operations lead | When the service owner brings a review policy and staff responsibilities | S-1 `gaps/2` |
| D-3 | Show one fixture result labelled indicative. Confirm the eligibility rule, effective date, treatment of missing facts and who decides before introducing any assessment logic. | proposed | [DOCUMENT] S-1 `questions/hsg-assessment`, `open_items/oi-10`, `open_items/oi-20`, `open_items/oi-22`; [ASSUMPTION] S-3 | Service policy lead | Before enabling an assessment or decision rule | S-1 `gaps/3` |
| D-4 | Use the BReg draft, submitted and applied intake flow in a disposable test run. Work out validity, retention and erasure before retaining applications beyond it. | proposed | [PRODUCT] S-2 `breg-proposals.mdx`; [ASSUMPTION] S-3 | SPA records owner | Before a real pilot or retaining applications | S-1 `gaps/4` |
| D-5 | Defer correction, survey and appeal routes. Show their exclusion in the alpha. SPA must supply the route and responsible office. | deferred | [DOCUMENT] S-1 `pages/outcome`, `back_office/change-payout-at-csc`; [ASSUMPTION] S-3 | SPA operations lead | Before enabling non-happy paths or deciding a real application | S-1 `gaps/5` |
| D-6 | Bind the intake to one verified demo subject. Matching, duplicate resolution and routes without identity stay open for the real service. | proposed | [DOCUMENT] S-1 `questions/has-kestria-id`, `back_office/village-committee-check`; [ASSUMPTION] S-3 | Identity integration owner | When the actual issuer and identifier policy are available | S-1 `gaps/6` |
| D-7 | Use a subject-bound synthetic fixture for v1 known and derived facts in J-1. Provider authority, allowed projection, freshness and outage behaviour need explicit decisions before a real lookup. | proposed | [DOCUMENT] S-1 `questions/address`, `questions/household`, `questions/programmes`, `open_items/oi-13`; [ASSUMPTION] S-3 | Data and evidence owner | Before configuring a real provider or binding the population workspace | S-1 `gaps/7` |
| D-8 | Self-filing only. The service owner must establish how authority for intermediaries is granted, checked and ended before adding assisted filing. | excluded | [DOCUMENT] S-1 `open_items/oi-45`; [ASSUMPTION] S-3 | Service policy lead | When the assisted journey enters scope | S-1 `gaps/8` |
| D-9 | Use the in-app confirmation. Confirm notification destination, who sees it and wording before enabling delivery. | deferred | [DOCUMENT] S-1 `back_office/confirmation-text`, `back_office/registered-person-text`, `open_items/oi-28`; [ASSUMPTION] S-3 | SPA communications lead | Before connecting SMS or another delivery channel | S-1 `gaps/9` |
| D-10 | Keep native BReg mutation audit enabled. Design who can read audit and how the person sees access history before opening those routes. | proposed | [DOCUMENT] S-1 `pages/notice`, `open_items/oi-11`; [PRODUCT] S-2 `breg-actions.mdx`; [ASSUMPTION] S-3 | SPA privacy lead | Before sharing access logs or processing personal data | S-1 `gaps/10` |
| D-11 | Exclude recipient and routing details, providers, simulators and payment effects from J-1. Preserve the payout design for a later review. | excluded | [DOCUMENT] S-1 `back_office/monthly-payout`, `open_items/oi-25`, `open_items/oi-40`; [ASSUMPTION] S-3 | SPA payments lead | Before adding any payout feature or provider | S-1 `gaps/11` |
| D-12 | Show the owner an in-app reference only. Determine any required issue or verification service before adding it. | proposed | [DOCUMENT] S-1 `pages/confirmation`; [ASSUMPTION] S-3 | SPA service owner | When the service needs a separately issued or verifiable output | S-1 `gaps/12` |
| D-13 | Use a local development run for a synthetic BReg project with a demo issuer. The population-register workspace, exact App Kit compatibility and production hosting remain separate decisions. | proposed | [PRODUCT] S-2 `docs/site/src/content/docs/configure/run-a-project-with-rstack-dev.mdx`; [ASSUMPTION] S-3 | Integration lead | Before integrating a population workspace, exposing a service externally or changing identity | S-1 `gaps/13` |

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

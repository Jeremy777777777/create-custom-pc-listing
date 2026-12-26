# Listing workflow execution

FCC research is an independently requested `FCC_LOOKUP_ONLY` task. Follow [standalone FCC / ERP inventory](references/fcc-research-workflow.md). Do not research or store FCC identifiers, candidates, raw serials or lookup evidence in new Listing Research / Draft workbooks. Other product-attribute and serial-first research remains required.

Read [the current execution router](references/current-workflow.md), [SKILL.md](SKILL.md), the applicable seller policy and the exact product's current facts/status. The router owns execution order; series documents own their visual details. Do not reconstruct current behavior from repeated dated amendments or historical product outputs.

## Scope and authority

- Current explicit USER instructions and latest applicable product/slot selection control the requested work. Preserve the selected composition while correcting facts, authentic marks or legibility; do not regress to parameter cards.
- Reuse recorded same-scope authorization. Do not ask again about catalog customization, seller Windows Pro, covered brand authorization, or a replacement/upload the user already requested. Actual style judgment remains the user's.
- Research, full gallery, partial image revision and concept have distinct modes. A one-image request does not require the other ten images locally. Full-series completion still accounts for all eleven.
- Freeze actual stage inputs and permitted changes before image/workbook edits using production_guard.py; retain the digest independently. Preserve observed old Drive bytes separately from newly prepared USER-approved style inputs. Later scope changes use successor stages.
- Preserve unrelated image bytes, facts, workbooks, sharing and history. Workflow maintenance does not regenerate product output.

## Research and copy

- Every product-research run must perform [Best Buy search, cross-validation and supplemental retrieval](references/bestbuy-research.md), including when OEM/ERP facts are already available. Best Buy is medium-priority supporting evidence below matching official/target-linked ERP evidence. Record actual queries, dates, matches/comparisons or no-match/access limits; prior research does not waive this run's search. Pure visual edits without research retain their scope.

- Full new Listing/Excel requests use [the default draft generation entry](references/listing-draft-generation.md): enumerate actual template Definitions, complete independent research and comparative candidates, then run listing_draft.py build/verify for both workbooks and visible recommendations. New full ledgers declare listing_draft_contract_version: 1; production verifies the complete bundle. Do not wait for field-by-field user corrections. Scoped research/image requests remain scoped.

- New Research Review / Listing Draft generation enforces [Value/candidate completeness](references/value-candidate-completeness.md). Every blank formal Value needs a sourced visible candidate or a concrete visible no-candidate disposition and follow-up; plain TBD/empty candidate rows cannot silently pass new generation. Never fabricate a candidate or turn an OEM maximum into exact actual weight.

- Opening visibility is a high-priority user requirement: the strongest supported candidate must appear immediately in the opening Candidate Review and directly in row 6, with its original unit and qualification. A units/schema restriction can withhold machine numeric projection, never hide the review candidate. Follow [Value/candidate completeness](references/value-candidate-completeness.md); preserve formal Value, export and factual gates. Candidate coverage v2 still requires comparative primary/alternative evidence. Update and byte-verify the actual requested product deliverable; a rules-only push is not completion.

- Use [exact-ID ERP lookup](references/erp-internal-id-lookup.md) to establish identity. Research target-linked serial/service tags, official as-built/parts and exact OEM product sources under [the evidence chain](references/evidence-chain-and-deep-research.md) and [research traces](references/research-trace-contract.md). Compare matching FACTORY/CURRENT_UNIT/SOLD_BASE/PLATFORM_CAPABILITY scopes.
- Image-only work reuses verified current facts and researches only missing image-required facts. Keep incomplete, unavailable, conflicting, candidate and verified outcomes distinct. Honest partial review delivery is allowed.
- Apply [customization copy and RAM research](references/customization-options-policy.md): seller-confirmed capacity choices, actual replaceability and exact DDR/LPDDR generation. Numeric attributes remain actual base configuration. Own-brand uses [its separate route](references/megapc-own-brand-mini-pc.md).
- Use [the listing format](references/listing-style-guide.md), fixed seller warranty/disclosure, literal Description HTML and [observed Amazon attribute choices](references/amazon-selection-contract.md). Candidates never enter confirmed customer claims.
- Apply [inch-only dimensions](references/dimension-units.md), [workbook reference/display checks](references/workbook-reference-contract.md), [scoped ledger projection](references/research-ledger-projection.md) and the actual template. Raw serials/private source records stay out of ordinary shared delivery.

## Images

- Before generating new or revised slots, build the [per-image gallery plan](references/listing-gallery-plan.md) using the exact product evidence, this project's configuration and the actual request scope. Feed the selected visual references into the applicable Business, Gaming or Mini PC brief and retain the existing series checks.
- Read the live [Drive 图片索引](references/listing-image-reference-library.md) for each gallery plan and review. If the read or validation fails, stop the affected work and report the error. Only a successful search can establish that no suitable reference exists. Find matches by Business or Gaming, exact computer type and image slot. Rank by target-brand recommendation and retain suitable cross-brand references. Use the target SKU’s real imagery and verified facts for the final image.
- For [batch Amazon reference intake](references/listing-image-reference-library.md#批量收录-amazon-链接), classify each link independently by use, source brand, and computer type. Update only the ASIN folders, 图片索引 and source register in Drive. Preserve each source position in order, reuse the same Drive link for identical images and skip positions already recorded. Intake requires no GitHub lookup, commit or pull request.

- Start with [universal production](references/universal-image-production.md), then only the matching branch listed in the current router. Business, Gaming and Mini PC are distinct visual systems.
- Follow [graphics-first Main Image features](references/main-image-badges.md) for both enhanced angles. Select genuine component or OS badges and original function icons from the shared library. Use short text for exact specifications and when a graphic would be ambiguous.
- For convertible and verified 180° lay-flat laptops, [show the actual hinge position in all three Main Images](references/main-image-badges.md#show-the-laptops-verified-hinge-range). Choose views that make the fold visible at thumbnail size, using the VL-1300 tent pose as a reference for supported 360° products.
- Business MAIN follows [daylight photographic hierarchy](references/business-daylight-enhanced-main.md); supporting images follow [information design](references/business-laptop-information-design.md) and [subject-first actual-view planning](references/business-laptop-reference-adaptation.md). PT01-PT08 use a full front at most once; customized PT05 is product-free.
- Gaming MAIN follows [approved art/brand hierarchy](references/gaming-enhanced-main-approved-layout.md); PT follows [visual explanation](references/gaming-visual-explanation.md). Integrate an original subordinate OEM mark into a meaningful brand/identity/header area, with actual content protection. Run gaming_visual_plan.py before new Gaming PT generation.
- Mini PC uses [M/MG](references/mini-pc-design-system.md). Covered named-game originals follow [their source workflow](references/mini-gaming-real-source-workflow.md). Desktop/AIO keyboard/mouse follow the catalog's actual/representative accessory rule.
- Use accurate source hardware or reference-bound faithful reproduction. Freeze scenes, editable final English text and [original applicable brand assets](references/reusable-brand-assets.md). Inspect actual pixels, views, model match, copy, boundaries and mobile hierarchy.
- New per-image reviews use [scopeVersion 2 dependencies](references/image-review-dependencies.md). Bind shared and this-slot style/recipe plus relevant facts/policy. Carry valid unchanged reviews individually; preserve old records honestly.
- Apply [customer-facing content checks](references/customer-facing-image-content.md) to Business, Gaming, universal option plans, exact rendered copy and listing content. Internal IDs/status/slot labels stay in records.

## Execution and delivery

- New CONNECTOR/LOCAL/BROWSER/MIXED work uses scripts/workflow_run.py. Record real sanitized execution evidence; stage through the actual production contract and existing Drive plan/verify. No invented browser success. Old handoff tools remain legacy-only.
- Use [manual GitHub → Drive synchronization](references/github-drive-sync.md) for workflow changes. Test, commit/push GitHub, then update/archive/read back exact changed Drive files. No automatic snapshot or CURRENT pointer is required for current manual product work.
- Product outputs and evidence go only to the established [Drive role folders](references/google-drive-delivery.md), with [release/privacy/revision checks](references/drive-release-checks.md). Final storage verification does not grant artistic/factual/publication approval.
- Deliver customized OEM images under `02_IMAGES/customization` in the exact product's Drive folder. The original-manufacturer workflow uses `02_IMAGES/brand`. Use the destination from the current upload plan and verify its actual parent chain.
- Use [the dedicated listing-testing Python environment](references/python-jupyter-testing.md); verify it before programmable work. Apply relevant local tests and required CI. Do not modify global/base Python or publish environment binaries.
- Remove only verified task-owned caches. Preserve shared checkouts, active tasks and unique sources. Do not commit business outputs to GitHub or publish automatically to Seller Central.

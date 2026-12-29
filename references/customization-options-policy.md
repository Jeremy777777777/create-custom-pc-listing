# Customization in titles, bullets and descriptions

For **CUSTOMIZED_OEM** listings, use the seller's confirmed choices from 2026-10-29. The [two-field title format](listing-style-guide.md#title) changes only title presentation. Keep the existing wording in Bullet Point and Product Description. The separate [MegaPC own-brand](megapc-own-brand-mini-pc.md) and [PT05 image](universal-customization-image.md) rules remain in effect.

## Required customer copy

Item Name identifies the computer. In Item Highlight, place `MegaPC Customized` once before the RAM and SSD text. Give each capacity its own unit and use compact slashes. Omit `Options` and `(Fixed)` from both title fields.

| Verified configuration | Item Highlight example | Bullet Point and Product Description example |
| --- | --- | --- |
| Replaceable DDR5 | `8GB/16GB/32GB/64GB DDR5 RAM` | `8GB / 16GB / 32GB / 64GB DDR5 RAM Options` |
| Fixed 16GB LPDDR5X | `16GB LPDDR5X` | `16GB LPDDR5X RAM (Fixed)` |
| Fixed 16GB DDR5 | `16GB DDR5` | `16GB DDR5 RAM (Fixed)` |
| SSD for every branch | `512GB/1TB/2TB/4TB SSD` | `512GB / 1TB / 2TB / 4TB SSD Options` |

Choose the RAM branch from verified replaceability and use the exact researched type. When `replaceable` is true, show all four RAM choices with that type. When false, show only installed capacity and type in the title, including fixed LPDDR4, LPDDR4X, LPDDR5, LPDDR5X or soldered DDR at its actual generation. Always include all four SSD choices. A fixed-memory title fragment can read `MegaPC Customized 16GB LPDDR5X, 512GB/1TB/2TB/4TB SSD`.

Explain the available choices in one capacity bullet and one description section. For fixed memory, explain that only the SSD is selectable. Keep five bullet paragraphs with the exact warranty first. Retain literal HTML, the OEM identity, Windows 11 Pro and the final Warranty and Disclosure section in the description.

Each capacity is an alternative configuration. Never imply the choices are all installed or represent a measured maximum. Numeric attributes and `selectedBaseConfiguration` keep the actual sold base values.

## Research before composing

Use the normal official serial/parts/model evidence chain to determine **actual RAM replaceability** and **exact memory family/generation**, preserving DDR4 vs DDR5 and LPDDR4X vs LPDDR5 vs LPDDR5X, etc. Do not infer replaceability solely from a DDR/LPDDR name. Mixed onboard/socket designs require a product-specific whole-memory determination; do not silently advertise replacement of fixed modules. Keep unknown/conflicting hardware research unresolved rather than selecting a branch by guess.

The standard SSD/RAM capacity choices above are SELLER_POLICY, already confirmed in this conversation. They do not need model maximum-capacity research, candidate ranking or per-tier compatibility approval. A published 32GB platform maximum does **not** remove the seller's 64GB RAM option. Preserve any existing maximum field as its own scoped research fact; do not change it to 64GB or use the advertised option as proof of a hardware maximum. Other unrelated technical fields retain their normal research requirements.

Store the result in the existing selected `RAM Memory Installed` fact under `evidence.customization_ram`, without adding workbook columns or a second ledger:

```json
{
  "status": "VERIFIED",
  "replaceable": true,
  "memoryType": "DDR5",
  "replaceabilitySource": "Actual inspected exact-product service manual URL and section",
  "memoryTypeSource": "Actual inspected matching parts/specification URL and section",
  "reviewedDate": "2026-10-29"
}
```

This is an illustrative shape, not evidence for a product. Preserve actual searches, official part references, scope and review dates alongside the existing research_trace. For unresolved research use an honest status/reason/next_action; do not invent the boolean/type or a VERIFIED result. For fixed memory, verify the actual sold capacity as well. Keep detailed type evidence here even if an Amazon closed selection lacks that precise type; reference-only approximations cannot redefine the real type.

## Executable route and compatibility

`product_metadata.listing_view` derives its customization view from the selected ledger and rejects stale or unbound research. `research_export.py --write-workbook --stage LISTING_DRAFT` requires verified RAM research before writing customized listings. Incomplete research can still be delivered as a partial Research Review.

Pass the reviewed `listing_view(product, ledger)[0]` to `customization_title.build_title` for the complete title pair. In `customization_policy.copy_texts`, `titleFragment` supplies only the compact customization text. `bullet` and `descriptionSection` keep their existing explanatory wording. Validate the saved fields against the same evidence, including installed capacities, storage medium, CPU, VRAM and exact RAM generation.

Read-only legacy workbooks without this annotation remain explicitly historical/base-only; they do not gain current-policy compliance. Do not rewrite existing product deliveries or image galleries during workflow maintenance; the image extension applies to new complete customized series or explicitly scoped PT05/full-gallery revisions. Apply the new policy when generating or explicitly revising customized listing copy. Own-brand products retain their independent copy and sold-capacity rules.

Run the complete repository unit suite plus `scripts/tests/test_customization_policy.py`. The regression fixtures are explicitly synthetic, never claims that a real product was researched. They cover DDR4/DDR5 replacement, LPDDR4X/LPDDR5/LPDDR5X fixed memory, unknown/conflicting evidence, wrong types/lists, seller choices despite a smaller documented maximum, saved workbook generation/readback, legacy compatibility and the separate own-brand route.

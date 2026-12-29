# MegaPC listing writing guide

First route seller-confirmed self-manufactured products through [MegaPC own-brand Mini PCs](megapc-own-brand-mini-pc.md). That branch uses `MegaPC [ERP model] Mini PC, ... Win 11 Pro`, original product benefits, ERP VD filenames and its separate retained-coverage warranty; omit Custom, Created Using, upgrade and seal-opening claims. Customized third-party products keep the format below.

Mini PC copy additionally follows [the independent Mini PC series](mini-pc-design-system.md#listing-copy-and-research): use Mini PC identity, actual base configuration and useful verified connections; never substitute a built-in display or generic Gaming/AI claim. Keep the exact warranty, five-bullet structure and Description HTML below. Compact size does not itself prove silent operation, low system power, portability, 24/7 reliability or gaming performance.

Apply [confirmed-catalog-defaults.md](confirmed-catalog-defaults.md) first. This guide controls expression, not product facts. Write original English from verified hardware and the [current customization policy](customization-options-policy.md); competitor pages are market references only.

## Title

Use the following two fields for new `CUSTOMIZED_OEM` titles. Count all spaces and punctuation. Keep the original description identity, bullets, warranty, numeric base attributes and own-brand workflow unchanged.

| Amazon field | Limit | Content in reading order |
| --- | ---: | --- |
| Item Name (`G8`) | 75 | OEM brand and marketing series, verified audience and product type, screen or form factor, compact CPU model |
| Item Highlight (`H8`) | 125 | Verified features in priority order, `MegaPC Customized`, [RAM and SSD choices](customization-options-policy.md#required-customer-copy), `Windows 11 Pro`, verified gift suffix when applicable |

Use `Business & Student` for business computers and `Gaming` for gaming computers. Count an existing match in the series or product type once. Use the actual screen or form factor. Preserve short CPU identifiers such as `255U`. For Snapdragon, retain the family name and omit long codes such as `X1P-42-100`. Retain full model and processor identifiers in their dedicated attributes. Keep SKUs, chassis codes and internal IDs out of both fields. Keep `Created Using` in the description only.

The combined preview joins the fields with a comma and a space and must fit 200 characters including that separator. If Item Name is too long, shorten the CPU family wording first. If necessary, move the display to the front of the optional feature list for Item Highlight. Keep the same Item Name across gift variants.

Reserve space for the complete capacity and OS wording before adding optional features. If the offer includes a verified JTD five-piece set, reserve another 32 characters including the leading space and end H8 once with `w/ JTD 5-Piece Accessory Bundle`. Omit that suffix for other offers. Drop lower-priority features first. Never shorten a capacity list into a range or imply the largest capacity is installed.

### Example with and without a five-piece set

The example uses replaceable DDR5. Both offers share the same Item Name. The gift version keeps the highest-priority feature and removes the webcam and keypad to make room for the suffix.

| Field | Characters | Saved value |
| --- | ---: | --- |
| Item Name | 73 | `HP OmniBook 3 Business & Student Laptop, 16" 2K Touchscreen, Ultra 7 255U` |
| Item Highlight without gift | 123 | `Wi-Fi 7, 1080p Webcam, Numeric Keypad, MegaPC Customized 8GB/16GB/32GB/64GB DDR5 RAM, 512GB/1TB/2TB/4TB SSD, Windows 11 Pro` |
| Item Highlight with verified gift | 125 | `Wi-Fi 7, MegaPC Customized 8GB/16GB/32GB/64GB DDR5 RAM, 512GB/1TB/2TB/4TB SSD, Windows 11 Pro w/ JTD 5-Piece Accessory Bundle` |

### Prepare and verify the title

1. Verify `identity.oemBrand` and `identity.cpu` in `product-facts.json`. Store the researched series, audience, product type, display and ordered features under top-level `customizationTitle`. Set `audience` to `business` or `gaming` according to the actual product. The following excerpt illustrates the example above.

   ```json
   {
     "customizationTitle": {
       "series": "OmniBook 3",
       "audience": "business",
       "productType": "Laptop",
       "display": "16\" 2K Touchscreen",
       "features": ["Wi-Fi 7", "1080p Webcam", "Numeric Keypad"]
     }
   }
   ```

2. For a verified set, record a separate top-level `giftSet` with `id` set to `five-piece-accessory-set`, `status` set to `verified`, the actual confirmation in `source`, and `variant` set to `jtd` for the cable or `jtd-stylus` for the pen. Verify the offer for this product independently of the original manufacturer's listing.
3. Run `python scripts/customization_title.py <product-directory>` after verifying the selected RAM evidence. The preview maps `item_name` and `item_highlight` to `values.G8` and `values.H8`. Use `full_title` for review only.
4. Record the two reviewed values separately in the ledger under `Product Details` → `Item Name` and `Item Highlight`. Match the headers in the current research template (values in C3 and D3). G8 and H8 belong to the Amazon template. Read both saved fields back after building the draft. Resolve mismatches against the source facts and regenerate the preview before delivery.
5. For an expanded Amazon workbook with a `Template` sheet, run `python scripts/customization_title.py <product-directory> --verify-workbook <expanded-workbook.xlsm>` to check G8 and H8. Continue to use the draft verification workflow for the research template.

## Five bullets

Bullet 1 is the exact mandatory warranty text from catalog policy; no heading or rewritten wording is inserted into it. Remaining bullets use `Benefit Heading — verified fact + practical buyer value` with short headings and 1–2 sentences.

| Order | Purpose |
| --- | --- |
| 1 | Exact OEM/MegaPC warranty disclosure |
| 2 | Strongest verified purchase reason |
| 3 | Supporting CPU/GPU/platform performance; no invented benchmarks |
| 4 | Required RAM/SSD customization choices, researched memory type and a clear explanation of fixed or selectable RAM |
| 5 | Verified display/input/connection experience and fixed OS as appropriate |

Avoid repeating the same full specification list. Combine adjacent topics as needed, but warranty stays first. In the workbook's single Bullet Point cell store exactly five paragraphs separated by one blank line (`\n\n` in code, actual newline characters in Excel). Publication adapters split on blank lines into the five channel bullet fields.

## Description

Store the following HTML structure as literal text in the workbook's existing Product Description Value cell, following the user's 2026-10-07 decision. Bold the opening identity and every section heading with `<strong>`. Use one `<br/>` between a section heading and its body, and two `<br/><br/>` after the identity and between sections. Actual newlines in the example only make the source readable; the tags control displayed breaks. A single-line HTML string is preferred for reproducible output. Do not use Markdown bold, heading backslashes, `</br>` or Excel-only font styling as the saved description format.

```html
<strong>MegaPC Custom [Product Type] — Created Using [OEM Model]</strong><br/><br/>
<strong>[Primary Benefit]</strong><br/>[Verified specification and its practical value.]<br/><br/>
<strong>[Processor / Graphics]</strong><br/>[Verified base hardware and appropriate tasks.]<br/><br/>
<strong>[Memory & Storage]</strong><br/>[Required SSD options; RAM options plus researched type if replaceable, otherwise actual fixed RAM capacity/type; explain what the buyer can select.]<br/><br/>
<strong>[Experience & Connectivity]</strong><br/>[Relevant verified computer capabilities.]<br/><br/>
<strong>Windows 11 Pro</strong><br/>[Fixed seller OS; no implied Office or paid Copilot entitlement.]<br/><br/>
<strong>Warranty and Disclosure</strong><br/>[Insert the complete mandatory warranty text without rewriting it.]
```

Escape special characters in copy when needed (`&amp;`, `&lt;`, `&gt;`); preserve visible facts and punctuation. Do not wrap or rewrite the fixed warranty paragraph, add text after it or add trailing break tags. Validate balanced strong tags, break separators and the exact final warranty paragraph using scripts/warranty_policy.py. The workbook stores HTML text; Excel itself need not render it as formatted text. Amazon publication rendering is a separate check, not a promised outcome of the stored format.

Sections may be combined/omitted when irrelevant; Warranty and Disclosure is last. Do not present OS upgrades as buyer-selectable software customization or state that all software remains factory configured. Other hardware stays factory configured, with actual RAM/storage changes described accurately. No unsupported FPS, battery/runtime, compatibility, thermal or security guarantees. Hardware identity/type facts must agree across outputs. Customer-copy option lists are seller choices; numeric attributes and unchanged image recipes retain their installed base scope. Run [compliance-rules.md](compliance-rules.md) before marking publication ready.

Warranty and Disclosure wording is directly confirmed by the user on 2026-10-05. Use the fixed paragraph unchanged in all three locations, with only the manufacturer substituted; no style/model exception. Run scripts/warranty_policy.py validation through check-workbooks.py for Listing workbooks. OEM applicability and actual seal-opening/customization consistency remain seller manual publication checks, not blockers to draft generation.

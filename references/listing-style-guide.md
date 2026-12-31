# MegaPC listing writing guide

First route seller-confirmed self-manufactured products through [MegaPC own-brand Mini PCs](megapc-own-brand-mini-pc.md). That branch uses `MegaPC [ERP model] Mini PC, ... Win 11 Pro`, original product benefits, ERP VD filenames and its separate retained-coverage warranty; omit Custom, Created Using, upgrade and seal-opening claims. Customized third-party products keep the format below.

Mini PC copy additionally follows [the independent Mini PC series](mini-pc-design-system.md#listing-copy-and-research): use Mini PC identity, actual base configuration and useful verified connections; never substitute a built-in display or generic Gaming/AI claim. Keep the exact warranty, five-bullet structure and Description HTML below. Compact size does not itself prove silent operation, low system power, portability, 24/7 reliability or gaming performance.

Apply [confirmed-catalog-defaults.md](confirmed-catalog-defaults.md) first. This guide controls expression, not product facts. Write original English from verified hardware and the [current customization policy](customization-options-policy.md); competitor pages are market references only.

## Title

Use the following two fields for new `CUSTOMIZED_OEM` titles. Count all spaces and punctuation. Keep the original description identity, warranty, numeric base attributes and own-brand workflow unchanged.

| Amazon field | Limit | Content in reading order |
| --- | ---: | --- |
| Item Name (`G8`) | 75 | OEM brand and marketing series, built-in screen when present, CPU model, verified audience, `Microsoft 365` |
| Item Highlight (`H8`) | 125 | `MegaPC Customized` and product type, [RAM and SSD choices](customization-options-policy.md#required-customer-copy), optional verified features in priority order, `Windows 11 Pro`, verified gift suffix when applicable |

Keep the same Item Name for the computer alone, the JTD cable set and the JTD stylus set. Show `Business & Student` for business computers or `Gaming` for gaming computers once in Item Name. Count an existing match in the marketing series once. End Item Name with `Microsoft 365` in every case.

Place the verified display immediately after the series. Omit it for computers without a built-in screen. If space is tight, shorten `Touchscreen` to `Touch` and use compact CPU wording such as `Ultra 7 255U`. Preserve the processor model. For Snapdragon, retain the family name and omit long codes such as `X1P-42-100`. Retain full model and processor identifiers in their dedicated attributes. Keep SKUs, chassis codes and internal IDs out of both fields. Keep `Created Using` in the description only.

The combined preview joins the fields with a comma and a space and must fit 200 characters including that separator. Reserve space for the product type, complete capacity wording and Windows 11 Pro before adding optional features. For a verified JTD five-piece set, reserve another 32 characters including the leading space and end H8 once with `w/ JTD 5-Piece Accessory Bundle`. Omit that suffix for other offers. Drop lower-priority features first. Never shorten a capacity list into a range or imply the largest capacity is installed.

### Example with and without a five-piece set

This example uses replaceable DDR5. The standard offer fits Wi-Fi 7 and the webcam. Both five-piece sets use the same suffix and omit the optional features. The combined previews use 191 characters without a gift and 200 with a gift.

| Field | Characters | Saved value |
| --- | ---: | --- |
| Item Name | 75 | `HP OmniBook 3 16" 2K Touch, Ultra 7 255U, Business & Student, Microsoft 365` |
| Item Highlight without gift | 114 | `MegaPC Customized Laptop 8GB/16GB/32GB/64GB DDR5 RAM, 512GB/1TB/2TB/4TB SSD, Wi-Fi 7, 1080p Webcam, Windows 11 Pro` |
| Item Highlight with verified gift | 123 | `MegaPC Customized Laptop 8GB/16GB/32GB/64GB DDR5 RAM, 512GB/1TB/2TB/4TB SSD, Windows 11 Pro w/ JTD 5-Piece Accessory Bundle` |

### Prepare and verify the title

1. Verify `identity.oemBrand` and `identity.cpu` in `product-facts.json`. Store the researched series, audience, product type, display and ordered features under top-level `customizationTitle`. Set `audience` to `business` or `gaming` according to the actual product. Keep software, audience, capacities and accessories out of the optional features. The following excerpt illustrates the example above.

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
5. Run `python scripts/customization_title.py <product-directory> --verify-workbook <file>`. The verifier reads the row 3 values under the row 1 headers in `Product Details` or the expanded Amazon fields in `Template!G8:H8`. Continue to use the full draft verification workflow for the research template.

## Five bullets

For new `CUSTOMIZED_OEM` listings, keep the first four paragraphs identical across accessory variants of the same computer. Give bullets 2–5 short headings followed by an em dash. Explain how a verified feature helps with a specific task.

| Order | What to include |
| --- | --- |
| 1 | Use the exact [warranty and seal disclosure](confirmed-catalog-defaults.md#seller-policy) for the verified manufacturer. Omit the heading. |
| 2 | Lead with the strongest purchase reason. For example, show how a touchscreen and numeric keypad help someone work through a spreadsheet. |
| 3 | The generator takes the processor name from `identity.cpu`. Describe how the verified hardware supports the intended tasks. Avoid unsupported benchmarks. |
| 4 | Use the [same RAM and SSD choices as the title](customization-options-policy.md#required-customer-copy). Explain what each upgrade helps with. For fixed RAM, show only the installed capacity and type and explain that only the SSD is selectable. |
| 5 | Include the seller's software, a verified connection and any confirmed five-piece set. Match the variant below. |

### Prepare the product-specific text

Add a top-level `customizationBullets` record to `product-facts.json` alongside `customizationTitle`. The following example continues the HP OmniBook 3 above. Write fresh, verified text for each model. Keep `performance` and `connectivity` free of headings. Use one brief sentence for connections. The generator supplies the warranty, configuration, software and accessories separately.

```json
{
  "customizationBullets": {
    "primary": {
      "heading": "16-inch 2K IPS Touchscreen",
      "body": "The 1920 x 1200 anti-glare display gives you a 16:10 workspace for reviewing spreadsheets. Scroll through rows by touch and enter figures with the numeric keypad."
    },
    "performance": "The 12-core processor runs at up to 5.2 GHz for multitasking across business apps. Join video calls using Wi-Fi 7 and the 1080p HDR webcam with a physical privacy shutter.",
    "connectivity": "Connect a monitor through HDMI 2.1 or either USB-C port with DisplayPort support."
  }
}
```

### Select the fifth bullet

Use the [seller's software statement](confirmed-catalog-defaults.md#seller-policy) in every version, independent of the accessories.

> MegaPC includes Windows 11 Pro and the full version of Microsoft 365.

| Offer | Heading | Accessories |
| --- | --- | --- |
| No confirmed set | Windows 11 Pro & Versatile Connectivity | Omit accessory claims. |
| Verified `jtd` | Windows 11 Pro & JTD 5-Piece Accessory Bundle | Four shared items plus a USB-C cable |
| Verified `jtd-stylus` | Windows 11 Pro & JTD 5-Piece Accessory Bundle | Four shared items plus a stylus pen |

Both sets include a mouse, mouse pad, 7-in-1 USB-C hub and multi-head charging cable. Use the same top-level `giftSet` as the title. For `id` of `five-piece-accessory-set` and `status` of `verified`, resolve a missing source or an unknown or absent variant before generating the bullets. A touchscreen alone cannot establish that the order includes a pen.

### Generate and verify the five paragraphs

1. Run `python scripts/customization_bullets.py <product-directory>` using the reviewed product facts and research ledger. Review the five strings in `bullets` alongside the title preview.
2. Record `bullet_point` in the ledger under `Product Details` → `Bullet Point`. Keep the five paragraphs in one cell with one blank line between them (two real newline characters, `\n\n` in code).
3. After building the workbook, run `python scripts/customization_bullets.py <product-directory> --verify-workbook <file>`. In a research or draft workbook, the verifier locates the row 1 header and reads its row 3 value. In an expanded Amazon workbook, it reads `Template!AG8:AK8` in order. Correct any mismatch at the source and regenerate the copy before delivery.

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

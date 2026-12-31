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

This example uses replaceable DDR5. The standard offer fits Wi-Fi 7 and the verified HDR webcam. Both five-piece sets keep their original title. The combined previews use 195 characters without a gift and 200 with a gift.

| Field | Characters | Saved value |
| --- | ---: | --- |
| Item Name | 75 | `HP OmniBook 3 16" 2K Touch, Ultra 7 255U, Business & Student, Microsoft 365` |
| Item Highlight without gift | 118 | `MegaPC Customized Laptop 8GB/16GB/32GB/64GB DDR5 RAM, 512GB/1TB/2TB/4TB SSD, Wi-Fi 7, 1080p HDR Webcam, Windows 11 Pro` |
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
       "features": ["Wi-Fi 7", "1080p Webcam", "Numeric Keypad"],
       "webcamHDR": true
     }
   }
   ```

   Set the optional boolean `customizationTitle.webcamHDR` to `true` only when the webcam's HDR capability is verified. Keep the feature list unchanged. For the standard offer, the generator expands a selected `1080p Webcam` to `1080p HDR Webcam` when space permits. Neither five-piece title changes.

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
| 3 | The generator takes the processor name from `identity.cpu`. Show the processor handling a specific workload, such as reviewing a spreadsheet during a meeting. Save webcam, privacy and networking details for the description. Avoid unsupported benchmarks. |
| 4 | Match the [title's RAM and SSD choices](customization-options-policy.md#required-customer-copy) and explain that MegaPC installs the selected configuration before shipping. For fixed RAM, give its installed capacity and type. Only the SSD is selectable. |
| 5 | For the standard offer, give the software statement followed by a connection example. For a verified JTD set, lead with the distinctive accessory, list all five items and close with the software statement. |

### Prepare the product-specific text

Add a top-level `customizationBullets` record to `product-facts.json` alongside `customizationTitle`. The following example continues the HP OmniBook 3 above. Write short, verified sentences for each model. Keep `performance` and `connectivity` free of headings. Only the standard offer requires `connectivity`. Keep detailed port information in the description. The generator supplies the warranty, configuration, software and accessories separately.

```json
{
  "customizationBullets": {
    "primary": {
      "heading": "16-inch 2K IPS Touchscreen",
      "body": "Review spreadsheets on the 1920 x 1200 anti-glare display. Scroll through rows by touch and enter figures with the numeric keypad."
    },
    "performance": "The 12-core processor reaches up to 5.2 GHz. Follow a video meeting while reviewing a spreadsheet and taking notes.",
    "connectivity": "Connect a monitor through HDMI 2.1 or either USB-C port."
  }
}
```

### Select the fifth bullet

Use the [seller's software statement](confirmed-catalog-defaults.md#seller-policy) in every version, independent of the accessories.

> MegaPC includes Windows 11 Pro and the full version of Microsoft 365.

| Offer | Heading | Body in reading order |
| --- | --- | --- |
| No confirmed set | Software & Connectivity | Software statement, then one verified connection example |
| Verified `jtd` | JTD 5-Piece Accessory Bundle & Software | Separate USB-C cable and multi-head charging cable, then mouse, mouse pad and hub, then software statement |
| Verified `jtd-stylus` | JTD 5-Piece Accessory Bundle & Software | Stylus pen, then mouse, mouse pad, hub and multi-head charging cable, then software statement |

Both sets include a mouse, mouse pad, 7-in-1 USB-C hub and multi-head charging cable. Use the same top-level `giftSet` as the title. For `id` of `five-piece-accessory-set` and `status` of `verified`, resolve a missing source or an unknown or absent variant before generating the bullets. A touchscreen alone cannot establish that the order includes a pen.

### Generate and verify the five paragraphs

1. Run `python scripts/customization_bullets.py <product-directory>` using the reviewed product facts and research ledger. Review the five strings in `bullets` alongside the title preview.
2. Record `bullet_point` in the ledger under `Product Details` → `Bullet Point`. Keep the five paragraphs in one cell with one blank line between them (two real newline characters, `\n\n` in code).
3. After building the workbook, run `python scripts/customization_bullets.py <product-directory> --verify-workbook <file>`. In a research or draft workbook, the verifier locates the row 1 header and reads its row 3 value. In an expanded Amazon workbook, it reads `Template!AG8:AK8` in order. Correct any mismatch at the source and regenerate the copy before delivery.

## Description

For `CUSTOMIZED_OEM`, use short headings and show how specific hardware helps the buyer work or study. Use the same reviewed facts, [capacity choices](customization-options-policy.md#required-customer-copy) and top-level `giftSet` as the title and five bullets. The [own-brand route](megapc-own-brand-mini-pc.md) keeps its separate wording.

### Prepare the hardware sections

Add `customizationDescription` to the top level of `product-facts.json`. Supply plain text for each active heading and body. Include the literal placeholder `{cpu}` once in `performance.body`. The generator inserts `identity.cpu` and supplies all configuration, software, accessory and warranty text. Keep those seller claims out of the hardware sections.

The HP OmniBook 3 example uses `identity.oemModel` of `16-bu0007dx` and `identity.cpu` of `Intel Core Ultra 7 255U`. For other models, write fresh sections from verified facts. A desktop could lead with its compact size and explain how to connect a monitor. Do not carry over another model's screen, camera, ports or performance claims.

```json
{
  "customizationDescription": {
    "primary": {
      "heading": "More Room for Reports and Notes",
      "body": "Keep a PDF open beside your notes on the 16-inch 2K IPS touchscreen. The 16:10 layout gives you extra vertical space for long documents."
    },
    "performance": {
      "heading": "Performance for Work and Study",
      "body": "The 12-core {cpu} and integrated Intel Graphics let you stream a lecture while checking sources for a report."
    },
    "experience": {
      "heading": "Video Calls and Privacy",
      "body": "Join calls over Wi-Fi 7 with the 1080p HDR webcam and dual microphones. Slide the privacy shutter closed when you finish."
    },
    "connectivity": {
      "heading": "Desk Setup",
      "body": "Both 10 Gbps USB-C ports support charging and DisplayPort 1.4. Use HDMI 2.1 for a monitor and the two 5 Gbps USB-A ports for peripherals."
    },
    "combined": {
      "heading": "Calls and Connections",
      "body": "Join calls over Wi-Fi 7 with the 1080p HDR webcam, then close the privacy shutter. Connect a monitor via HDMI 2.1 or either 10 Gbps USB-C port. Both USB-C ports support charging."
    }
  }
}
```

### Review the generated sections in order

1. Check the product type, manufacturer, series and model in the bold opening identity. This example begins with `MegaPC Custom Laptop — Created Using HP OmniBook 3 16-bu0007dx`.
2. Check that `primary` leads with a practical use of a verified feature.
3. Immediately after `primary`, match the separate RAM and SSD headings to bullet 4. Check that the [buying guidance](customization-options-policy.md#required-customer-copy) gives each selectable capacity a distinct use case. For fixed RAM, show its installed capacity and exact type alongside `RAM (Fixed)` and give buying guidance only for the SSD. Keep the numeric attributes at the sold base values.
4. Check `performance` against the verified CPU and the tasks the buyer can perform.
5. Check the software section against [bullet 5](#select-the-fifth-bullet) and the [seller's software policy](confirmed-catalog-defaults.md#seller-policy). All offers include Windows 11 Pro and the full version of Microsoft 365.
6. Use the sections for the actual offer from the table below. Only the active sections are required. Put verified webcam, privacy and wireless features in `experience` or `combined`. Include verified port counts, transfer rates and capabilities such as charging or external display support where relevant.
7. End with `Warranty and Disclosure`. Substitute only the verified manufacturer in [the fixed paragraph](confirmed-catalog-defaults.md#seller-policy). Compare it exactly with bullet 1 and Warranty Description. Leave no extra text or break tags after the warranty.

| Offer | Hardware sections after software | JTD 5-Piece Accessory Bundle |
| --- | --- | --- |
| No confirmed set | `experience`, then `connectivity` | Omit the section. |
| Verified `jtd` | `combined` | Name both the multi-head charging cable and the separate USB-C cable first, then the other three items. |
| Verified `jtd-stylus` | `combined` | Describe using the stylus pen first, then list the four shared items. |

Both sets include a mouse, mouse pad, 7-in-1 USB-C hub and multi-head charging cable. Check the [same verified variant and source as bullet 5](#select-the-fifth-bullet). Only describe using the pen on the computer's screen when touch support is verified.

### Generate and verify the saved description

1. Run `python scripts/customization_description.py <product-directory>`. Review `product_description` and its `length`. Keep the complete HTML within 2,000 characters. If necessary, shorten the reviewed hardware text and regenerate. Preserve all capacity choices, software, applicable accessories and the complete warranty.
2. Record `product_description` unchanged in the ledger under `Product Details` → `Product Description`. The workbook holds a single line of literal HTML. Use `<strong>` for the identity and headings, `<br/>` between each heading and body, and `<br/><br/>` after the identity and between sections. Let the generator escape special characters such as `&`. Keep Markdown and Excel styling out of this cell.
3. Run `python scripts/customization_description.py <product-directory> --verify-workbook <file>`. Check the row 3 value under the row 1 header in `Product Details` or `Template!AF8` in the expanded Amazon workbook. Correct any mismatch at its source and regenerate. Retain the full workbook and warranty checks.

Before publication, review [compliance](compliance-rules.md), including actual hardware changes, seal opening, manufacturer warranty applicability and channel rendering. Keep unsupported FPS, battery life, compatibility, thermal and security promises out of the copy. Draft checks alone cannot establish publication eligibility.

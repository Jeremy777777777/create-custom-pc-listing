"""Seller customization copy; hardware research and installed numeric fields stay distinct."""
from datetime import date
from html import escape
import math
import re

from customer_visible_content import validate_customer_text

VERSION = 'customization-copy-v1'
RAM_TIERS = ('8GB', '16GB', '32GB', '64GB')
SSD_TIERS = ('512GB', '1TB', '2TB', '4TB')
RAM_OPTIONS = ' / '.join(RAM_TIERS)
SSD_OPTIONS = ' / '.join(SSD_TIERS)
RAM_GUIDE = ('For browsing and email, {} is a starting point. Consider {} for video calls with several apps open, '
             '{} for large spreadsheets or {} for working with several large datasets at once.').format(*RAM_TIERS)
SSD_GUIDE = ('Consider {} for documents or {} for photos and class recordings. '
             'Choose {} for multiple video projects or {} for a large offline media library.').format(*SSD_TIERS)
TYPE = r'(?:LPDDR[3-6](?:X|T)?|DDR[3-6]L?)'
GIFT_FIFTH_ITEM = {'jtd': 'USB-C cable', 'jtd-stylus': 'stylus pen'}
SOFTWARE = 'MegaPC includes Windows 11 Pro and the full version of Microsoft 365.'
OFFER_TEXT = re.compile(
    r'\b(?:MegaPC|JTD|bundle|gift|accessories|warranty|Windows|Win\s*11|Microsoft\s*(?:365|Office)'
    r'|Office\s*(?:365|20\d\d)|M365|lifetime|subscription|trial|RAM|SSD|(?:LP)?DDR\w*'
    r'|stylus(?: pen)?|multi-head charging cable|USB-C cable|7-in-1 USB-C hub|mouse pad)\b'
    r'|\d+\s*(?:GB|TB)\b(?!\s+(?:GDDR\d\w*|VRAM)\b)', re.I)


def reviewed_hardware(value, field):
    """Keep free-form hardware benefits separate from controlled seller claims."""
    if not isinstance(value, str) or not value.strip() or re.search(r'[\r\n\t<>•]', value):
        raise ValueError('Expected one reviewed line for ' + field)
    value = ' '.join(value.split())
    validate_customer_text(value)
    if OFFER_TEXT.search(value):
        raise ValueError('Unexpected configuration or seller offer in ' + field)
    return value


def five_piece_offer(offer):
    """Select the same verified offer across all listing fields."""
    if offer is None:
        return None
    if not isinstance(offer, dict):
        raise ValueError('giftSet must be a top-level offer record')
    if offer.get('id') != 'five-piece-accessory-set' or offer.get('status') != 'verified':
        return None
    variant = offer.get('variant')
    if variant is not None and (not isinstance(variant, str) or variant not in GIFT_FIFTH_ITEM):
        raise ValueError('Unsupported five-piece gift variant')
    return offer  # Older titles can name a verified set without naming its contents.


def gift_variant(product):
    """Only name accessories when the exact set and its source are confirmed."""
    offer = five_piece_offer(product.get('giftSet'))
    if offer is None:
        return None
    variant, source = offer.get('variant'), offer.get('source')
    if variant is None or not isinstance(source, str) or not source.strip():
        raise ValueError('Identify the verified five-piece giftSet variant and source before naming accessories')
    return variant


def research(product, ledger, required=False):
    """Read the selected RAM fact's evidence, never infer replaceability from DDR/LPDDR."""
    from listing_mode import resolve, CUSTOM
    if resolve(product) != CUSTOM:
        return None
    facts = {f['id']: f for f in ledger['facts']}
    ram = next((facts[m['selected_fact']] for m in ledger['fields']
                if (m['sheet'], m['attribute']) == ('Product Details', 'RAM Memory Installed')), None)
    record = ram.get('evidence', {}).get('customization_ram') if ram else None
    if record is None:
        if required:
            raise ValueError('New customized Listing requires researched RAM replaceability and exact memory type')
        return None  # Read-only compatibility, never proof of a current research pass.
    if not isinstance(record, dict):
        raise ValueError('RAM customization research must be an object')
    if record.get('status') != 'VERIFIED':
        if required:
            raise ValueError('RAM customization research is unresolved; preserve a PARTIAL Research Review')
        return {'policyVersion': VERSION, 'state': 'UNRESOLVED'}
    if type(record.get('replaceable')) is not bool or not re.fullmatch(TYPE, str(record.get('memoryType', ''))):
        raise ValueError('RAM customization requires a boolean replaceable and exact DDR/LPDDR generation')
    for key in ('replaceabilitySource', 'memoryTypeSource', 'reviewedDate'):
        if not isinstance(record.get(key), str) or not record[key].strip():
            raise ValueError('RAM customization research requires '+key)
    reviewed = date.fromisoformat(record['reviewedDate'])
    if reviewed.isoformat() != record['reviewedDate'] or reviewed > date.today():
        raise ValueError('RAM customization research date is invalid')
    if ram['status'] != 'VERIFIED' or ram['fact_scope'] != 'SOLD_BASE' or ram.get('applies_to_sold_configuration') is not True:
        raise ValueError('RAM customization must bind verified installed sold RAM')
    for mapping in ledger['fields']:
        if mapping['sheet'] == 'Product Details' and mapping['attribute'] == 'RAM Memory Technology':
            technology = facts[mapping['selected_fact']]
            if technology['status'] == 'VERIFIED' and str(technology['final_value']).casefold() != record['memoryType'].casefold():
                raise ValueError('RAM customization type disagrees with selected RAM Memory Technology')
    return {'policyVersion': VERSION, 'state': 'READY', 'ramFactId': ram['id'],
            'replaceable': record['replaceable'], 'memoryType': record['memoryType'],
            'replaceabilitySource': record['replaceabilitySource'], 'memoryTypeSource': record['memoryTypeSource'],
            'reviewedDate': record['reviewedDate']}


def fragments(product):
    info = product.get('customization')
    if not isinstance(info, dict) or info.get('policyVersion') != VERSION or info.get('state') != 'READY':
        raise ValueError('Current researched RAM customization is required before composing copy')
    if type(info.get('replaceable')) is not bool or not re.fullmatch(TYPE, str(info.get('memoryType', ''))):
        raise ValueError('Invalid researched RAM customization')
    if info['replaceable']:
        ram = RAM_OPTIONS+' '+info['memoryType']+' RAM Options'
    else:
        amount = product.get('selectedBaseConfiguration', {}).get('ramGB')
        if type(amount) not in (int, float) or not math.isfinite(amount) or amount <= 0:
            raise ValueError('Fixed RAM needs actual installed capacity')
        ram = f"{amount:g}GB {info['memoryType']} RAM (Fixed)"
    return {'ram': ram, 'ssd': SSD_OPTIONS+' SSD Options'}


def title_options(product):
    """Use the same verified type and capacity tiers as the longer body copy."""
    parts = fragments(product)
    ram = parts['ram'].removesuffix(' Options').removesuffix(' RAM (Fixed)')
    ssd = parts['ssd'].removesuffix(' Options')
    return (ram + ', ' + ssd).replace(' / ', '/')


def title_fragment(product, product_type=None):
    """Keep the device type next to the seller name, outside the capacity list."""
    if product_type is None:
        product_type = product.get('customizationTitle', {}).get('productType', '')
    return ' '.join(filter(None, ('MegaPC Customized', product_type, title_options(product))))


def html_section(heading, body):
    return f'<strong>{escape(heading, quote=False)}</strong><br/>{escape(body, quote=False)}'


def copy_texts(product):
    """Use one set of options for the title, fourth bullet and two HTML headings."""
    parts = fragments(product)
    if product['customization']['replaceable']:
        memory = RAM_GUIDE
        bullet = (f"Customizable {product['customization']['memoryType']} Memory & SSD Storage — "
                  f"Choose from {parts['ram']} and {parts['ssd']}. "
                  "MegaPC installs your selected configuration before shipping.")
    else:
        memory = 'Memory is fixed. Only the SSD capacity is selectable when you order.'
        bullet = (f"Fixed Memory & Customizable SSD Storage — This computer comes with {parts['ram']}. "
                  f"Choose from {parts['ssd']}. MegaPC installs the SSD you select before shipping.")
    return {'titleFragment': title_fragment(product),
            'bullet': bullet,
            'descriptionSection': html_section(parts['ram'], memory) + '<br/><br/>' + html_section(parts['ssd'], SSD_GUIDE)}


def validate_copy(values, product):
    """Mask only verified choice lists and their generated buying guidance.

    Remaining installed-capacity/CPU/VRAM checks still inspect every other claim.
    No RAM maximum is consulted to filter the seller-confirmed options.
    """
    parts = fragments(product)
    cleaned = {}
    fields = ['Bullet Point', 'Product Description']
    if 'customizationBullets' in product:
        from customization_bullets import validate_bullets
        validate_bullets(values.get('Bullet Point'), product)
    if 'customizationDescription' in product:
        from customization_description import validate_description
        validate_description(values.get('Product Description'), product)
    if 'customizationTitle' in product or 'giftSet' in product or values.get('Item Highlight'):
        from customization_title import validate_title
        validate_title(values, product)
        cleaned['Item Name'] = values['Item Name']
        cleaned['Item Highlight'] = values['Item Highlight'].replace(title_options(product), 'CUSTOMIZATION OPTIONS', 1)
    else:
        # Pre-split records can still be checked against their original wording.
        fields.append('Item Name')
    for field in fields:
        value = values.get(field)
        if not isinstance(value, str):
            raise ValueError('Expected customization listing text: '+field)
        for kind, fragment in parts.items():
            if fragment not in value:
                raise ValueError('Missing exact '+kind+' customization wording: '+field)
        types = re.findall(r'\b'+TYPE+r'\b', value, re.I)
        if any(t.casefold() != product['customization']['memoryType'].casefold() for t in types):
            raise ValueError('Listing RAM type differs from researched generation: '+field)
        # Only after exact description validation. "Video calls" and "video projects"
        # in these suggestions must not be interpreted as installed video memory.
        if field == 'Product Description' and 'customizationDescription' in product:
            value = value.replace(SSD_GUIDE, 'SSD GUIDANCE', 1)
            if product['customization']['replaceable']:
                value = value.replace(RAM_GUIDE, 'RAM GUIDANCE', 1)
        # Mask only correctly labelled complete option phrases, not arbitrary capacities.
        value = value.replace(parts['ssd'], 'SSD OPTIONS')
        if product['customization']['replaceable']:
            value = value.replace(parts['ram'], 'RAM OPTIONS')
        if re.search(r'\d+(?:GB|TB)\s*/\s*\d+(?:GB|TB)', value, re.I):
            raise ValueError('Unsupported customization capacity list: '+field)
        cleaned[field] = value
    return cleaned

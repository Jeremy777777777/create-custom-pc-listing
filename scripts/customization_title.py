"""Compose the two customer-facing OEM title fields from reviewed listing inputs."""
import argparse
import json
from pathlib import Path
import re

from customer_visible_content import validate_customer_text
from customization_policy import five_piece_offer, title_fragment
from listing_mode import CUSTOM, resolve


GIFT = ' w/ JTD 5-Piece Accessory Bundle'
SOFTWARE = 'Microsoft 365'
AUDIENCES = {'business': 'Business & Student', 'gaming': 'Gaming'}
NAME_LIMIT, HIGHLIGHT_LIMIT, FULL_LIMIT = 75, 125, 200


def _text(value, key):
    if not isinstance(value, str) or not value.strip() or re.search(r'[\r\n\t]', value):
        raise ValueError('Expected reviewed title text for ' + key)
    value = ' '.join(value.split())
    validate_customer_text(value)
    # Configuration, software and gift wording are generated, never free-form features.
    if re.search(r'\b(?:MegaPC|Created Using|JTD|bundle|gift set|Windows|Win 11|Microsoft\s*365|M365|Office 365'
                 r'|Microsoft Office|RAM|SSD|(?:LP)?DDR\w*)\b|\d+\s*(?:GB|TB)\b', value, re.I):
        raise ValueError('Unexpected configuration or offer in title input: ' + key)
    return value


def _cpu_names(cpu):
    cpu = re.sub(r'\s*\bX[12][A-Z]-\d{2}-\d{3}\b', '', cpu, flags=re.I).strip()
    if not cpu:
        raise ValueError('Use the reviewed Snapdragon family name')
    # Only shorten the family prefix. Keep the actual model (e.g. 255U).
    for prefix in ('', 'Intel ', 'Intel Core ', 'Core ', 'AMD ', 'Qualcomm '):
        if cpu.startswith(prefix):
            short = cpu[len(prefix):]
            if short and (prefix not in ('Intel Core ', 'Core ') or short.startswith(('Ultra ', 'i'))):
                yield short


def _screens(display):
    """Keep a reviewed screen in front of the processor, even when space is tight."""
    yield display
    if not display:
        return
    compact = re.sub(r'\bTouchscreen\b', 'Touch', display, flags=re.I)
    yield compact
    size = re.search(r'\b(\d{1,2}(?:\.\d+)?)\s*(?:"|″|-?inch(?:es)?\b)', display, re.I)
    if size:
        inches = size[1] + '"'
        rest = ' '.join(token for token in compact.split()
                        if token.lower() not in ('ips', 'anti-glare', 'display'))
        if rest != compact:
            yield rest
        if re.search(r'\bTouch\b', compact, re.I):
            yield inches + ' Touch'
        yield inches


def _item_name(brand, series, display, cpu, audience):
    # Compose once without any offer data. Never sacrifice the audience or software.
    label = '' if re.search(r'\b' + re.escape(audience) + r'\b', series, re.I) else audience
    screens = tuple(dict.fromkeys(_screens(display)))
    processors = tuple(dict.fromkeys(_cpu_names(cpu)))
    # Try the reviewed family names first. Use the exact short model alone only
    # if no family name fits, never a truncated model or a long Snapdragon code.
    model = processors[-1].split()[-1]
    fallback = ()
    if 'snapdragon' not in cpu.lower() and re.fullmatch(r'(?:i[3579]-|[A-Z])?\d{3,5}[A-Z]{0,4}', model, re.I):
        fallback = (model,)
    for names in (processors, fallback):
        for screen in screens:
            lead = ' '.join(filter(None, (brand, series, screen)))
            for processor in names:
                name = ', '.join(filter(None, (lead, processor, label, SOFTWARE)))
                if len(name) <= NAME_LIMIT:
                    return name
    raise ValueError('Shorten the reviewed series, display or CPU wording to fit Item Name')


def _product_types(kind):
    """Use compact form factors before sacrificing space reserved for the offer."""
    yield kind
    if re.search(r'\b2-in-1\b', kind, re.I):
        yield '2-in-1'
    if re.search(r'\bAll-in-One\b', kind, re.I):
        yield 'AIO'
    if re.search(r'\bMini PC\b', kind, re.I):
        yield 'Mini PC'
    if re.search(r'\b(?:Laptop|Notebook)\b', kind, re.I):
        yield 'Laptop'
    yield 'PC'


def build_title(product):
    """Return draft fields, expanded-template mapping and the exact combined preview."""
    if resolve(product) != CUSTOM:
        raise ValueError('Customization titles apply only to customized OEM products')
    spec = product.get('customizationTitle')
    if not isinstance(spec, dict):
        raise ValueError('New customized listings require customizationTitle inputs')
    identity = product.get('identity')
    if not isinstance(identity, dict):
        raise ValueError('Verified OEM identity required for customized title')
    if 'giftSet' in spec:
        raise ValueError('Use giftSet at the top level of the product record')
    brand = _text(identity.get('oemBrand'), 'OEM brand')
    series = _text(spec.get('series'), 'marketing series')
    kind = _text(spec.get('productType'), 'product type')
    cpu = _text(identity.get('cpu'), 'CPU')
    audience = AUDIENCES.get(spec.get('audience'))
    if not audience:
        raise ValueError('Specify the verified business or gaming audience')
    features = spec.get('features', [])
    if not isinstance(features, list):
        raise ValueError('Title features must be an ordered list')
    features = [_text(feature, 'feature') for feature in features]
    display = _text(spec.get('display'), 'display') if spec.get('display') or 'laptop' in kind.lower() else ''
    name = _item_name(brand, series, display, cpu, audience)
    kind = re.sub(r'\b' + re.escape(audience) + r'\b', '', kind, flags=re.I).strip()
    if not kind:
        raise ValueError('Product type must identify the computer, not just its audience')
    limit = min(HIGHLIGHT_LIMIT, FULL_LIMIT - len(name) - 2)
    suffix = GIFT if five_piece_offer(product.get('giftSet')) else ''
    ending = 'Windows 11 Pro' + suffix
    for form in dict.fromkeys(_product_types(kind)):
        options = title_fragment(product, form)
        if len(', '.join((options, ending))) <= limit:
            break
    else:
        raise ValueError('Required customization choices exceed the Item Highlight limit')
    chosen = []
    for feature in features:
        if feature not in chosen and len(', '.join([options, *chosen, feature, ending])) <= limit:
            chosen.append(feature)
    highlight = ', '.join([options, *chosen, ending])
    # Enrich an existing verified feature only when the ordinary title has
    # spare room. Never displace another feature or change either JTD title.
    if not suffix and '1080p Webcam' in chosen and '1080p HDR Webcam' not in chosen:
        hdr = spec.get('webcamHDR', False)
        if not isinstance(hdr, bool):
            raise ValueError('webcamHDR must be a verified boolean')
        if hdr and len(highlight) + len('HDR ') <= limit:
            chosen[chosen.index('1080p Webcam')] = '1080p HDR Webcam'
            highlight = ', '.join([options, *chosen, ending])
    full = name + ', ' + highlight
    if len(re.findall(r'\b' + re.escape(audience) + r'\b', full, re.I)) != 1:
        raise ValueError('The reviewed audience must occur once in Item Name')
    for code in (identity.get('oemModel'), identity.get('partNumber'), identity.get('sku')):
        if code and re.search(
                r'(?<!\w)' + re.escape(str(code)) + r'(?!\w)', full, re.I):
            raise ValueError('Keep hardware identifiers in their dedicated attributes')
    return {'item_name': name, 'item_highlight': highlight, 'full_title': full,
            'values': {'G8': name, 'H8': highlight}}


def validate_title(values, product):
    """Validate both fields by name against the exact independently composed pair."""
    expected = build_title(product)
    for field, key in (('Item Name', 'item_name'), ('Item Highlight', 'item_highlight')):
        if values.get(field) != expected[key]:
            raise ValueError('Customized ' + field + ' differs from the reviewed product and offer')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('product', type=Path, help='Directory with product-facts.json and research-ledger.json')
    parser.add_argument('--verify-workbook', type=Path, help='Check the saved draft or expanded Amazon title fields')
    args = parser.parse_args()
    from product_metadata import listing_view
    from research_export import load_ledger
    raw = json.loads((args.product / 'product-facts.json').read_text(encoding='utf-8-sig'))
    product, _ = listing_view(raw, load_ledger(args.product / 'research-ledger.json'))
    result = build_title(product)
    if args.verify_workbook:
        import openpyxl
        book = openpyxl.load_workbook(args.verify_workbook, read_only=True)
        try:
            if 'Product Details' in book.sheetnames:
                sheet = book['Product Details']
                values = {}
                for field in ('Item Name', 'Item Highlight'):
                    columns = [c.column for c in sheet[1] if c.value == field]
                    if len(columns) != 1:
                        raise ValueError('Expected one Product Details header for ' + field)
                    values[field] = sheet.cell(3, columns[0]).value
            elif 'Template' in book.sheetnames:
                sheet = book['Template']
                values = {'Item Name': sheet['G8'].value, 'Item Highlight': sheet['H8'].value}
            else:
                raise ValueError('Expected a Product Details or Template worksheet')
            validate_title(values, product)
        finally:
            book.close()
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

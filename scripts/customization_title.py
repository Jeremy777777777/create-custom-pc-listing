"""Compose the two customer-facing OEM title fields from reviewed listing inputs."""
import argparse
import json
from pathlib import Path
import re

from customer_visible_content import validate_customer_text
from customization_policy import title_fragment
from listing_mode import CUSTOM, resolve


GIFT = ' w/ JTD 5-Piece Accessory Bundle'
AUDIENCES = {'business': 'Business & Student', 'gaming': 'Gaming'}
NAME_LIMIT, HIGHLIGHT_LIMIT, FULL_LIMIT = 75, 125, 200


def _text(value, key):
    if not isinstance(value, str) or not value.strip() or re.search(r'[\r\n\t]', value):
        raise ValueError('Expected reviewed title text for ' + key)
    value = ' '.join(value.split())
    validate_customer_text(value)
    # Configuration, software and gift wording are generated, never free-form features.
    if re.search(r'\b(?:MegaPC|Created Using|JTD|bundle|gift set|Windows|Win 11|Microsoft 365|Office 365'
                 r'|Microsoft Office|RAM|SSD|(?:LP)?DDR\w*)\b|\d+\s*(?:GB|TB)\b', value, re.I):
        raise ValueError('Unexpected configuration or offer in title input: ' + key)
    return value


def _gift_suffix(offer):
    if offer is None:
        return ''
    if not isinstance(offer, dict):
        raise ValueError('giftSet must be a top-level offer record')
    if offer.get('id') != 'five-piece-accessory-set' or offer.get('status') != 'verified':
        return ''
    if offer.get('variant') not in (None, 'jtd', 'jtd-stylus'):
        raise ValueError('Unsupported five-piece gift variant')
    return GIFT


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
    words = [brand, series]
    if not re.search(r'\b' + re.escape(audience) + r'\b', series + ' ' + kind, re.I):
        words.append(audience)
    words.append(kind)
    heading = ' '.join(words)
    suffix = _gift_suffix(product.get('giftSet'))
    tail = title_fragment(product) + ', Windows 11 Pro' + suffix
    if len(tail) > HIGHLIGHT_LIMIT:
        raise ValueError('Required customization choices exceed the Item Highlight limit')
    # The offer must never change Item Name. Try shorter CPU wording before
    # moving the display to the head of the feature list.
    for screen in dict.fromkeys((display, '')):
        for processor in _cpu_names(cpu):
            name = ', '.join(filter(None, (heading, screen, processor)))
            limit = min(HIGHLIGHT_LIMIT, FULL_LIMIT - len(name) - 2)
            if len(name) <= NAME_LIMIT and len(tail) <= limit:
                break
        else:
            continue
        break
    else:
        raise ValueError('Shorten the reviewed marketing series or product type to fit Item Name')
    if display and not screen:
        features.insert(0, display)
    chosen = []
    for feature in features:
        if feature not in chosen and len(', '.join([*chosen, feature, tail])) <= limit:
            chosen.append(feature)
    highlight = ', '.join([*chosen, tail])
    full = name + ', ' + highlight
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
    parser.add_argument('--verify-workbook', type=Path, help='Read back expanded Amazon Template G8 and H8')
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
            sheet = book['Template']
            validate_title({'Item Name': sheet['G8'].value, 'Item Highlight': sheet['H8'].value}, product)
        finally:
            book.close()
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

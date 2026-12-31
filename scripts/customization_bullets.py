"""Compose and check the five customized OEM bullets from the reviewed listing view."""
import argparse
import json
from pathlib import Path
import re

from customization_policy import GIFT_FIFTH_ITEM, copy_texts, five_piece_offer
from customer_visible_content import validate_customer_text
from listing_mode import CUSTOM, resolve
from warranty_policy import render as warranty


SOFTWARE = 'MegaPC includes Windows 11 Pro and the full version of Microsoft 365.'
OFFER_TEXT = re.compile(
    r'\b(?:MegaPC|JTD|bundle|gift|accessories|warranty|Windows|Win\s*11|Microsoft\s*(?:365|Office)'
    r'|Office\s*(?:365|20\d\d)|M365|lifetime|subscription|trial|RAM|SSD|(?:LP)?DDR\w*'
    r'|stylus(?: pen)?|multi-head charging cable|USB-C cable|7-in-1 USB-C hub|mouse pad)\b'
    r'|\d+\s*(?:GB|TB)\b(?!\s+(?:GDDR\d\w*|VRAM)\b)', re.I)


def _reviewed(value, field):
    """Keep free-form hardware benefits separate from controlled seller claims."""
    if not isinstance(value, str) or not value.strip() or re.search(r'[\r\n\t<>•]', value):
        raise ValueError('Expected one reviewed line for ' + field)
    value = ' '.join(value.split())
    validate_customer_text(value)
    if OFFER_TEXT.search(value):
        raise ValueError('Unexpected configuration or seller offer in ' + field)
    return value


def _software_and_accessories(product, connectivity):
    offer = five_piece_offer(product.get('giftSet'))
    if offer is None:
        return f'Windows 11 Pro & Versatile Connectivity — {SOFTWARE} {connectivity}'
    variant, source = offer.get('variant'), offer.get('source')
    if variant is None or not isinstance(source, str) or not source.strip():
        raise ValueError('Identify the verified five-piece giftSet variant and source before naming accessories')
    return (f'Windows 11 Pro & JTD 5-Piece Accessory Bundle — {SOFTWARE} '
            'The bundle adds a mouse, mouse pad, 7-in-1 USB-C hub, multi-head charging cable '
            f'and {GIFT_FIFTH_ITEM[variant]}. {connectivity}')


def build_bullets(product):
    """Return individual channel fields and the exact single-cell workbook value."""
    if resolve(product) != CUSTOM:
        raise ValueError('Customization bullets apply only to customized OEM listings')
    spec, identity = product.get('customizationBullets'), product.get('identity')
    if not isinstance(spec, dict) or not isinstance(spec.get('primary'), dict):
        raise ValueError('New customized listings require customizationBullets with a primary benefit')
    if not isinstance(identity, dict):
        raise ValueError('Verified OEM identity required for customized bullets')
    if 'giftSet' in spec:
        raise ValueError('Use giftSet at the top level of the product record')
    heading = _reviewed(spec['primary'].get('heading'), 'primary heading')
    benefit = _reviewed(spec['primary'].get('body'), 'primary benefit')
    cpu = _reviewed(identity.get('cpu'), 'CPU')
    performance = _reviewed(spec.get('performance'), 'performance')
    connectivity = _reviewed(spec.get('connectivity'), 'connectivity')
    bullets = [
        warranty(identity.get('oemBrand')),
        f'{heading} — {benefit}',
        f'{cpu} Performance — {performance}',
        copy_texts(product)['bullet'],
        _software_and_accessories(product, connectivity),
    ]
    joined = '\n\n'.join(bullets)
    validate_customer_text(joined)
    return {'bullets': bullets, 'bullet_point': joined}


def validate_bullets(value, product):
    """Compare the saved paragraphs in order, including both gift variants."""
    expected = build_bullets(product)['bullets']
    actual = value.split('\n\n') if isinstance(value, str) else []
    if len(actual) != 5:
        raise ValueError('Expected five bullet paragraphs separated by one blank line')
    for index, (given, wanted) in enumerate(zip(actual, expected), 1):
        if given != wanted:
            raise ValueError(f'Bullet {index} differs from the reviewed product and seller offer')


def verify_workbook(path, product):
    import openpyxl
    book = openpyxl.load_workbook(path, read_only=True)
    try:
        if 'Product Details' in book.sheetnames:
            sheet = book['Product Details']
            columns = [c.column for c in sheet[1] if c.value == 'Bullet Point']
            if len(columns) != 1:
                raise ValueError('Expected one Product Details / Bullet Point header')
            validate_bullets(sheet.cell(3, columns[0]).value, product)
        elif 'Template' in book.sheetnames:
            cells = book['Template']['AG8:AK8'][0]
            if any(not isinstance(c.value, str) or '\n' in c.value for c in cells):
                raise ValueError('Expected five separate bullet values in AG8:AK8')
            validate_bullets('\n\n'.join(c.value.removeprefix('• ') for c in cells), product)
        else:
            raise ValueError('Expected a Product Details or Template worksheet')
    finally:
        book.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('product', type=Path, help='Directory with product-facts.json and research-ledger.json')
    parser.add_argument('--verify-workbook', type=Path, help='Check saved draft or expanded template bullet fields')
    args = parser.parse_args()
    from product_metadata import listing_view
    from research_export import load_ledger
    raw = json.loads((args.product / 'product-facts.json').read_text(encoding='utf-8-sig'))
    product, _ = listing_view(raw, load_ledger(args.product / 'research-ledger.json'))
    result = build_bullets(product)
    if args.verify_workbook:
        verify_workbook(args.verify_workbook, product)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

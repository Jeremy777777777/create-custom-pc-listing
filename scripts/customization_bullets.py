"""Compose and check the five customized OEM bullets from the reviewed listing view."""
import argparse
import json
from pathlib import Path

from customization_policy import GIFT_FIFTH_ITEM, SOFTWARE, copy_texts, gift_variant, reviewed_hardware
from customer_visible_content import validate_customer_text
from listing_mode import CUSTOM, resolve
from warranty_policy import render as warranty


def _software_and_accessories(product, spec):
    variant = gift_variant(product)
    if variant is None:
        connectivity = reviewed_hardware(spec.get('connectivity'), 'connectivity')
        return f'Software & Connectivity — {SOFTWARE} {connectivity}'
    fifth = GIFT_FIFTH_ITEM[variant]
    if variant == 'jtd':
        items = (f'a separate {fifth} and a multi-head charging cable, '
                 'plus a mouse, mouse pad and 7-in-1 USB-C hub')
    else:
        items = f'a {fifth}, a mouse, a mouse pad, a 7-in-1 USB-C hub and a multi-head charging cable'
    return f'JTD 5-Piece Accessory Bundle & Software — You get {items}. {SOFTWARE}'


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
    heading = reviewed_hardware(spec['primary'].get('heading'), 'primary heading')
    benefit = reviewed_hardware(spec['primary'].get('body'), 'primary benefit')
    cpu = reviewed_hardware(identity.get('cpu'), 'CPU')
    performance = reviewed_hardware(spec.get('performance'), 'performance')
    bullets = [
        warranty(identity.get('oemBrand')),
        f'{heading} — {benefit}',
        f'{cpu} Performance — {performance}',
        copy_texts(product)['bullet'],
        _software_and_accessories(product, spec),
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

"""Generate and verify a single literal HTML description for a customized OEM offer."""
import argparse
from html import escape
import json
from pathlib import Path
import re

from customization_policy import (GIFT_FIFTH_ITEM, SOFTWARE, copy_texts, gift_variant,
                                  html_section, reviewed_hardware)
from customer_visible_content import validate_customer_text
from listing_mode import CUSTOM, resolve
from warranty_policy import POLICY, render as warranty


DESCRIPTION_LIMIT = 2000


def _hardware_section(spec, key, cpu=None):
    section = spec.get(key)
    if not isinstance(section, dict):
        raise ValueError('Expected a reviewed customizationDescription section: ' + key)
    heading = reviewed_hardware(section.get('heading'), key + ' heading')
    body = reviewed_hardware(section.get('body'), key + ' body')
    if cpu is not None:
        if body.count('{cpu}') != 1:
            raise ValueError('Include {cpu} once in the reviewed performance body')
        body = body.replace('{cpu}', cpu)
    if re.search(r'[{}]', heading + body):
        raise ValueError('Unexpected placeholder in customizationDescription: ' + key)
    return html_section(heading, body)


def _bundle(variant, display):
    fifth = GIFT_FIFTH_ITEM[variant]
    if variant == 'jtd':
        body = ('Use the mouse and mouse pad at your desk and the 7-in-1 USB-C hub to connect peripherals. '
                f'The set also includes a multi-head charging cable and a separate {fifth}.')
    else:
        # A pen offer alone does not establish a touch display.
        touch = (isinstance(display, str) and re.search(r'\btouch(?:screen)?\b', display, re.I)
                 and not re.search(r'\b(?:non|no|without|not|optional|unknown|unverified|unsupported)\b', display, re.I))
        surface = 'the touchscreen' if touch else 'a compatible touchscreen'
        body = (f'Use the mouse and mouse pad at your desk or the {fifth} to navigate {surface}. '
                'The set also includes a 7-in-1 USB-C hub and a multi-head charging cable.')
    return html_section('JTD 5-Piece Accessory Bundle', body)


def build_description(product):
    """Combine reviewed model benefits with controlled configuration and offer copy."""
    if resolve(product) != CUSTOM:
        raise ValueError('Customization descriptions apply only to customized OEM listings')
    spec = product.get('customizationDescription')
    if not isinstance(spec, dict):
        raise ValueError('New customized listings require customizationDescription')
    if 'giftSet' in spec:
        raise ValueError('Use giftSet at the top level of the product record')
    identity, title = product.get('identity'), product.get('customizationTitle')
    if not isinstance(identity, dict) or not isinstance(title, dict):
        raise ValueError('Verified identity and customizationTitle required for the description')
    brand = reviewed_hardware(identity.get('oemBrand'), 'OEM brand')
    series = reviewed_hardware(title.get('series'), 'marketing series')
    model = reviewed_hardware(identity.get('oemModel'), 'OEM model')
    kind = reviewed_hardware(title.get('productType'), 'product type')
    cpu = reviewed_hardware(identity.get('cpu'), 'CPU')
    # Some model numbers already contain the manufacturer or series.
    model = re.sub(r'^' + re.escape(brand) + r' ', '', model, flags=re.I)
    if not model.casefold().startswith((series + ' ').casefold()):
        model = f'{series} {model}'
    name = f'MegaPC Custom {kind} — Created Using {brand} {model}'
    sections = [
        f'<strong>{escape(name, quote=False)}</strong>',
        _hardware_section(spec, 'primary'),
        _hardware_section(spec, 'performance', cpu),
        copy_texts(product)['descriptionSection'],
        html_section('From Spreadsheet to Presentation',
                     SOFTWARE + ' Draft a report in Word, check figures in Excel and present your findings in PowerPoint.'),
    ]
    variant = gift_variant(product)
    if variant is None:
        sections.extend([_hardware_section(spec, 'experience'), _hardware_section(spec, 'connectivity')])
    else:
        sections.extend([_hardware_section(spec, 'combined'), _bundle(variant, title.get('display') or '')])
    # Keep the same literal paragraph as bullet 1 and Warranty Description.
    sections.append(f"<strong>{POLICY['heading']}</strong><br/>" + warranty(brand))
    description = '<br/><br/>'.join(sections)
    validate_customer_text(description)
    if len(description) > DESCRIPTION_LIMIT:
        raise ValueError(f'Product Description has {len(description)} characters including HTML '
                         f'(limit {DESCRIPTION_LIMIT}). Shorten the reviewed hardware text.')
    return {'product_description': description, 'length': len(description)}


def validate_description(value, product):
    if value != build_description(product)['product_description']:
        raise ValueError('Product Description differs from the reviewed hardware, configuration or seller offer')


def verify_workbook(path, product):
    import openpyxl
    book = openpyxl.load_workbook(path, read_only=True)
    try:
        if 'Product Details' in book.sheetnames:
            sheet = book['Product Details']
            columns = [c.column for c in sheet[1] if c.value == 'Product Description']
            if len(columns) != 1:
                raise ValueError('Expected one Product Details / Product Description header')
            value = sheet.cell(3, columns[0]).value
        elif 'Template' in book.sheetnames:
            value = book['Template']['AF8'].value
        else:
            raise ValueError('Expected a Product Details or Template worksheet')
        validate_description(value, product)
    finally:
        book.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('product', type=Path, help='Directory with product-facts.json and research-ledger.json')
    parser.add_argument('--verify-workbook', type=Path, help='Check the saved draft or expanded Amazon description')
    args = parser.parse_args()
    from product_metadata import listing_view
    from research_export import load_ledger
    raw = json.loads((args.product / 'product-facts.json').read_text(encoding='utf-8-sig'))
    product, _ = listing_view(raw, load_ledger(args.product / 'research-ledger.json'))
    result = build_description(product)
    if args.verify_workbook:
        verify_workbook(args.verify_workbook, product)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

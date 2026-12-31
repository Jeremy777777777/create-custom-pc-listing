"""Synthetic customized OEM description examples and saved workbook regression tests."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import openpyxl

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
from customization_bullets import build_bullets
from customization_description import build_description, validate_description
from customization_title import build_title
from listing_content import validate_listing
import research_export as export
import test_customization_bullets as bullets
import test_customization_policy as fixtures
import warranty_policy


RAM_GUIDE = ('For browsing and email, 8GB is a starting point. Consider 16GB for video calls with several '
             'apps open, 32GB for large spreadsheets or 64GB for working with several large datasets at once.')
SSD_GUIDE = ('Consider 512GB for documents or 1TB for photos and class recordings. '
             'Choose 2TB for multiple video projects or 4TB for a large offline media library.')


def product(variant=None):
    p = bullets.product(variant)
    p['customizationDescription'] = {
        'primary': {
            'heading': 'More Room for Reports and Notes',
            'body': 'Keep a PDF open beside your notes on the 16-inch 2K IPS touchscreen. '
                    'The 16:10 layout gives you extra vertical space for long documents.'},
        'performance': {
            'heading': 'Performance for Work and Study',
            'body': 'The 12-core {cpu} and integrated Intel Graphics let you stream a lecture '
                    'while checking sources for a report.'},
        'experience': {
            'heading': 'Video Calls and Privacy',
            'body': 'Join calls over Wi-Fi 7 with the 1080p HDR webcam and dual microphones. '
                    'Slide the privacy shutter closed when you finish.'},
        'connectivity': {
            'heading': 'Desk Setup',
            'body': 'Both 10 Gbps USB-C ports support charging and DisplayPort 1.4. '
                    'Use HDMI 2.1 for a monitor and the two 5 Gbps USB-A ports for peripherals.'},
        'combined': {
            'heading': 'Calls and Connections',
            'body': 'Join calls over Wi-Fi 7 with the 1080p HDR webcam, then close the privacy shutter. '
                    'Connect a monitor via HDMI 2.1 or either 10 Gbps USB-C port. Both USB-C ports support charging.'},
    }
    return p


class DescriptionTests(unittest.TestCase):
    def test_approved_three_offers_and_section_order(self):
        for variant, length in ((None, 1871), ('jtd', 1947), ('jtd-stylus', 1944)):
            with self.subTest(variant=variant):
                p = product(variant)
                before = copy.deepcopy(p)
                result = build_description(p)
                self.assertEqual(p, before)
                text = result['product_description']
                self.assertEqual(result['length'], len(text))
                self.assertEqual(len(text), length)
                self.assertNotIn('\n', text)
                sections = text.split('<br/><br/>')
                self.assertEqual(len(sections), 9)
                self.assertEqual(sections[0], '<strong>MegaPC Custom Laptop — Created Using HP OmniBook 3 16-bu0007dx</strong>')
                self.assertIn('16-inch 2K IPS touchscreen', sections[1])
                self.assertIn(RAM_GUIDE, sections[2])
                self.assertIn(SSD_GUIDE, sections[3])
                self.assertIn(p['identity']['cpu'], sections[4])
                self.assertEqual(sections[5], '<strong>From Spreadsheet to Presentation</strong><br/>'
                                 f'{bullets.SOFTWARE} Draft a report in Word, check figures in Excel '
                                 'and present your findings in PowerPoint.')
                self.assertEqual(text.count('Microsoft 365'), 1)
                expected = warranty_policy.render('HP')
                self.assertEqual(sections[-1], '<strong>Warranty and Disclosure</strong><br/>' + expected)
                warranty_policy.validate_copy('HP', build_bullets(p)['bullet_point'], text, expected)
                for feature in ('Wi-Fi 7', '1080p HDR webcam', 'privacy shutter'):
                    self.assertIn(feature, sections[6])
                if not variant:
                    self.assertIn('Video Calls and Privacy', sections[6])
                    self.assertIn('Desk Setup', sections[7])
                    self.assertIn('10 Gbps USB-C', sections[7])
                    self.assertIn('5 Gbps USB-A', sections[7])
                    self.assertNotRegex(text, r'(?i)JTD|bundle|stylus|mouse|cable|hub')
                    continue
                self.assertIn('Calls and Connections', sections[6])
                self.assertIn('10 Gbps USB-C', sections[6])
                if variant == 'jtd':
                    items = ('The kit includes both a multi-head charging cable and a separate USB-C cable. '
                             'The set also includes a mouse, mouse pad and 7-in-1 USB-C hub.')
                else:
                    items = ('Use the stylus pen to navigate the touchscreen. The set also includes a mouse, '
                             'mouse pad, 7-in-1 USB-C hub and multi-head charging cable.')
                self.assertEqual(sections[7], '<strong>JTD 5-Piece Accessory Bundle</strong><br/>' + items)
                self.assertEqual(text.count('USB-C cable'), int(variant == 'jtd'))
                self.assertEqual(text.count('stylus pen'), int(variant == 'jtd-stylus'))

    def test_full_model_identity_is_not_repeated(self):
        expected = build_description(product())
        for model in ('HP 16-bu0007dx', 'OmniBook 3 16-bu0007dx', 'HP OmniBook 3 16-bu0007dx'):
            p = product()
            p['identity']['oemModel'] = model
            self.assertEqual(build_description(p), expected)

    def test_stylus_offer_alone_does_not_establish_a_touchscreen(self):
        for display in (None, 'Non-Touch', 'Touchscreen not supported', 'Optional touchscreen'):
            p = product('jtd-stylus')
            p['customizationTitle'].update(productType='Desktop', display=display)
            p['customizationDescription']['primary'] = {
                'heading': 'A Compact Desktop', 'body': 'Leave room on your desk for paperwork.'}
            text = build_description(p)['product_description']
            self.assertIn('stylus pen to navigate a compatible touchscreen', text)
            self.assertNotIn('your laptop', text)

    def test_ram_and_ssd_headings_match_bullet_and_title_for_every_offer(self):
        for replaceable, kind in ((True, 'DDR4'), (True, 'DDR5'), (False, 'DDR5'), (False, 'LPDDR4'),
                                  (False, 'LPDDR4X'), (False, 'LPDDR5'), (False, 'LPDDR5X')):
            for variant in (None, 'jtd', 'jtd-stylus'):
                with self.subTest(replaceable=replaceable, kind=kind, variant=variant):
                    p = product(variant)
                    p['customization'].update(replaceable=replaceable, memoryType=kind)
                    p['selectedBaseConfiguration']['ramGB'] = 32
                    text = build_description(p)['product_description']
                    options = text.split('<br/><br/>')[2:4]
                    fourth = build_bullets(p)['bullets'][3]
                    highlight = build_title(p)['item_highlight']
                    ram = f'8GB / 16GB / 32GB / 64GB {kind} RAM Options' if replaceable else f'32GB {kind} RAM (Fixed)'
                    for section, label in zip(options, (ram, '512GB / 1TB / 2TB / 4TB SSD Options')):
                        self.assertTrue(section.startswith(f'<strong>{label}</strong><br/>'))
                        self.assertIn(label, fourth)
                        self.assertIn(label.removesuffix(' Options').removesuffix(' RAM (Fixed)').replace(' / ', '/'),
                                      highlight)
                    self.assertEqual(options[1].split('<br/>')[1], SSD_GUIDE)
                    if replaceable:
                        self.assertEqual(options[0].split('<br/>')[1], RAM_GUIDE)
                    else:
                        self.assertIn('Only the SSD', options[0])
                        self.assertNotRegex(text, r'8GB|16GB|64GB|RAM Options|more RAM|RAM and SSD you select')

    def test_buying_advice_cannot_replace_sold_values_or_change_tiers(self):
        for replaceable, kind in ((True, 'DDR5'), (False, 'LPDDR5X')):
            with self.subTest(memory=kind), tempfile.TemporaryDirectory() as scratch:
                fixture = fixtures.CustomizationTests()
                data, _, view, _ = fixture.fixture(Path(scratch), replaceable, kind)
                projected = fixture.projection(data)
                desc = projected[('Product Details', 'Product Description')]
                text = desc['value']
                self.assertIn(SSD_GUIDE, text)
                self.assertEqual(RAM_GUIDE in text, replaceable)
                validate_listing(projected, view)
                self.assertEqual(projected[('Product Details', 'RAM Memory Installed')]['value'], 16)
                self.assertEqual(projected[('Product Details', 'Hard Disk Size')]['value'], 256)
                for bad in (text.replace(SSD_GUIDE, ''), text.replace('4TB for a large', '8TB for a large'),
                            text.replace('2TB for multiple video projects or 4TB', '2TB or 4TB'),
                            text.replace(RAM_GUIDE, '') if replaceable else text.replace(SSD_GUIDE, RAM_GUIDE),
                            text.replace(SSD_GUIDE, SSD_GUIDE + ' Includes 4TB SSD.')):
                    self.assertNotEqual(text, bad)
                    desc['value'] = bad
                    with self.assertRaises(ValueError):
                        validate_listing(projected, view)

    def test_reject_previous_order_even_when_all_sections_are_present(self):
        for variant in (None, 'jtd', 'jtd-stylus'):
            with self.subTest(variant=variant):
                p = product(variant)
                sections = build_description(p)['product_description'].split('<br/><br/>')
                sections.insert(2, sections.pop(4))
                with self.assertRaises(ValueError):
                    validate_description('<br/><br/>'.join(sections), p)

    def test_only_the_chosen_offers_hardware_sections_are_required(self):
        for variant, inactive in ((None, ['combined']), ('jtd', ['experience', 'connectivity'])):
            p = product(variant)
            expected = build_description(p)
            for field in inactive:
                del p['customizationDescription'][field]
            self.assertEqual(build_description(p), expected)
            del p['customizationDescription']['combined' if variant else 'experience']
            with self.assertRaises(ValueError):
                build_description(p)

    def test_unverified_and_unidentified_sets(self):
        for change in ({'status': 'pending'}, {'id': 'another-set'}):
            p = product('jtd-stylus')
            p['giftSet'].update(change)
            self.assertEqual(build_description(p), build_description(product()))
        for change in ({'source': ' '}, {'variant': None}, {'variant': 'unknown'}):
            p = product('jtd')
            p['giftSet'].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                build_description(p)

    def test_escaped_html_and_length_limit_include_tags_and_entities(self):
        p = product()
        primary = p['customizationDescription']['primary']
        primary['heading'] = 'Review PDFs & Notes'
        text = build_description(p)['product_description']
        self.assertIn('<strong>Review PDFs &amp; Notes</strong>', text)
        primary['body'] += 'x' * (2000 - len(text))
        self.assertEqual(len(build_description(p)['product_description']), 2000)
        primary['body'] += 'x'
        with self.assertRaises(ValueError):
            build_description(p)

    def test_reject_invalid_hardware_copy_unresolved_ram_and_own_brand(self):
        for line in ('A different CPU.', '{cpu} and {cpu}', '{cpu} with a stylus pen.', '{cpu} with 128GB RAM.',
                     '{cpu} with Microsoft 365 lifetime.', '{cpu} with a JTD bundle.', '{cpu} VL-1234'):
            p = product()
            p['customizationDescription']['performance']['body'] = line
            with self.subTest(line=line), self.assertRaises(ValueError):
                build_description(p)
        p = product()
        p['customization']['state'] = 'UNRESOLVED'
        with self.assertRaises(ValueError):
            build_description(p)
        own = product()
        own.update(listingMode='MEGAPC_OWN_BRAND', ownBrandAuthority='Synthetic test only')
        own['identity']['oemBrand'] = 'MegaPC'
        with self.assertRaises(ValueError):
            build_description(own)

    def test_reject_changed_offer_or_disclosure_and_stale_ledger(self):
        p = product('jtd')
        text = build_description(p)['product_description']
        validate_description(text, p)
        for bad in (text.replace('1-year', '2-year'), text.replace('full version', 'trial version'),
                    text.replace('<br/>', '\n'), build_description(product('jtd-stylus'))['product_description']):
            with self.assertRaises(ValueError):
                validate_description(bad, p)
        with tempfile.TemporaryDirectory() as scratch:
            fixture = fixtures.CustomizationTests()
            data, _, view, _ = fixture.fixture(Path(scratch))
            projected = fixture.projection(data)
            cell = projected[('Product Details', 'Product Description')]
            self.assertEqual(cell['value'], build_description(view)['product_description'])
            cell['value'] = cell['value'].replace(bullets.SOFTWARE, '')
            with self.assertRaises(ValueError):
                validate_listing(projected, view)

    def test_new_draft_and_legacy_export_require_reviewed_description_inputs(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            data, raw, _, ledger = fixtures.CustomizationTests().fixture(root)
            del raw['customizationDescription']
            (root / 'product-facts.json').write_text(json.dumps(raw), encoding='utf-8')
            ledger.write_text(json.dumps(data), encoding='utf-8')
            output = root / 'TEST_LISTING_DRAFT.xlsx'
            template = export.ROOT / 'assets/listing-workbook-template.xlsx'
            with self.assertRaisesRegex(ValueError, 'customizationDescription'):
                export.write_workbook(template, ledger, output, stage='LISTING_DRAFT')
            self.assertFalse(output.exists())
            with self.assertRaisesRegex(ValueError, 'customizationDescription'):
                export.run(template, ledger, root / 'review.xlsx', 'export', 'TEST-PC', 'BASE-A', 'LISTING_DRAFT')

    def test_cli_verifies_named_and_expanded_saved_cells(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            data, _, view, _ = fixtures.CustomizationTests().fixture(root)
            (root / 'research-ledger.json').write_text(json.dumps(data), encoding='utf-8')
            expected = build_description(view)
            path = root / 'saved.xlsx'
            cmd = [sys.executable, '-X', 'utf8', str(SCRIPTS / 'customization_description.py'),
                   str(root), '--verify-workbook', str(path)]
            for layout, cell in (('Product Details', 'S3'), ('Template', 'AF8')):
                with self.subTest(layout=layout):
                    book = openpyxl.Workbook()
                    sheet = book.active
                    sheet.title = layout
                    if layout == 'Product Details':
                        sheet['S1'] = 'Product Description'
                    sheet[cell] = expected['product_description']
                    book.save(path)
                    result = subprocess.run(cmd, capture_output=True, encoding='utf-8')
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(json.loads(result.stdout), expected)
                    sheet[cell] = sheet[cell].value.replace('Microsoft 365', 'Office 2024')
                    book.save(path)
                    book.close()
                    bad = subprocess.run(cmd, capture_output=True, encoding='utf-8')
                    self.assertNotEqual(bad.returncode, 0)


if __name__ == '__main__':
    unittest.main()

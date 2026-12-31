"""Synthetic OEM copy tests for researched memory, software and accessory variants."""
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
from customization_bullets import build_bullets, validate_bullets
from customization_title import build_title
from listing_content import validate_listing
import research_export as export
import test_customization_policy as fixtures
from test_customization_title import example, offer
import warranty_policy


SOFTWARE = 'MegaPC includes Windows 11 Pro and the full version of Microsoft 365.'
CONNECTIVITY = 'Connect a monitor through HDMI 2.1 or either USB-C port.'


def product(variant=None):
    p = example()
    p['customizationBullets'] = {
        'primary': {'heading': '16-inch 2K IPS Touchscreen',
                    'body': 'Review spreadsheets on the 1920 x 1200 anti-glare display. '
                            'Scroll through rows by touch and enter figures with the numeric keypad.'},
        'performance': 'The 12-core processor reaches up to 5.2 GHz. Follow a video meeting while '
                       'reviewing a spreadsheet and taking notes.',
        'connectivity': CONNECTIVITY,
    }
    if variant:
        p['giftSet'] = offer(variant)
    return p


class BulletTests(unittest.TestCase):
    def test_only_fifth_bullet_changes_across_three_offers(self):
        common = build_bullets(product())['bullets'][:4]
        self.assertEqual(common[0], warranty_policy.render('HP'))
        self.assertTrue(common[1].startswith('16-inch 2K IPS Touchscreen — Review spreadsheets'))
        self.assertEqual(common[2], 'Intel Core Ultra 7 255U Performance — The 12-core processor reaches up to '
                         '5.2 GHz. Follow a video meeting while reviewing a spreadsheet and taking notes.')
        self.assertEqual(common[3], 'Customizable DDR5 Memory & SSD Storage — Choose from '
                         '8GB / 16GB / 32GB / 64GB DDR5 RAM Options and 512GB / 1TB / 2TB / 4TB SSD Options. '
                         'MegaPC installs your selected configuration before shipping.')
        for variant in (None, 'jtd', 'jtd-stylus'):
            with self.subTest(variant=variant):
                p = product(variant)
                before = copy.deepcopy(p)
                result = build_bullets(p)
                bullets = result['bullets']
                self.assertEqual(p, before)
                self.assertEqual(len(bullets), 5)
                self.assertEqual(bullets[:4], common)
                self.assertEqual(result['bullet_point'].split('\n\n'), bullets)
                self.assertEqual(result['bullet_point'].count('Microsoft 365'), 1)
                last = bullets[4]
                self.assertIn(SOFTWARE, last)
                if not variant:
                    self.assertEqual(last, f'Software & Connectivity — {SOFTWARE} {CONNECTIVITY}')
                    self.assertNotRegex(last, r'(?i)JTD|bundle|accessor|mouse|stylus|cable|hub')
                    continue
                if variant == 'jtd':
                    items = ('You get a separate USB-C cable and a multi-head charging cable, '
                             'plus a mouse, mouse pad and 7-in-1 USB-C hub.')
                else:
                    items = ('You get a stylus pen, a mouse, a mouse pad, a 7-in-1 USB-C hub '
                             'and a multi-head charging cable.')
                self.assertEqual(last, f'JTD 5-Piece Accessory Bundle & Software — {items} {SOFTWARE}')

    def test_only_standard_offer_requires_connectivity_in_bullet_five(self):
        for variant in ('jtd', 'jtd-stylus'):
            p = product(variant)
            expected = build_bullets(p)
            del p['customizationBullets']['connectivity']
            self.assertEqual(build_bullets(p), expected)
            del p['giftSet']
            with self.assertRaises(ValueError):
                build_bullets(p)

    def test_all_offers_preserve_title_choices_and_verified_fixed_ram(self):
        configurations = [(True, 'DDR4'), (True, 'DDR5'), (False, 'DDR5'),
                          (False, 'LPDDR4'), (False, 'LPDDR4X'), (False, 'LPDDR5'), (False, 'LPDDR5X')]
        for replaceable, kind in configurations:
            for variant in (None, 'jtd', 'jtd-stylus'):
                with self.subTest(replaceable=replaceable, memory=kind, variant=variant):
                    p = product(variant)
                    p['customization'].update(memoryType=kind, replaceable=replaceable)
                    p['selectedBaseConfiguration']['ramGB'] = 32
                    fourth = build_bullets(p)['bullets'][3]
                    title = build_title(p)['item_highlight']
                    self.assertIn('512GB / 1TB / 2TB / 4TB SSD Options', fourth)
                    self.assertIn('512GB/1TB/2TB/4TB SSD', title)
                    if replaceable:
                        self.assertIn(f'8GB / 16GB / 32GB / 64GB {kind} RAM Options', fourth)
                        self.assertIn(f'8GB/16GB/32GB/64GB {kind} RAM', title)
                        self.assertTrue(fourth.endswith('MegaPC installs your selected configuration before shipping.'))
                    else:
                        self.assertIn(f'32GB {kind} RAM (Fixed)', fourth)
                        self.assertIn(f'32GB {kind},', title)
                        self.assertTrue(fourth.endswith('MegaPC installs the SSD you select before shipping.'))
                        self.assertNotRegex(fourth, r'8GB|64GB|RAM Options|[Cc]ustomizable (?:\w+ )?(?:RAM|Memory)')

    def test_unresolved_memory_and_own_brand_cannot_generate_oem_bullets(self):
        p = product()
        p['customization']['state'] = 'UNRESOLVED'
        with self.assertRaises(ValueError):
            build_bullets(p)
        own = product()
        own.update(listingMode='MEGAPC_OWN_BRAND', ownBrandAuthority='Synthetic fixture')
        own['identity']['oemBrand'] = 'MegaPC'
        with self.assertRaises(ValueError):
            build_bullets(own)

    def test_never_guess_a_gift_or_its_fifth_item(self):
        plain = build_bullets(product())
        for changed in ({'status': 'pending'}, {'id': 'other-set'}):
            self.assertEqual(build_bullets(dict(product(), giftSet={**offer('jtd'), **changed})), plain)
        for changed in ({'variant': 'unknown'}, {'variant': None}, {'source': '  '}, {'source': None}):
            gift = {k: v for k, v in {**offer('jtd'), **changed}.items() if v is not None}
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                build_bullets(dict(product(), giftSet=gift))

    def test_reviewed_inputs_cannot_override_generated_claims(self):
        for field, text in (('performance', 'Upgrade to 64GB RAM.'), ('performance', 'Includes Office 365.'),
                            ('performance', 'Includes a stylus.'),
                            ('connectivity', 'Includes a JTD bundle.'),
                            ('connectivity', 'Includes a lifetime Microsoft 365 subscription.'),
                            ('connectivity', 'Add a new paragraph.\n\nAnother bullet.')):
            p = product()
            p['customizationBullets'][field] = text
            with self.subTest(text=text), self.assertRaises(ValueError):
                build_bullets(p)

    def test_reject_stale_values_including_wrong_gift_with_identical_title(self):
        p = product('jtd')
        self.assertEqual(build_title(p), build_title(product('jtd-stylus')))
        text = build_bullets(p)['bullet_point']
        validate_bullets(text, p)
        previous = (f'JTD 5-Piece Accessory Bundle & Software — {SOFTWARE} The set adds a mouse, mouse pad, '
                    '7-in-1 USB-C hub, multi-head charging cable and a separate USB-C cable.')
        for bad in (text.replace('1-year', '2-year'), text.replace('32GB / ', ''),
                    text.replace('2TB / ', ''), text.replace('full version', 'trial version'),
                    text.rsplit('\n\n', 1)[0] + '\n\n' + previous,
                    text.replace(' before shipping', ''), text + ' ' + CONNECTIVITY,
                    text.replace('\n\n', '\n'), build_bullets(product('jtd-stylus'))['bullet_point']):
            with self.assertRaises(ValueError):
                validate_bullets(bad, p)

    def test_listing_validation_catches_omitted_software(self):
        with tempfile.TemporaryDirectory() as scratch:
            fixture = fixtures.CustomizationTests()
            data, _, view, _ = fixture.fixture(Path(scratch))
            projected = fixture.projection(data)
            point = projected[('Product Details', 'Bullet Point')]
            self.assertEqual(point['value'], build_bullets(view)['bullet_point'])
            point['value'] = point['value'].replace(SOFTWARE, '')
            with self.assertRaises(ValueError):
                validate_listing(projected, view)

    def test_new_draft_cannot_bypass_bullet_checks_by_omitting_inputs(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            data, raw, _, ledger = fixtures.CustomizationTests().fixture(root)
            del raw['customizationBullets']
            (root / 'product-facts.json').write_text(json.dumps(raw), encoding='utf-8')
            ledger.write_text(json.dumps(data), encoding='utf-8')
            output = root / 'TEST_LISTING_DRAFT.xlsx'
            with self.assertRaisesRegex(ValueError, 'customizationBullets'):
                export.write_workbook(export.ROOT / 'assets/listing-workbook-template.xlsx', ledger,
                                      output, stage='LISTING_DRAFT')
            self.assertFalse(output.exists())

    def test_cli_verifies_named_and_expanded_saved_cells(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            data, _, view, _ = fixtures.CustomizationTests().fixture(root)
            (root / 'research-ledger.json').write_text(json.dumps(data), encoding='utf-8')
            expected = build_bullets(view)
            path = root / 'test.xlsx'
            cmd = [sys.executable, '-X', 'utf8', str(SCRIPTS / 'customization_bullets.py'),
                   str(root), '--verify-workbook', str(path)]
            for name in ('Product Details', 'Template'):
                with self.subTest(sheet=name):
                    book = openpyxl.Workbook()
                    sheet = book.active
                    sheet.title = name
                    if name == 'Product Details':
                        sheet['P1'] = 'Bullet Point'
                        sheet['P3'] = expected['bullet_point']
                        last = 'P3'
                    else:
                        for col, bullet in enumerate(expected['bullets'], 33):
                            sheet.cell(8, col, '• ' + bullet)
                        last = 'AK8'
                    book.save(path)
                    result = subprocess.run(cmd, capture_output=True, encoding='utf-8')
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(json.loads(result.stdout), expected)
                    sheet[last] = sheet[last].value.replace('Microsoft 365', 'Office 2024')
                    book.save(path)
                    book.close()
                    bad = subprocess.run(cmd, capture_output=True, encoding='utf-8')
                    self.assertNotEqual(bad.returncode, 0)


if __name__ == '__main__':
    unittest.main()

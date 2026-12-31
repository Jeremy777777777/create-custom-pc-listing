"""Customized title layout, researched options, offer isolation and workbook readback."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import customization_policy as policy
from customization_title import build_title, validate_title
import test_customization_policy as fixtures


def example():
    return {
        'identity': {'oemBrand': 'HP', 'oemModel': '16-bu0007dx', 'cpu': 'Intel Core Ultra 7 255U'},
        'customizationTitle': {'series': 'OmniBook 3', 'audience': 'business', 'productType': 'Laptop',
                               'display': '16" 2K Touchscreen', 'webcamHDR': True,
                               'features': ['Wi-Fi 7', '1080p Webcam', 'Numeric Keypad']},
        'customization': {'policyVersion': policy.VERSION, 'state': 'READY',
                          'replaceable': True, 'memoryType': 'DDR5'},
        'selectedBaseConfiguration': {'ramGB': 16, 'ssdGB': 512},
    }


def offer(variant):
    return {'id': 'five-piece-accessory-set', 'status': 'verified', 'variant': variant,
            'source': 'Synthetic offer for title layout tests'}


class TitleTests(unittest.TestCase):
    def test_approved_pair_and_both_gifts(self):
        name = 'HP OmniBook 3 16" 2K Touch, Ultra 7 255U, Business & Student, Microsoft 365'
        core = 'MegaPC Customized Laptop 8GB/16GB/32GB/64GB DDR5 RAM, 512GB/1TB/2TB/4TB SSD'
        for variant in (None, 'jtd', 'jtd-stylus'):
            with self.subTest(variant=variant):
                product = example()
                if variant:
                    product['giftSet'] = offer(variant)
                before = copy.deepcopy(product)
                title = build_title(product)
                self.assertEqual(product, before)
                highlight = (core + ', Windows 11 Pro w/ JTD 5-Piece Accessory Bundle' if variant
                             else core + ', Wi-Fi 7, 1080p HDR Webcam, Windows 11 Pro')
                self.assertEqual(title['values'], {'G8': name, 'H8': highlight})
                self.assertEqual(title['full_title'], name + ', ' + highlight)
                self.assertEqual(len(title['full_title']), 200 if variant else 195)
                self.assertEqual(len(title['item_name']), 75)
                self.assertEqual(len(highlight), 123 if variant else 118)

    def test_hdr_needs_verified_webcam_and_available_space(self):
        p = example()
        spec = p['customizationTitle']
        del spec['webcamHDR']
        original = build_title(p)
        self.assertIn('1080p Webcam', original['item_highlight'])
        spec['webcamHDR'] = 'false'
        with self.assertRaisesRegex(ValueError, 'webcamHDR'):
            build_title(p)
        spec['webcamHDR'] = False
        self.assertEqual(build_title(p), original)
        spec.update(webcamHDR=True, features=['Wi-Fi 7'])
        self.assertNotIn('Webcam', build_title(p)['full_title'])
        spec['features'] = ['Numeric Keypad', '1080p Webcam']
        tight = build_title(p)
        self.assertIn('Numeric Keypad, 1080p Webcam', tight['item_highlight'])
        self.assertLessEqual(len(tight['full_title']), 200)

    def test_verified_gift_titles_do_not_gain_hdr_even_with_room(self):
        for variant in ('jtd', 'jtd-stylus'):
            p = dict(example(), giftSet=offer(variant))
            p['customization'].update(replaceable=False, memoryType='DDR5')
            p['customizationTitle']['features'] = ['1080p Webcam']
            before = copy.deepcopy(p)
            del before['customizationTitle']['webcamHDR']
            expected = build_title(before)
            self.assertIn('1080p Webcam', expected['item_highlight'])
            self.assertEqual(build_title(p), expected)

    def test_fixed_ram_and_ssd_choices_are_independent_of_gift(self):
        for memory in ('LPDDR4', 'LPDDR4X', 'LPDDR5', 'LPDDR5X', 'DDR5'):
            for variant in (None, 'jtd', 'jtd-stylus'):
                with self.subTest(memory=memory, variant=variant):
                    p = example()
                    p['customization'].update(replaceable=False, memoryType=memory)
                    p['selectedBaseConfiguration']['ramGB'] = 32
                    if variant:
                        p['giftSet'] = offer(variant)
                    title = build_title(p)
                    h = title['item_highlight']
                    self.assertEqual(title['item_name'], build_title(example())['item_name'])
                    self.assertTrue(h.startswith('MegaPC Customized Laptop 32GB ' + memory +
                                                 ', 512GB/1TB/2TB/4TB SSD'))
                    self.assertNotIn('8GB/', h)
                    self.assertEqual(h.endswith(' w/ JTD 5-Piece Accessory Bundle'), bool(variant))
                    self.assertLessEqual(len(h), 125)
                    self.assertLessEqual(len(title['full_title']), 200)

    def test_display_precedes_processor_even_when_the_display_text_is_long(self):
        p = example()
        p['customizationTitle']['display'] = '16" 2K IPS Anti-Glare Touchscreen 120Hz'
        for variant in (None, 'jtd', 'jtd-stylus'):
            with self.subTest(variant=variant):
                t = build_title(dict(p, giftSet=offer(variant)) if variant else p)
                name = t['item_name']
                self.assertTrue(name.startswith('HP OmniBook 3 16"'))
                self.assertIn('255U', name)
                self.assertTrue(name.endswith(', Business & Student, Microsoft 365'))
                self.assertLessEqual(len(name), 75)
                self.assertLessEqual(len(t['full_title']), 200)

    def test_long_product_type_keeps_the_hardware_choices(self):
        p = dict(example(), giftSet=offer('jtd-stylus'))
        p['customizationTitle']['productType'] = '2-in-1 Laptop'
        title = build_title(p)
        self.assertTrue(title['item_highlight'].startswith(
            'MegaPC Customized 2-in-1 8GB/16GB/32GB/64GB DDR5 RAM, 512GB/1TB/2TB/4TB SSD'))
        self.assertEqual(title['item_name'], build_title(example())['item_name'])
        self.assertLessEqual(len(title['full_title']), 200)

    def test_screenless_hardware_and_other_processors(self):
        p = example()
        p['customizationTitle'] = {'series': 'Pro', 'productType': 'Desktop', 'audience': 'business'}
        p['identity']['cpu'] = 'AMD Ryzen 5 8600G'
        t = build_title(p)
        self.assertTrue(t['item_name'].startswith('HP Pro, '))
        self.assertIn('8600G, Business & Student, Microsoft 365', t['item_name'])
        self.assertTrue(t['item_highlight'].startswith('MegaPC Customized Desktop '))
        self.assertNotIn('Touch', t['full_title'])
        p['customizationTitle'].update(productType='Laptop', display='14" IPS')
        p['identity']['cpu'] = 'Qualcomm Snapdragon X Plus X1P-42-100'
        t = build_title(p)
        self.assertTrue(t['item_name'].startswith('HP Pro 14"'))
        self.assertIn('Snapdragon X Plus', t['item_name'])
        self.assertNotIn('X1P-42-100', t['full_title'])

    def test_audience_and_microsoft_365_cannot_be_omitted_or_moved(self):
        p = example()
        t = build_title(p)
        for phrase in ('Business & Student', 'Microsoft 365'):
            for move in (False, True):
                name = t['item_name'].replace(', ' + phrase, '')
                highlight = t['item_highlight'].replace(', Wi-Fi 7, 1080p HDR Webcam', '')
                if move:
                    highlight += ', ' + phrase
                with self.subTest(phrase=phrase, move=move), self.assertRaises(ValueError):
                    validate_title({'Item Name': name, 'Item Highlight': highlight}, p)

    def test_unconfirmed_gift_or_unrelated_offer_has_no_suffix(self):
        p = example()
        for gift in (dict(offer('jtd'), status='pending'), dict(offer('jtd'), id='other-set')):
            self.assertEqual(build_title(dict(p, giftSet=gift)), build_title(p))
        with self.assertRaises(ValueError):
            build_title(dict(p, giftSet=offer('unknown')))
        p['customizationTitle']['giftSet'] = offer('jtd')
        with self.assertRaises(ValueError):
            build_title(p)

    def test_cannot_drop_tiers_or_change_visible_attributes(self):
        p = dict(example(), giftSet=offer('jtd'))
        t = build_title(p)
        h = t['item_highlight']
        for wrong in (h.replace('32GB/', ''), h.replace('2TB/', ''), h.replace('DDR5', 'LPDDR5'),
                      h.replace('Windows 11 Pro', 'Win 11 Pro'), h.split(' w/')[0],
                      h + ' w/ JTD 5-Piece Accessory Bundle'):
            with self.assertRaises(ValueError):
                validate_title({'Item Name': t['item_name'], 'Item Highlight': wrong}, p)
        for change in ({'replaceable': None}, {'memoryType': 'LPDDR'}, {'state': 'UNRESOLVED'}):
            with self.assertRaises(ValueError):
                build_title(dict(p, customization={**p['customization'], **change}))
        for feature in ('Microsoft 365', '8GB RAM', '16-bu0007dx', 'JTD Gift Set'):
            with self.assertRaises(ValueError):
                build_title(dict(example(), customizationTitle={**p['customizationTitle'], 'features': [feature]}))

    def test_prioritize_complete_configuration_when_space_is_tight(self):
        p = dict(example(), giftSet=offer('jtd'))
        p['customizationTitle'].update(series='Test Gaming', audience='gaming',
                                       features=['Long optional wording', 'Wi-Fi 7'])
        p['customization']['memoryType'] = 'DDR4'
        t = build_title(p)
        self.assertEqual(t['full_title'].count('Gaming'), 1)
        self.assertTrue(t['item_name'].startswith('HP Test Gaming 16"'))
        self.assertNotIn('Business & Student', t['full_title'])
        self.assertTrue(t['item_name'].endswith(', Microsoft 365'))
        self.assertIn('255U', t['item_name'])
        self.assertTrue(t['item_highlight'].startswith('MegaPC Customized Laptop 8GB/16GB/32GB/64GB DDR4 RAM'))
        self.assertNotIn('Long optional wording', t['full_title'])
        self.assertTrue(t['item_highlight'].endswith('Windows 11 Pro w/ JTD 5-Piece Accessory Bundle'))
        p['customizationTitle']['series'] = 'Long ' * 20
        with self.assertRaises(ValueError):
            build_title(p)

    def test_cli_checks_both_workbook_layouts_and_rejects_stale_fields(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            data, _, view, _ = fixtures.CustomizationTests().fixture(root)
            (root / 'research-ledger.json').write_text(json.dumps(data), encoding='utf-8')
            path = root / 'saved.xlsx'
            expected = build_title(view)
            cmd = [sys.executable, '-X', 'utf8', str(Path(__file__).resolve().parents[1] / 'customization_title.py'),
                   str(root), '--verify-workbook', str(path)]
            for layout in ('Template', 'Product Details'):
                with self.subTest(layout=layout):
                    book = openpyxl.Workbook()
                    sheet = book.active
                    sheet.title = layout
                    if layout == 'Template':
                        for cell, text in expected['values'].items():
                            sheet[cell] = text
                        field, cell, token = 'Item Highlight', 'H8', '2TB/'
                    else:
                        # Vary the header order and positions to catch hard-coded column addresses.
                        sheet['B1'], sheet['F1'] = 'Item Highlight', 'Item Name'
                        sheet['B3'], sheet['F3'] = expected['item_highlight'], expected['item_name']
                        field, cell, token = 'Item Name', 'F3', ', Microsoft 365'
                    book.save(path)
                    result = subprocess.run(cmd, capture_output=True, encoding='utf-8')
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(json.loads(result.stdout), expected)
                    sheet[cell] = sheet[cell].value.replace(token, '')
                    book.save(path)
                    book.close()
                    bad = subprocess.run(cmd, capture_output=True, encoding='utf-8')
                    self.assertNotEqual(bad.returncode, 0)
                    self.assertIn(field, bad.stderr)

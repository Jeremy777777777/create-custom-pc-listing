"""Title layout, actual memory evidence, offer isolation and expanded template readback."""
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
                               'display': '16" 2K Touchscreen',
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
        name = 'HP OmniBook 3 Business & Student Laptop, 16" 2K Touchscreen, Ultra 7 255U'
        core = 'MegaPC Customized 8GB/16GB/32GB/64GB DDR5 RAM, 512GB/1TB/2TB/4TB SSD, Windows 11 Pro'
        for variant in (None, 'jtd', 'jtd-stylus'):
            with self.subTest(variant=variant):
                product = example()
                if variant:
                    product['giftSet'] = offer(variant)
                before = copy.deepcopy(product)
                title = build_title(product)
                self.assertEqual(product, before)
                highlight = ('Wi-Fi 7, ' + core + ' w/ JTD 5-Piece Accessory Bundle' if variant
                             else 'Wi-Fi 7, 1080p Webcam, Numeric Keypad, ' + core)
                self.assertEqual(title['values'], {'G8': name, 'H8': highlight})
                self.assertEqual(title['full_title'], name + ', ' + highlight)
                self.assertEqual(len(title['full_title']), 200 if variant else 198)
                self.assertEqual(len(highlight), 125 if variant else 123)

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
                    self.assertIn('MegaPC Customized 32GB ' + memory + ', 512GB/1TB/2TB/4TB SSD', h)
                    self.assertNotIn('8GB/', h)
                    self.assertEqual(h.endswith(' w/ JTD 5-Piece Accessory Bundle'), bool(variant))
                    self.assertLessEqual(len(h), 125)
                    self.assertLessEqual(len(title['full_title']), 200)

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
        self.assertEqual(t['item_name'].count('Gaming'), 1)
        self.assertIn('255U', t['item_name'])
        self.assertTrue(t['item_highlight'].startswith('Wi-Fi 7, MegaPC Customized 8GB/16GB/32GB/64GB DDR4 RAM'))
        p['customizationTitle']['series'] = 'Long ' * 20
        with self.assertRaises(ValueError):
            build_title(p)

    def test_cli_checks_both_saved_expanded_fields(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            data, _, view, _ = fixtures.CustomizationTests().fixture(root)
            (root / 'research-ledger.json').write_text(json.dumps(data), encoding='utf-8')
            path = root / 'expanded.xlsx'
            book = openpyxl.Workbook()
            sheet = book.active
            sheet.title = 'Template'
            expected = build_title(view)
            for cell, text in expected['values'].items():
                sheet[cell] = text
            book.save(path)
            cmd = [sys.executable, str(Path(__file__).resolve().parents[1] / 'customization_title.py'),
                   str(root), '--verify-workbook', str(path)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), expected)
            sheet['H8'] = sheet['H8'].value.replace('2TB/', '')
            book.save(path)
            book.close()
            bad = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn('Item Highlight', bad.stderr)

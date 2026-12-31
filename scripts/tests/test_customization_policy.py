"""Synthetic regression cases, not research evidence or outputs for a real SKU."""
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
import research_export as export
from customization_title import build_title
from customization_bullets import build_bullets
from customization_description import build_description
from listing_content import validate_listing
from product_metadata import listing_view
from reference_fixtures import write_audit
import test_research_export as fixtures


def configure(data, product, replaceable=True, memory_type='DDR5'):
    """Supply conspicuously synthetic inspected-hardware evidence, then compose copy."""
    ram = next(f for f in data['facts'] if f['attribute'] == 'RAM Memory Installed')
    ram.setdefault('evidence', {})['customization_ram'] = {
        'status': 'VERIFIED', 'replaceable': replaceable, 'memoryType': memory_type,
        'replaceabilitySource': 'https://example.test/synthetic-service-manual#memory',
        'memoryTypeSource': 'https://example.test/synthetic-parts#memory', 'reviewedDate': '2026-10-29'}
    technology = next(f for f in data['facts'] if f['attribute'] == 'RAM Memory Technology')
    technology.update(status='VERIFIED', final_value=memory_type)
    product['customizationTitle'] = {
        'series': 'Pro Micro', 'productType': 'Desktop', 'audience': 'business', 'features': []}
    product['customizationBullets'] = {
        'primary': {'heading': 'Compact Desktop', 'body': 'Keep your desk clear with a compact tower.'},
        'performance': 'Work on a presentation while reviewing spreadsheets.',
        'connectivity': 'Connect a monitor for side-by-side document review.'}
    product['customizationDescription'] = {
        'primary': {'heading': 'A Compact Desktop', 'body': 'Leave room on your desk for paperwork.'},
        'performance': {'heading': 'Switch Between Apps', 'body': 'Use the {cpu} to edit reports and review data.'},
        'experience': {'heading': 'Plan Your Desk', 'body': 'Place the desktop beside your monitor.'},
        'connectivity': {'heading': 'Connect a Monitor', 'body': 'Compare two documents side by side.'},
        'combined': {'heading': 'Set Up Your Desk', 'body': 'Connect a monitor to review documents.'}}
    view = listing_view(product, data)[0]
    title = build_title(view)
    for fact in data['facts']:
        if fact['attribute'] == 'Item Name':
            fact.update(status='VERIFIED', final_value=title['item_name'])
        elif fact['attribute'] == 'Item Highlight':
            fact.update(status='VERIFIED', final_value=title['item_highlight'])
        elif fact['attribute'] == 'Bullet Point':
            fact['final_value'] = build_bullets(view)['bullet_point']
        elif fact['attribute'] == 'Product Description':
            fact['final_value'] = build_description(view)['product_description']
    return view


def configure_workbook(data, root, replaceable=True, memory_type='DDR5'):
    """Persist reviewed copy inputs for the workbook CLI."""
    path = root/'product-facts.json'
    product = json.loads(path.read_text(encoding='utf-8'))
    view = configure(data, product, replaceable, memory_type)
    path.write_text(json.dumps(product), encoding='utf-8')
    return product, view


class CustomizationTests(unittest.TestCase):
    def fixture(self, root, replaceable=True, memory_type='DDR5'):
        book, data, old, ledger = fixtures.ResearchExportTests().full_fixture(root)
        book.close()
        product, view = configure_workbook(data, root, replaceable, memory_type)
        return data, product, view, ledger

    def projection(self, data):
        return export.project(data, [(m['sheet'], m['attribute']) for m in data['fields']])

    def check_title(self, projected, view, memory):
        name = projected[('Product Details', 'Item Name')]['value']
        highlight = projected[('Product Details', 'Item Highlight')]['value']
        self.assertTrue(name.startswith('Dell Pro Micro'))
        self.assertIn('265T', name)
        self.assertNotIn('QCM1250', name + highlight)
        self.assertLessEqual(len(name), 75)
        self.assertLessEqual(len(highlight), 125)
        self.assertIn('Business & Student, Microsoft 365', name)
        expected = f'MegaPC Customized Desktop {memory}, 512GB/1TB/2TB/4TB SSD'
        self.assertEqual(policy.copy_texts(view)['titleFragment'], expected)
        self.assertIn(expected, highlight)
        self.assertIn('Windows 11 Pro', highlight)

    def test_replaceable_ddr4_and_ddr5_have_full_choices_in_all_fields(self):
        for memory_type in ('DDR4', 'DDR5'):
            with self.subTest(memory_type=memory_type), tempfile.TemporaryDirectory() as scratch:
                data, product, view, _ = self.fixture(Path(scratch), True, memory_type)
                projected = self.projection(data)
                self.assertEqual(validate_listing(projected, view)['content'], 'PASS')
                self.check_title(projected, view, f'8GB/16GB/32GB/64GB {memory_type} RAM')
                for field in ('Bullet Point', 'Product Description'):
                    text = projected[('Product Details', field)]['value']
                    self.assertIn(policy.RAM_OPTIONS+' '+memory_type, text)
                    self.assertIn(policy.SSD_OPTIONS, text)
                self.assertEqual(product['selectedBaseConfiguration']['ramGB'], 16)
                self.assertEqual(projected[('Product Details', 'Hard Disk Size')]['value'], 256)

    def test_fixed_lpddr_generations_keep_capacity_and_no_ram_choices(self):
        for memory_type in ('LPDDR4X', 'LPDDR5', 'LPDDR5X'):
            with self.subTest(memory_type=memory_type), tempfile.TemporaryDirectory() as scratch:
                data, _, view, _ = self.fixture(Path(scratch), False, memory_type)
                projected = self.projection(data)
                validate_listing(projected, view)
                self.check_title(projected, view, f'16GB {memory_type}')
                self.assertNotIn('8GB/16GB/32GB/64GB', projected[('Product Details', 'Item Highlight')]['value'])
                for field in ('Bullet Point', 'Product Description'):
                    text = projected[('Product Details', field)]['value']
                    self.assertIn('16GB '+memory_type+' RAM (Fixed)', text)
                    self.assertNotIn(policy.RAM_OPTIONS, text)
                    self.assertIn(policy.SSD_OPTIONS, text)

    def test_video_call_and_project_recommendations_are_not_installed_vram(self):
        for replaceable, memory_type in ((True, 'DDR5'), (False, 'LPDDR5X')):
            with self.subTest(memory_type=memory_type), tempfile.TemporaryDirectory() as scratch:
                data, _, view, _ = self.fixture(Path(scratch), replaceable, memory_type)
                projected = self.projection(data)
                for key, value in (('Graphics Ram Size', 4), ('Graphics Ram Size Unit', 'GB')):
                    projected['Product Details', key] = {'value': value, 'status': 'VERIFIED'}
                text = projected['Product Details', 'Product Description']['value']
                self.assertIn('2TB for multiple video projects', text)
                self.assertEqual('16GB for video calls' in text, replaceable)
                self.assertEqual(validate_listing(projected, view)['content'], 'PASS')
                # A real, contradictory GPU claim outside the buying guidance still fails.
                view['customizationDescription']['performance']['body'] += ' Includes 8GB VRAM.'
                projected['Product Details', 'Product Description']['value'] = build_description(view)['product_description']
                with self.assertRaisesRegex(ValueError, 'VRAM'):
                    validate_listing(projected, view)

    def test_platform_maximum_does_not_filter_seller_ram_options(self):
        with tempfile.TemporaryDirectory() as scratch:
            data, _, view, _ = self.fixture(Path(scratch))
            projected = self.projection(data)
            projected[('Product Details', 'RAM Memory Maximum Size')].update(value=32, status='VERIFIED')
            projected[('Product Details', 'RAM Memory Maximum Size Unit')].update(value='GB', status='VERIFIED')
            validate_listing(projected, view)
            self.assertIn('64GB', policy.copy_texts(view)['titleFragment'])
            self.assertEqual(projected[('Product Details', 'RAM Memory Maximum Size')]['value'], 32)

    def test_missing_unknown_conflict_and_incomplete_evidence_do_not_guess_branch(self):
        with tempfile.TemporaryDirectory() as scratch:
            data, product, _, _ = self.fixture(Path(scratch))
            ram = next(f for f in data['facts'] if f['attribute'] == 'RAM Memory Installed')
            for status in ('TBD', 'CONFLICT', 'SOURCE_UNAVAILABLE'):
                ram['evidence']['customization_ram']['status'] = status
                with self.subTest(status=status), self.assertRaisesRegex(ValueError, 'unresolved'):
                    policy.research(product, data, required=True)
            ram['evidence'].pop('customization_ram')
            self.assertIsNone(policy.research(product, data))
            with self.assertRaisesRegex(ValueError, 'requires researched'):
                policy.research(product, data, required=True)

    def test_type_source_replaceability_and_cache_mismatches_fail(self):
        with tempfile.TemporaryDirectory() as scratch:
            data, product, view, _ = self.fixture(Path(scratch))
            for changes in ({'memoryType': 'DDR'}, {'replaceable': 'yes'}, {'memoryTypeSource': ''},
                            {'reviewedDate': '2099-01-01'}, {'memoryType': 'DDR4'}):
                changed = copy.deepcopy(data)
                next(f for f in changed['facts'] if f['attribute'] == 'RAM Memory Installed')['evidence']['customization_ram'].update(changes)
                with self.subTest(changes=changes), self.assertRaises(ValueError):
                    policy.research(product, changed, required=True)
            cached = copy.deepcopy(product)
            cached['customization'] = {**view['customization'], 'memoryType': 'DDR4'}
            with self.assertRaisesRegex(ValueError, 'cache disagrees'):
                listing_view(cached, data)

    def test_wrong_generation_unsupported_choices_and_wrong_installed_claim_fail(self):
        with tempfile.TemporaryDirectory() as scratch:
            data, _, view, _ = self.fixture(Path(scratch))
            for field in ('Item Highlight', 'Bullet Point', 'Product Description'):
                for transform in (lambda s: s.replace('DDR5', 'DDR4'),
                                  lambda s: s.replace('4TB', '8TB'),
                                  lambda s: s+'; 128GB RAM',
                                  lambda s: s+'; 2TB HDD',
                                  lambda s: s+'; 16GB LPDDR5 RAM'):
                    changed = self.projection(data)
                    record = changed[('Product Details', field)]
                    altered = transform(record['value'])
                    self.assertNotEqual(altered, record['value'])
                    record['value'] = altered
                    with self.subTest(field=field), self.assertRaises(ValueError):
                        validate_listing(changed, view)
            for extra in ('128GB RAM', '2TB HDD', '16GB LPDDR5 RAM'):
                changed = self.projection(data)
                changed[('Product Details', 'Item Name')]['value'] += ', ' + extra
                with self.subTest(extra=extra), self.assertRaises(ValueError):
                    validate_listing(changed, view)

    def test_fixed_ram_cannot_advertise_selectable_ram(self):
        with tempfile.TemporaryDirectory() as scratch:
            data, _, view, _ = self.fixture(Path(scratch), False, 'LPDDR5X')
            changed = self.projection(data)
            changed[('Product Details', 'Bullet Point')]['value'] += '; '+policy.RAM_OPTIONS+' LPDDR5X RAM Options'
            with self.assertRaises(ValueError):
                validate_listing(changed, view)

    def test_saved_workbooks_and_real_cli_use_researched_branch_and_readback(self):
        for replaceable, memory_type in ((True, 'DDR5'), (False, 'LPDDR5X')):
            with self.subTest(memory_type=memory_type), tempfile.TemporaryDirectory() as scratch:
                root = Path(scratch)
                data, product, view, ledger = self.fixture(root, replaceable, memory_type)
                for fact in data['facts']:
                    fact.setdefault('evidence', {})['research_trace'] = {
                        'version': 1, 'field_class': 'DERIVED_COPY' if fact['attribute'] in ('Item Name', 'Item Highlight', 'Bullet Point', 'Product Description') else 'TECHNICAL',
                        'reason': 'SYNTHETIC TEST ONLY; tests recorded coverage, not actual research',
                        'basis': 'Synthetic known fixture inputs and seller policy',
                        'start': 'REUSE_VERIFIED', 'start_basis': 'Synthetic fixture input, no real OEM query',
                        'outcome': 'CONFIRMED' if fact['status'] == 'VERIFIED' else 'NOT_APPLICABLE',
                        'routes': [{'route': 'OEM_MODEL', 'query': 'synthetic exact model',
                                    'reference': 'https://example.test/synthetic', 'reviewed_date': '2026-10-29',
                                    'result': 'REVIEWED', 'detail': 'Synthetic test fixture only'}]}
                ledger.write_text(json.dumps(data), encoding='utf-8')
                write_audit(ledger)
                output = root/'TEST_LISTING_DRAFT.xlsx'
                command = [sys.executable, str(export.ROOT/'scripts/research_export.py'), '--ledger', str(ledger),
                           '--workbook', str(output), '--write-workbook', '--legacy-fcc-workbook', '--stage', 'LISTING_DRAFT']
                result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8')
                self.assertEqual(result.returncode, 0, result.stderr)
                checked = export.run(export.ROOT/'assets/listing-workbook-template.xlsx', ledger, output,
                                     'draft', stage='LISTING_DRAFT', check_copy=True)
                self.assertEqual(checked['result'], 'DRAFT_PROJECTION_PASS')
                saved = openpyxl.load_workbook(output)
                values = {saved['Product Details'].cell(1, c).value: saved['Product Details'].cell(3, c).value
                          for c in range(2, saved['Product Details'].max_column+1)}
                policy.validate_copy(values, view)
                title = build_title(view)
                self.assertEqual(values['Item Name'], title['item_name'])
                self.assertEqual(values['Item Highlight'], title['item_highlight'])
                self.assertEqual(values['RAM Memory Installed'], 16)
                self.assertEqual(values['Hard Disk Size'], 256)
                self.assertEqual(len(values['Bullet Point'].split('\n\n')), 5)
                self.assertEqual(values['Product Description'], build_description(view)['product_description'])
                for heading in policy.fragments(view).values():
                    self.assertIn(f'<strong>{heading}</strong><br/>', values['Product Description'])
                self.assertTrue(values['Product Description'].endswith(values['Bullet Point'].split('\n\n')[0]))
                saved.close()

    def test_new_listing_writer_rejects_missing_ram_research_without_output(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            book, _, _, ledger = fixtures.ResearchExportTests().full_fixture(root)
            book.close()
            output = root/'new.xlsx'
            with self.assertRaisesRegex(ValueError, 'requires researched'):
                export.write_workbook(export.ROOT/'assets/listing-workbook-template.xlsx', ledger, output, stage='LISTING_DRAFT')
            self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()

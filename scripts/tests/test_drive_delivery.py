import copy
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import drive_delivery as d
from delivery_context import FOLDER, STORAGE_POLICY


class DriveDeliveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.product = Path(self.tmp.name) / 'VL-TEST'
        self.product.mkdir()
        (self.product / 'PT01.png').write_bytes(b'fixture bytes')
        self.plan = d.plan(self.product, 'run-1', ['PT01.png'])
        item = self.plan['files'][0]
        self.readbacks = {'files': [{'relativePath': 'PT01.png', 'id': 'file-1',
            'name': 'PT01.png', 'parents': ['folder-1'], 'mimeType': 'image/png',
            'size': str(item['size']), 'md5Checksum': item['md5'],
            'webViewLink': 'https://drive.google.com/file/d/file-1/view',
            'readBackAtUtc': datetime.now(timezone.utc).isoformat()}]}
        self.destinations = {'PT01.png': 'folder-1'}

    def test_valid_readback_is_storage_only(self):
        receipt = d.verify(self.product, self.plan, self.readbacks, self.destinations)
        self.assertEqual(receipt['deliveryState'], 'DRIVE_BYTES_MATCHED_CONTEXT_UNCHECKED')
        self.assertEqual(receipt['qaStatus'], 'UNCHANGED_BY_STORAGE_VERIFICATION')

    def variant_context(self):
        policy = json.loads(STORAGE_POLICY.read_text(encoding='utf-8'))
        project = policy['projectFolderId']
        products = policy['productsFolderId']
        topology = [
            (project, 'Project', []), (products, '20_PRODUCTS', [project]),
            ('product', self.product.name, [products]), ('images', '02_IMAGES', ['product']),
            ('custom', 'customization', ['images']), ('original', 'brand', ['images']),
        ]
        return {
            'productId': self.product.name, 'serialsUsed': False, 'fileRoles': {'PT01.png': 'IMAGE'},
            'folders': [
                {'id': folder_id, 'name': name, 'parents': parents, 'mimeType': FOLDER,
                 'readBackAtUtc': datetime.now(timezone.utc).isoformat()}
                for folder_id, name, parents in topology
            ],
            'privacyChecks': {'PT01.png': {
                'state': 'DELIVERY_PRIVACY_SCREEN_PASS', 'inputSha256': self.plan['files'][0]['sha256'],
                'manualReviewRequired': False, 'serialInventoryDeclared': False,
            }},
        }

    def test_customized_images_plan_and_verify_the_variant_child(self):
        self.assertEqual(self.plan['imageFolderPath'], '02_IMAGES/customization')
        context = self.variant_context()
        for parent in ('custom', 'images', 'original'):
            with self.subTest(parent=parent):
                self.readbacks['files'][0]['parents'] = [parent]
                self.destinations['PT01.png'] = parent
                if parent == 'custom':
                    verified = d.verify(self.product, self.plan, self.readbacks, self.destinations, context)
                    self.assertEqual(verified['deliveryState'], 'DRIVE_DELIVERY_VERIFIED')
                else:
                    with self.assertRaisesRegex(ValueError, 'product/role chain'):
                        d.verify(self.product, self.plan, self.readbacks, self.destinations, context)
        self.readbacks['files'][0]['parents'] = ['custom']
        self.destinations['PT01.png'] = 'custom'
        context['folders'][4]['parents'] = ['different-images-folder']
        with self.assertRaisesRegex(ValueError, 'role folder chain'):
            d.verify(self.product, self.plan, self.readbacks, self.destinations, context)

    def test_explicit_megapc_own_brand_keeps_its_storage_route(self):
        facts = {'listingMode': 'MEGAPC_OWN_BRAND', 'identity': {'oemBrand': 'MegaPC'},
                 'ownBrandAuthority': 'Synthetic seller authorization'}
        (self.product/'product-facts.json').write_text(json.dumps(facts), encoding='utf-8')
        self.plan = d.plan(self.product, 'own-brand', ['PT01.png'])
        self.assertEqual(self.plan['imageFolderPath'], '02_IMAGES')
        self.readbacks['files'][0].update(parents=['images'], readBackAtUtc=datetime.now(timezone.utc).isoformat())
        self.destinations['PT01.png'] = 'images'
        receipt = d.verify(self.product, self.plan, self.readbacks, self.destinations, self.variant_context())
        self.assertEqual(receipt['deliveryState'], 'DRIVE_DELIVERY_VERIFIED')

    def test_metadata_only_and_wrong_destination_or_checksum_fail(self):
        for key, value in [('md5Checksum', None), ('md5Checksum', '0' * 32),
                           ('parents', ['wrong']), ('size', '0'),
                           ('webViewLink', 'https://drive.google.com/file/d/another/view'),
                           ('readBackAtUtc', '2020-01-01T00:00:00Z')]:
            with self.subTest(key=key, value=value):
                rows = copy.deepcopy(self.readbacks)
                rows['files'][0][key] = value
                with self.assertRaises(ValueError):
                    d.verify(self.product, self.plan, rows, self.destinations)

    def test_changed_bytes_and_incomplete_scope_fail(self):
        with self.assertRaises(ValueError):
            d.verify(self.product, self.plan, {'files': []}, self.destinations)
        (self.product / 'PT01.png').write_bytes(b'new bytes')
        with self.assertRaisesRegex(ValueError, 'changed'):
            d.verify(self.product, self.plan, self.readbacks, self.destinations)

    def test_traversal_and_case_collisions_fail(self):
        for names in [['../PT01.png'], ['PT01.png', 'pt01.png'], ['C:/private.png']]:
            with self.assertRaises(ValueError):
                d.plan(self.product, 'run-1', names)

    def test_drive_readme_excludes_zip_archives(self):
        (self.product / 'backup.zip').write_bytes(b'local backup')
        with self.assertRaisesRegex(ValueError, 'ZIP backups stay local'):
            d.plan(self.product, 'run-1', ['backup.zip'])

    def test_original_xlsx_office_preview_keeps_original_mime_and_id(self):
        (self.product / 'review.xlsx').write_bytes(b'original workbook fixture')
        plan = d.plan(self.product, 'run-2', ['review.xlsx'])
        item = plan['files'][0]
        remote = {'relativePath': 'review.xlsx', 'id': 'office-1', 'name': 'review.xlsx',
                  'parents': ['folder-1'], 'mimeType': item['mimeType'], 'size': item['size'],
                  'downloadedSha256': item['sha256'],
                  'webViewLink': 'https://docs.google.com/spreadsheets/d/office-1/edit?rtpof=true',
                  'readBackAtUtc': datetime.now(timezone.utc).isoformat()}
        receipt = d.verify(self.product, plan, {'files': [remote]}, {'review.xlsx': 'folder-1'})
        self.assertEqual(receipt['files'][0]['mimeType'], 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        remote['webViewLink'] = 'https://docs.google.com/spreadsheets/d/wrong-file/edit'
        with self.assertRaises(ValueError):
            d.verify(self.product, plan, {'files': [remote]}, {'review.xlsx': 'folder-1'})


if __name__ == '__main__':
    unittest.main()

import tempfile
import unittest
from email.message import EmailMessage
from pathlib import Path

from extract_attachments import AttachmentExtractor


class AttachmentNameTests(unittest.TestCase):
    def extract(self, folder, names, metadata):
        message = EmailMessage()
        message['Subject'] = 'Archive'
        message.set_content('Body')
        for index, name in enumerate(names):
            message.add_attachment(bytes([index]), maintype='application',
                                   subtype='octet-stream', filename=name)
        source = folder / 'sample.eml'
        source.write_bytes(message.as_bytes())
        extractor = AttachmentExtractor(folder, folder, {'metadata': metadata})
        try:
            extractor.process_eml_file(source)
        finally:
            extractor.close()
        return folder / 'sample'

    def test_metadata_does_not_replace_attachments(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = self.extract(Path(tmp), ['metadata_1.txt', 'metadata.txt', 'METADATA.TXT'], True)
            self.assertIn('Subject: Archive', (output / 'metadata.txt').read_text(encoding='utf-8'))
            self.assertEqual((output / 'metadata_1.txt').read_bytes(), bytes([0]))
            self.assertEqual((output / 'metadata_2.txt').read_bytes(), bytes([1]))
            self.assertEqual((output / 'METADATA_3.TXT').read_bytes(), bytes([2]))

    def test_metadata_name_available_without_option(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = self.extract(Path(tmp), ['metadata.txt'], False)
            self.assertEqual((output / 'metadata.txt').read_bytes(), bytes([0]))

    def test_duplicate_multibyte_names_fit_the_filesystem_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            name = '\u3042' * 83 + 'ab.txt'
            output = self.extract(Path(tmp), [name, name, name], False)
            files = sorted(output.glob('*.txt'))
            self.assertEqual(len(files), 3)
            self.assertCountEqual([path.read_bytes() for path in files], [bytes([i]) for i in range(3)])
            self.assertTrue(all(len(path.name.encode('utf-8')) <= 255 for path in files))

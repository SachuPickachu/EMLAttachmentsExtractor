#!/usr/bin/env python3
"""
EML Attachment Extractor

Extracts attachments from EML files exported from Thunderbird.
Creates organized folder structure and comprehensive log file.
"""

import argparse
import email
import email.header
import email.policy
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple


class AttachmentExtractor:
    """Main class for extracting attachments from EML files."""
    
    def __init__(self, input_folder: Path, output_folder: Path, config: Dict, progress_callback: Optional[Callable[[str], None]] = None):
        self.input_folder = Path(input_folder)
        self.output_folder = Path(output_folder)
        self.config = config
        self.progress_callback = progress_callback  # Optional callback for GUI updates
        self.log_file = None
        self.log_path = None
        self.stats = {
            'total_found': 0,
            'total_processed': 0,
            'successful': 0,
            'partial_success': 0,
            'failed': 0,
            'skipped': 0,
            'total_attachments': 0
        }
        
    def initialize_log(self) -> None:
        """Initialize log file with ISO timestamp in the name."""
        timestamp = datetime.now().strftime('%Y-%m-%dT%H-%M-%S')
        log_filename = f'output-{timestamp}.log'
        self.log_path = self.output_folder / log_filename
        
        # Ensure output folder exists
        self.output_folder.mkdir(parents=True, exist_ok=True)
        
        # Create log file
        self.log_file = open(self.log_path, 'w', encoding='utf-8')
        self.log_entry(f'=== EML Attachment Extraction Log ===')
        self.log_entry(f'Started: {datetime.now().isoformat()}')
        self.log_entry(f'Input Folder: {self.input_folder.absolute()}')
        self.log_entry(f'Output Folder: {self.output_folder.absolute()}')
        self.log_entry(f'Recursive: {self.config.get("recursive", False)}')
        self.log_entry(f'Force Reprocess: {self.config.get("force", False)}')
        self.log_entry(f'Include Inline: {self.config.get("include_inline", False)}')
        self.log_entry(f'Save Metadata: {self.config.get("metadata", False)}')
        self.log_entry('')
        
    def log_entry(self, message: str, verbose_only: bool = False) -> None:
        """Write log entry immediately (flush to disk)."""
        if verbose_only and not self.config.get('verbose', False):
            return
            
        timestamp = datetime.now().strftime('%Y-%m-%dT%H-%M-%S')
        log_line = f'[{timestamp}] {message}\n'
        if self.log_file:
            self.log_file.write(log_line)
            self.log_file.flush()
        
        # Call progress callback for GUI updates
        if self.progress_callback:
            self.progress_callback(message)
        
        # Also print to console for progress indication
        if not verbose_only or self.config.get('verbose', False):
            print(message)
    
    def sanitize_filename(self, filename: str, max_length: int = 200) -> str:
        """Sanitize filename for filesystem compatibility."""
        if not filename:
            return 'unnamed'
            
        # Remove or replace invalid characters
        invalid_chars = '<>:"/\\|?*'
        sanitized = filename
        for char in invalid_chars:
            sanitized = sanitized.replace(char, '_')
        
        # Remove leading/trailing dots and spaces
        sanitized = sanitized.strip('. ')
        
        # Handle Windows reserved names
        reserved = ['CON', 'PRN', 'AUX', 'NUL'] + [f'COM{i}' for i in range(1, 10)] + [f'LPT{i}' for i in range(1, 10)]
        if sanitized.upper() in reserved:
            sanitized = f'_{sanitized}'
        
        # Truncate if too long (preserve extension)
        if len(sanitized) > max_length:
            name, ext = os.path.splitext(sanitized)
            max_name_length = max_length - len(ext)
            sanitized = name[:max_name_length] + ext
        
        # Ensure not empty
        if not sanitized:
            sanitized = 'unnamed'
            
        return sanitized
    
    def generate_attachment_name(self, content_type: str, index: int) -> str:
        """Generate attachment name from Content-Type when filename is missing."""
        # Extract main type and subtype
        if '/' in content_type:
            main_type, subtype = content_type.split('/', 1)
            subtype = subtype.split(';')[0].strip()  # Remove parameters
        else:
            main_type = content_type
            subtype = 'bin'
        
        # Map common types to extensions
        extension_map = {
            'pdf': 'pdf',
            'jpeg': 'jpg',
            'jpg': 'jpg',
            'png': 'png',
            'gif': 'gif',
            'zip': 'zip',
            'x-zip-compressed': 'zip',
            'msword': 'doc',
            'vnd.openxmlformats-officedocument.wordprocessingml.document': 'docx',
            'vnd.ms-excel': 'xls',
            'vnd.openxmlformats-officedocument.spreadsheetml.sheet': 'xlsx',
            'vnd.ms-powerpoint': 'ppt',
            'vnd.openxmlformats-officedocument.presentationml.presentation': 'pptx',
            'plain': 'txt',
            'html': 'html',
            'xml': 'xml',
            'json': 'json'
        }
        
        ext = extension_map.get(subtype.lower(), 'bin')
        return f'attachment_{index:03d}.{ext}'
    
    def check_disk_space(self, required_size: int = 0) -> Tuple[bool, str]:
        """Check available disk space. Returns (has_space, message)."""
        try:
            stat = shutil.disk_usage(self.output_folder)
            free_space = stat.free
            
            if required_size > 0 and free_space < required_size:
                return False, f'Insufficient disk space. Required: {required_size / (1024**3):.2f} GB, Available: {free_space / (1024**3):.2f} GB'
            
            # Warn if less than 100MB free
            if free_space < 100 * 1024 * 1024:
                return True, f'Warning: Low disk space. Available: {free_space / (1024**3):.2f} GB'
            
            return True, ''
        except Exception as e:
            return True, f'Could not check disk space: {str(e)}'
    
    def parse_eml_file(self, eml_path: Path) -> Optional[email.message.EmailMessage]:
        """Parse EML file and return email object."""
        try:
            with open(eml_path, 'rb') as f:
                msg = email.message_from_bytes(f.read(), policy=email.policy.default)
            return msg
        except Exception as e:
            return None
    
    @staticmethod
    def _attachment_name(filename: str, counter: int) -> str:
        """Leave room for the duplicate suffix on filesystems with a 255-byte limit."""
        stem, ext = os.path.splitext(filename)
        suffix = f'_{counter}' if counter else ''
        available = 255 - len(suffix)
        if len((stem[:1] + ext).encode('utf-8')) > available:
            stem, ext = filename, ''
        limit = available - len(ext.encode('utf-8'))
        stem = stem.encode('utf-8')[:limit].decode('utf-8', errors='ignore')
        return f'{stem}{suffix}{ext}'

    def extract_attachments(self, email_obj: email.message.EmailMessage, 
                          output_folder: Path) -> Tuple[List[str], List[str]]:
        """Extract attachments from email object.
        
        Returns: (successful_attachments, failed_attachments)
        Each item is a tuple (filename, size_bytes, error_message)
        """
        successful = []
        failed = []
        # Metadata is written after extraction. Reserve its name before
        # assigning attachment names, including on case-insensitive volumes.
        existing_files = {'metadata.txt'} if self.config.get('metadata', False) else set()
        attachment_index = 0
        
        def process_part(part, is_inline_allowed: bool = False):
            nonlocal attachment_index
            
            # Check if this is an attachment
            content_disposition = part.get('Content-Disposition', '')
            is_attachment = 'attachment' in content_disposition.lower()
            is_inline = 'inline' in content_disposition.lower()
            
            # Skip if not an attachment (unless inline is allowed)
            if not is_attachment:
                if not (is_inline_allowed and is_inline):
                    return
            
            # Get filename
            filename = None
            if part.get_filename():
                filename = email.header.decode_header(part.get_filename())[0][0]
                if isinstance(filename, bytes):
                    filename = filename.decode('utf-8', errors='replace')
            
            # Generate filename if missing
            if not filename:
                content_type = part.get_content_type() or 'application/octet-stream'
                filename = self.generate_attachment_name(content_type, attachment_index)
                attachment_index += 1
            
            # Sanitize filename
            filename = self.sanitize_filename(filename)
            
            # Handle duplicates
            original_filename = filename
            counter = 0
            filename = self._attachment_name(original_filename, counter)
            while filename.casefold() in existing_files:
                counter += 1
                filename = self._attachment_name(original_filename, counter)
            
            existing_files.add(filename.casefold())
            
            # Extract attachment data
            try:
                payload = part.get_payload(decode=True)
                if payload is None:
                    failed.append((original_filename, 0, 'No payload data'))
                    return
                
                # Check file size for warning
                file_size = len(payload)
                if file_size > 100 * 1024 * 1024:  # > 100MB
                    self.log_entry(f'  Warning: Large file detected: {filename} ({file_size / (1024**2):.2f} MB)', verbose_only=True)
                
                # Save attachment
                attachment_path = output_folder / filename
                with open(attachment_path, 'wb') as f:
                    f.write(payload)
                
                successful.append((filename, file_size, None))
                self.stats['total_attachments'] += 1
                
            except Exception as e:
                failed.append((original_filename, 0, str(e)))
        
        # Process all parts
        if email_obj.is_multipart():
            for part in email_obj.walk():
                process_part(part, self.config.get('include_inline', False))
        else:
            # Single part message - check if it's an attachment
            content_disposition = email_obj.get('Content-Disposition', '')
            if 'attachment' in content_disposition.lower() or self.config.get('include_inline', False):
                process_part(email_obj, self.config.get('include_inline', False))
        
        return successful, failed
    
    def save_metadata(self, email_obj: email.message.EmailMessage, output_folder: Path) -> None:
        """Save email metadata to metadata.txt."""
        metadata_lines = []
        
        # Extract metadata
        subject = email_obj.get('Subject', 'N/A')
        if subject:
            decoded_subject = email.header.decode_header(subject)[0][0]
            if isinstance(decoded_subject, bytes):
                decoded_subject = decoded_subject.decode('utf-8', errors='replace')
            metadata_lines.append(f'Subject: {decoded_subject}')
        
        sender = email_obj.get('From', 'N/A')
        if sender:
            decoded_sender = email.header.decode_header(sender)[0][0]
            if isinstance(decoded_sender, bytes):
                decoded_sender = decoded_sender.decode('utf-8', errors='replace')
            metadata_lines.append(f'From: {decoded_sender}')
        
        to = email_obj.get('To', 'N/A')
        if to:
            decoded_to = email.header.decode_header(to)[0][0]
            if isinstance(decoded_to, bytes):
                decoded_to = decoded_to.decode('utf-8', errors='replace')
            metadata_lines.append(f'To: {decoded_to}')
        
        date = email_obj.get('Date', 'N/A')
        if date:
            metadata_lines.append(f'Date: {date}')
        
        cc = email_obj.get('Cc', '')
        if cc:
            decoded_cc = email.header.decode_header(cc)[0][0]
            if isinstance(decoded_cc, bytes):
                decoded_cc = decoded_cc.decode('utf-8', errors='replace')
            metadata_lines.append(f'Cc: {decoded_cc}')
        
        # Save to file
        metadata_path = output_folder / 'metadata.txt'
        with open(metadata_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(metadata_lines))
    
    def process_eml_file(self, eml_path: Path) -> None:
        """Process a single EML file."""
        eml_name = eml_path.name
        self.log_entry(f'Processing: {eml_name}')
        
        # Create output folder name from EML filename
        eml_stem = eml_path.stem  # filename without extension
        folder_name = self.sanitize_filename(eml_stem)
        output_folder = self.output_folder / folder_name
        
        # Check if already processed
        if output_folder.exists() and not self.config.get('force', False):
            self.log_entry(f'[SKIPPED] {eml_name}')
            self.log_entry(f'  Reason: Already processed (folder exists)')
            self.log_entry(f'  Use --force to reprocess')
            self.stats['skipped'] += 1
            return
        
        # Force reprocess: delete existing folder
        if output_folder.exists() and self.config.get('force', False):
            try:
                shutil.rmtree(output_folder)
                self.log_entry(f'  Removed existing folder for reprocessing', verbose_only=True)
            except Exception as e:
                self.log_entry(f'  Warning: Could not remove existing folder: {str(e)}', verbose_only=True)
        
        # Create output folder
        try:
            output_folder.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            self.log_entry(f'[FAILED] {eml_name}')
            self.log_entry(f'  Error: Could not create output folder: {str(e)}')
            self.stats['failed'] += 1
            return
        
        # Parse EML file
        email_obj = self.parse_eml_file(eml_path)
        if email_obj is None:
            self.log_entry(f'[FAILED] {eml_name}')
            self.log_entry(f'  Error: Unable to parse EML file')
            self.stats['failed'] += 1
            return
        
        # Extract attachments
        successful, failed = self.extract_attachments(email_obj, output_folder)
        
        # Save metadata if requested
        if self.config.get('metadata', False):
            try:
                self.save_metadata(email_obj, output_folder)
            except Exception as e:
                self.log_entry(f'  Warning: Could not save metadata: {str(e)}', verbose_only=True)
        
        # Log results
        total_attachments = len(successful) + len(failed)
        
        if failed and successful:
            # Partial success
            self.log_entry(f'[PARTIAL_SUCCESS] {eml_name}')
            self.log_entry(f'  - Attachments extracted: {len(successful)}/{total_attachments}')
            self.log_entry(f'  - Output folder: {output_folder.relative_to(self.output_folder)}')
            
            if self.config.get('verbose', False):
                if successful:
                    self.log_entry(f'  - Successfully extracted:')
                    for filename, size, _ in successful:
                        size_mb = size / (1024**2) if size > 0 else 0
                        self.log_entry(f'    * {filename} ({size_mb:.2f} MB)')
                
                if failed:
                    self.log_entry(f'  - Failed:')
                    for filename, _, error in failed:
                        self.log_entry(f'    * {filename}: {error}')
            
            self.stats['partial_success'] += 1
            self.stats['total_processed'] += 1
            
        elif failed and not successful:
            # All failed
            self.log_entry(f'[FAILED] {eml_name}')
            self.log_entry(f'  - Error: Failed to extract all attachments')
            if self.config.get('verbose', False) and failed:
                self.log_entry(f'  - Errors:')
                for filename, _, error in failed:
                    self.log_entry(f'    * {filename}: {error}')
            self.stats['failed'] += 1
            self.stats['total_processed'] += 1
            
        else:
            # Success (including 0 attachments)
            self.log_entry(f'[SUCCESS] {eml_name}')
            self.log_entry(f'  - Attachments extracted: {len(successful)}/{total_attachments}')
            self.log_entry(f'  - Output folder: {output_folder.relative_to(self.output_folder)}')
            
            if len(successful) == 0:
                self.log_entry(f'  - Note: No attachments found')
            elif self.config.get('verbose', False):
                self.log_entry(f'  - Files:')
                for filename, size, _ in successful:
                    size_mb = size / (1024**2) if size > 0 else 0
                    self.log_entry(f'    * {filename} ({size_mb:.2f} MB)')
            
            self.stats['successful'] += 1
            self.stats['total_processed'] += 1
    
    def find_eml_files(self) -> List[Path]:
        """Find all EML files in input folder."""
        eml_files = []
        
        if self.config.get('recursive', False):
            pattern = '**/*.eml'
        else:
            pattern = '*.eml'
        
        eml_files = list(self.input_folder.glob(pattern))
        self.stats['total_found'] = len(eml_files)
        return sorted(eml_files)
    
    def process_all(self) -> None:
        """Process all EML files."""
        # Check disk space
        has_space, space_msg = self.check_disk_space()
        if space_msg:
            self.log_entry(space_msg)
        if not has_space:
            self.log_entry('CRITICAL: Insufficient disk space. Stopping.')
            return
        
        # Find EML files
        eml_files = self.find_eml_files()
        
        if not eml_files:
            self.log_entry('No EML files found in input folder.')
            return
        
        self.log_entry(f'Found {len(eml_files)} EML file(s) to process.')
        self.log_entry('')
        
        # Process each file
        for eml_file in eml_files:
            try:
                self.process_eml_file(eml_file)
            except Exception as e:
                # Critical error - stop immediately
                self.log_entry(f'[CRITICAL ERROR] {eml_file.name}')
                self.log_entry(f'  Error: {str(e)}')
                self.log_entry('Stopping due to critical error.')
                if self.config.get('verbose', False):
                    import traceback
                    self.log_entry(f'  Traceback: {traceback.format_exc()}')
                break
        
        # Write summary
        self.write_summary()
    
    def write_summary(self) -> None:
        """Write final summary to log."""
        self.log_entry('')
        self.log_entry('=== Summary ===')
        self.log_entry(f'Completed: {datetime.now().isoformat()}')
        self.log_entry(f'Total files found: {self.stats["total_found"]}')
        self.log_entry(f'Total files processed: {self.stats["total_processed"]}')
        self.log_entry(f'Successful: {self.stats["successful"]}')
        self.log_entry(f'Partial Success: {self.stats["partial_success"]}')
        self.log_entry(f'Failed: {self.stats["failed"]}')
        self.log_entry(f'Skipped: {self.stats["skipped"]}')
        self.log_entry(f'Total attachments extracted: {self.stats["total_attachments"]}')
    
    def close(self) -> None:
        """Close log file."""
        if self.log_file:
            self.log_file.close()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Extract attachments from EML files exported from Thunderbird.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Default usage (uses ./eml_files/ folder)
  python extract_attachments.py
  
  # Specify input folder
  python extract_attachments.py --input ./my_eml_files/
  
  # Force reprocess existing folders
  python extract_attachments.py --input ./eml_files/ --force
  
  # Include inline attachments and save metadata
  python extract_attachments.py --input ./eml_files/ --include-inline --metadata
  
  # Recursive scanning with verbose logging
  python extract_attachments.py --input ./eml_files/ --recursive --verbose
        """
    )
    
    parser.add_argument(
        '--input', '-i',
        type=str,
        default='./eml_files/',
        help='Input folder containing EML files (default: ./eml_files/)'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default='./extracted_attachments/',
        help='Output folder for extracted attachments (default: ./extracted_attachments/)'
    )
    
    parser.add_argument(
        '--force', '-f',
        action='store_true',
        help='Force reprocess already extracted files (delete existing folders)'
    )
    
    parser.add_argument(
        '--recursive', '-r',
        action='store_true',
        help='Recursively scan subdirectories for EML files'
    )
    
    parser.add_argument(
        '--include-inline', '--inline',
        action='store_true',
        dest='include_inline',
        help='Extract inline attachments (embedded images in HTML emails)'
    )
    
    parser.add_argument(
        '--metadata', '-m',
        action='store_true',
        help='Save email metadata (subject, sender, date) as metadata.txt'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging (detailed information)'
    )
    
    args = parser.parse_args()
    
    # Validate input folder
    input_path = Path(args.input)
    if not input_path.exists():
        print(f'Error: Input folder does not exist: {input_path.absolute()}')
        sys.exit(1)
    
    if not input_path.is_dir():
        print(f'Error: Input path is not a directory: {input_path.absolute()}')
        sys.exit(1)
    
    # Create extractor
    config = {
        'force': args.force,
        'recursive': args.recursive,
        'include_inline': args.include_inline,
        'metadata': args.metadata,
        'verbose': args.verbose
    }
    
    extractor = AttachmentExtractor(input_path, Path(args.output), config)
    
    try:
        extractor.initialize_log()
        extractor.process_all()
    except KeyboardInterrupt:
        extractor.log_entry('')
        extractor.log_entry('Interrupted by user.')
        extractor.write_summary()
    except Exception as e:
        extractor.log_entry('')
        extractor.log_entry(f'Fatal error: {str(e)}')
        if args.verbose:
            import traceback
            extractor.log_entry(f'Traceback: {traceback.format_exc()}')
        extractor.write_summary()
    finally:
        extractor.close()


if __name__ == '__main__':
    main()

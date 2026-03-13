#!/usr/bin/env python3
"""
Auto-MarkItDown Batch Converter
===============================
A robust, multi-threaded batch converter for converting files to Markdown format.

Features:
- Recursive directory scanning
- Multi-threaded parallel processing
- Graceful error handling
- Progress tracking
- Conversion report generation
- Skip unsupported formats
- Preserve existing .md files

Author: Super-Skill V3.4
Date: 2026-03-13
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable, Dict, List, Optional, Set, Tuple

# MarkItDown import
try:
    from markitdown import MarkItDown
    from markitdown._markitdown import UnsupportedFormatException
except ImportError:
    print("ERROR: MarkItDown not installed. Run: pip install markitdown")
    sys.exit(1)

# Type alias for result
DocumentConverterResult = type  # Will be set properly at runtime


# ============================================================================
# Configuration & Constants
# ============================================================================

# Supported file extensions (lowercase)
# Note: Actual support depends on MarkItDown installation
SUPPORTED_EXTENSIONS = {
    # Documents
    '.pdf', '.docx', '.doc', '.pptx', '.ppt', '.xlsx', '.xls', '.csv',
    # Images
    '.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.webp',
    # Text & Code
    '.txt', '.html', '.htm', '.xml', '.json', '.md', '.rst',
    # Archives
    '.zip',
    # E-books
    '.epub',
    # Audio/Video (requires additional dependencies - may not work)
    '.wav', '.mp3', '.m4a',
}

# Extensions to skip (output or system files)
SKIP_EXTENSIONS = {'.md', '.tmp', '.bak', '.log', '.cache'}

# Default configuration
DEFAULT_MAX_WORKERS = 8
DEFAULT_CHUNK_SIZE = 100


# ============================================================================
# Data Classes
# ============================================================================

@dataclass
class ConversionStats:
    """Statistics for conversion operations."""
    total_files: int = 0
    successful: int = 0
    failed: int = 0
    skipped: int = 0
    unsupported: int = 0
    start_time: float = 0.0
    end_time: float = 0.0

    @property
    def duration(self) -> float:
        return self.end_time - self.start_time if self.end_time > 0 else 0.0

    @property
    def success_rate(self) -> float:
        if self.total_files == 0:
            return 0.0
        return (self.successful / self.total_files) * 100


@dataclass
class ConversionResult:
    """Result of a single file conversion."""
    source_path: Path
    target_path: Path
    success: bool
    error_message: Optional[str] = None
    skipped_reason: Optional[str] = None


@dataclass
class ConversionReport:
    """Complete conversion report."""
    stats: ConversionStats
    results: List[ConversionResult] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def add_result(self, result: ConversionResult) -> None:
        self.results.append(result)
        if result.error_message:
            self.errors.append(f"{result.source_path}: {result.error_message}")


# ============================================================================
# Progress Tracker (Thread-Safe)
# ============================================================================

class ProgressTracker:
    """Thread-safe progress tracker for real-time updates."""

    def __init__(self, total: int, update_interval: float = 0.5):
        self.total = total
        self.processed = 0
        self.update_interval = update_interval
        self.lock = threading.Lock()
        self.last_update = 0.0

    def increment(self, amount: int = 1) -> int:
        with self.lock:
            self.processed += amount
            return self.processed

    def should_update(self) -> bool:
        now = time.time()
        if now - self.last_update >= self.update_interval:
            self.last_update = now
            return True
        return False

    def get_progress(self) -> Tuple[int, int, float]:
        with self.lock:
            percentage = (self.processed / self.total * 100) if self.total > 0 else 0
            return self.processed, self.total, percentage


# ============================================================================
# Core Converter
# ============================================================================

class MarkItDownBatchConverter:
    """
    Multi-threaded batch converter for converting files to Markdown.

    Example:
        converter = MarkItDownBatchConverter(
            input_dir=Path("Input"),
            max_workers=4
        )
        report = converter.convert()
        print(report)
    """

    def __init__(
        self,
        input_dir: Path,
        output_dir: Optional[Path] = None,
        max_workers: int = DEFAULT_MAX_WORKERS,
        skip_existing: bool = True,
        dry_run: bool = False,
        verbose: bool = False,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
    ):
        """
        Initialize the batch converter.

        Args:
            input_dir: Directory containing files to convert
            output_dir: Output directory (default: same as input_dir)
            max_workers: Maximum number of parallel threads
            skip_existing: Skip files that already have .md counterpart
            dry_run: Preview without actual conversion
            verbose: Enable verbose logging
            chunk_size: Number of files to process per batch
        """
        self.input_dir = Path(input_dir).resolve()
        self.output_dir = Path(output_dir).resolve() if output_dir else self.input_dir
        self.max_workers = max_workers
        self.skip_existing = skip_existing
        self.dry_run = dry_run
        self.verbose = verbose
        self.chunk_size = chunk_size

        # Setup logging
        self._setup_logging()

        # Initialize MarkItDown
        self.markitdown = MarkItDown()

        # Thread-safe storage
        self.stats = ConversionStats()
        self.results: List[ConversionResult] = []
        self.results_lock = threading.Lock()

    def _setup_logging(self) -> None:
        """Setup logging configuration."""
        level = logging.DEBUG if self.verbose else logging.INFO
        logging.basicConfig(
            level=level,
            format='%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        self.logger = logging.getLogger(__name__)

    def _collect_files(self) -> List[Path]:
        """
        Recursively collect all files from input directory.

        Returns:
            List of file paths to process
        """
        self.logger.info(f"Scanning directory: {self.input_dir}")

        files = []
        for item in self.input_dir.rglob('*'):
            if item.is_file():
                files.append(item)

        self.logger.info(f"Found {len(files)} files total")
        return files

    def _should_skip_file(self, source_path: Path) -> Optional[str]:
        """
        Determine if a file should be skipped.

        Args:
            source_path: Path to the source file

        Returns:
            Reason for skipping, or None if should not skip
        """
        # Check if already has .md counterpart
        if self.skip_existing:
            md_path = source_path.with_suffix(source_path.suffix + '.md')
            if md_path.exists():
                return f"Markdown already exists: {md_path.name}"

        # Skip if source is already a .md file
        if source_path.suffix.lower() == '.md':
            return "Already a Markdown file"

        return None

    def _is_supported_format(self, file_path: Path) -> bool:
        """
        Check if file format is supported by MarkItDown.

        Args:
            file_path: Path to the file

        Returns:
            True if format is supported, False otherwise
        """
        ext = file_path.suffix.lower()
        return ext in SUPPORTED_EXTENSIONS

    def _convert_file(self, source_path: Path) -> ConversionResult:
        """
        Convert a single file to Markdown.

        Args:
            source_path: Path to the source file

        Returns:
            ConversionResult with outcome
        """
        # Determine target path (same directory, .md extension)
        target_path = source_path.with_suffix(source_path.suffix + '.md')

        # Check if should skip
        skip_reason = self._should_skip_file(source_path)
        if skip_reason:
            return ConversionResult(
                source_path=source_path,
                target_path=target_path,
                success=False,
                skipped_reason=skip_reason
            )

        # Check if supported format
        if not self._is_supported_format(source_path):
            return ConversionResult(
                source_path=source_path,
                target_path=target_path,
                success=False,
                skipped_reason=f"Unsupported format: {source_path.suffix}"
            )

        # Dry run - don't actually convert
        if self.dry_run:
            return ConversionResult(
                source_path=source_path,
                target_path=target_path,
                success=True,
                skipped_reason="[DRY RUN] Would convert"
            )

        # Perform conversion
        try:
            self.logger.debug(f"Converting: {source_path.relative_to(self.input_dir)}")

            result = self.markitdown.convert(str(source_path))

            if result.text_content:
                # Write to target file
                target_path.parent.mkdir(parents=True, exist_ok=True)
                target_path.write_text(result.text_content, encoding='utf-8')

                self.logger.debug(f"✓ Converted: {source_path.name} -> {target_path.name}")

                return ConversionResult(
                    source_path=source_path,
                    target_path=target_path,
                    success=True
                )
            else:
                return ConversionResult(
                    source_path=source_path,
                    target_path=target_path,
                    success=False,
                    error_message="No content extracted"
                )

        except Exception as e:
            error_msg = str(e)
            self.logger.debug(f"✗ Failed: {source_path.name} - {error_msg}")

            return ConversionResult(
                source_path=source_path,
                target_path=target_path,
                success=False,
                error_message=error_msg
            )

    def _process_chunk(self, files: List[Path], progress: ProgressTracker) -> None:
        """
        Process a chunk of files.

        Args:
            files: List of files to process
            progress: Progress tracker
        """
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_file = {
                executor.submit(self._convert_file, file_path): file_path
                for file_path in files
            }

            # Process results as they complete
            for future in as_completed(future_to_file):
                try:
                    result = future.result()
                except Exception as e:
                    # Handle any uncaught exceptions from worker threads
                    file_path = future_to_file[future]
                    result = ConversionResult(
                        source_path=file_path,
                        target_path=file_path.with_suffix(file_path.suffix + '.md'),
                        success=False,
                        error_message=f"Thread error: {str(e)}"
                    )

                # Update stats
                with self.results_lock:
                    self.results.append(result)

                    if result.success:
                        if result.skipped_reason and '[DRY RUN]' in result.skipped_reason:
                            self.stats.skipped += 1
                        else:
                            self.stats.successful += 1
                    elif result.skipped_reason:
                        if 'Unsupported' in result.skipped_reason:
                            self.stats.unsupported += 1
                        else:
                            self.stats.skipped += 1
                    else:
                        self.stats.failed += 1

                # Update progress
                processed = progress.increment()
                if progress.should_update():
                    _, total, percentage = progress.get_progress()
                    self._display_progress(processed, total, percentage)

    def _display_progress(self, processed: int, total: int, percentage: float) -> None:
        """Display progress bar."""
        bar_length = 40
        filled = int(bar_length * percentage / 100)
        bar = '#' * filled + '-' * (bar_length - filled)

        try:
            print(f"\r[{bar}] {processed}/{total} ({percentage:.1f}%)", end='', flush=True)
        except UnicodeEncodeError:
            # Fallback for systems with limited encoding
            print(f"\r[{processed}/{total}] ({percentage:.1f}%)", end='', flush=True)

    def convert(self) -> ConversionReport:
        """
        Execute the batch conversion.

        Returns:
            ConversionReport with complete results
        """
        self.logger.info("=" * 60)
        self.logger.info("Auto-MarkItDown Batch Converter")
        self.logger.info("=" * 60)

        # Start timing
        self.stats.start_time = time.time()

        # Collect files
        files = self._collect_files()
        self.stats.total_files = len(files)

        if not files:
            self.logger.warning("No files found to process")
            self.stats.end_time = time.time()
            return ConversionReport(stats=self.stats)

        # Setup progress tracker
        progress = ProgressTracker(total=len(files))

        self.logger.info(f"Starting conversion with {self.max_workers} workers...")
        if self.dry_run:
            self.logger.info("*** DRY RUN MODE - No actual conversion ***")

        # Process in chunks
        for i in range(0, len(files), self.chunk_size):
            chunk = files[i:i + self.chunk_size]
            self._process_chunk(chunk, progress)

        # End timing
        self.stats.end_time = time.time()

        # Print final progress
        print()  # New line after progress bar

        # Generate report
        report = self._generate_report()

        return report

    def _generate_report(self) -> ConversionReport:
        """
        Generate conversion report.

        Returns:
            ConversionReport
        """
        report = ConversionReport(stats=self.stats, results=self.results.copy())

        # Print summary
        self.logger.info("=" * 60)
        self.logger.info("Conversion Summary")
        self.logger.info("=" * 60)
        self.logger.info(f"Total files found:    {self.stats.total_files}")
        self.logger.info(f"Successfully converted: {self.stats.successful}")
        self.logger.info(f"Skipped:              {self.stats.skipped}")
        self.logger.info(f"Unsupported formats:  {self.stats.unsupported}")
        self.logger.info(f"Failed:               {self.stats.failed}")
        self.logger.info(f"Success rate:         {self.stats.success_rate:.1f}%")
        self.logger.info(f"Duration:             {self.stats.duration:.2f} seconds")
        self.logger.info("=" * 60)

        # Print errors if any
        if self.stats.failed > 0:
            self.logger.warning(f"\n{self.stats.failed} files failed to convert:")
            for result in self.results:
                if result.error_message:
                    self.logger.warning(f"  - {result.source_path}: {result.error_message}")

        return report


# ============================================================================
# CLI Entry Point
# ============================================================================

def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Auto-MarkItDown: Batch convert files to Markdown format',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Convert all files in Input directory
  python markitdown_batch.py Input

  # Convert with custom thread count
  python markitdown_batch.py Input --workers 16

  # Dry run to preview conversions
  python markitdown_batch.py Input --dry-run

  # Verbose output
  python markitdown_batch.py Input --verbose

  # Re-convert existing .md files
  python markitdown_batch.py Input --no-skip-existing
        """
    )

    parser.add_argument(
        'input_dir',
        type=str,
        nargs='?',
        default='Input',
        help='Input directory containing files to convert (default: Input)'
    )

    parser.add_argument(
        '-o', '--output',
        type=str,
        help='Output directory (default: same as input directory)'
    )

    parser.add_argument(
        '-w', '--workers',
        type=int,
        default=DEFAULT_MAX_WORKERS,
        help=f'Maximum number of parallel workers (default: {DEFAULT_MAX_WORKERS})'
    )

    parser.add_argument(
        '--no-skip-existing',
        action='store_true',
        help='Re-convert files that already have .md counterpart'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Preview conversions without actually converting'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose output'
    )

    parser.add_argument(
        '--chunk-size',
        type=int,
        default=DEFAULT_CHUNK_SIZE,
        help=f'Number of files to process per batch (default: {DEFAULT_CHUNK_SIZE})'
    )

    parser.add_argument(
        '--gui',
        action='store_true',
        help='Launch GUI mode instead of CLI'
    )

    return parser.parse_args()


def main() -> int:
    """Main entry point."""
    args = parse_arguments()

    # Launch GUI mode if requested or no arguments provided
    if args.gui or len(sys.argv) == 1:
        try:
            from gui import AutoMarkItDownGUI
            app = AutoMarkItDownGUI()
            app.run()
            return 0
        except ImportError as e:
            print(f"ERROR: GUI mode requires tkinter: {e}")
            return 1
        except Exception as e:
            print(f"ERROR: Failed to launch GUI: {e}")
            return 1

    # Validate input directory
    input_dir = Path(args.input_dir)
    if not input_dir.exists():
        print(f"ERROR: Input directory not found: {input_dir}")
        return 1

    if not input_dir.is_dir():
        print(f"ERROR: Not a directory: {input_dir}")
        return 1

    # Create converter
    converter = MarkItDownBatchConverter(
        input_dir=input_dir,
        output_dir=Path(args.output) if args.output else None,
        max_workers=args.workers,
        skip_existing=not args.no_skip_existing,
        dry_run=args.dry_run,
        verbose=args.verbose,
        chunk_size=args.chunk_size,
    )

    # Execute conversion
    try:
        report = converter.convert()

        # Return exit code based on success
        return 0 if report.stats.failed == 0 else 1

    except KeyboardInterrupt:
        print("\n\nConversion interrupted by user")
        return 130

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())

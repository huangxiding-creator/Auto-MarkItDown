#!/usr/bin/env python3
"""
Auto-MarkItDown GUI Mode
========================
A modern, cyberpunk-themed GUI for the batch Markdown converter.

Features:
- Tech-themed dark interface with neon accents
- Real-time progress tracking
- Thread-safe conversion logging
- Configurable parameters
- One-click start/stop

Author: Super-Skill V3.4
Date: 2026-03-13
"""

import os
import sys
import threading
import queue
import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext
from pathlib import Path
from typing import Optional

# Import the main converter
from markitdown_batch import MarkItDownBatchConverter, ConversionReport, ConversionStats


# ============================================================================
# Color Palette - Cyberpunk Tech Theme
# ============================================================================

class Colors:
    """Cyberpunk-themed color palette."""
    BG_PRIMARY = "#0a0e27"        # Deep space blue
    BG_SECONDARY = "#151934"      # Lighter space blue
    BG_TERTIARY = "#1a1f3a"      # Card background
    ACCENT_CYAN = "#00f3ff"       # Neon cyan
    ACCENT_PURPLE = "#bc13fe"     # Neon purple
    ACCENT_GREEN = "#00ff9d"      # Neon green
    ACCENT_RED = "#ff0055"        # Neon red
    ACCENT_ORANGE = "#ff6b00"     # Neon orange
    TEXT_PRIMARY = "#e0e6ed"      # Off-white
    TEXT_SECONDARY = "#8b9bb4"    # Muted blue-gray
    BORDER_COLOR = "#2d3561"      # Subtle border


# ============================================================================
# Custom UI Components
# ============================================================================

class ModernButton(tk.Canvas):
    """A modern, styled button with cyberpunk aesthetics."""

    def __init__(
        self,
        parent,
        text: str,
        command,
        width: int = 120,
        height: int = 40,
        bg_color: str = Colors.ACCENT_CYAN,
        text_color: str = Colors.BG_PRIMARY,
        hover_color: Optional[str] = None,
        icon: str = "",
        **kwargs
    ):
        super().__init__(
            parent,
            width=width,
            height=height,
            highlightthickness=0,
            bg=Colors.BG_PRIMARY,
            **kwargs
        )
        self.text = text
        self.command = command
        self.bg_color = bg_color
        self.text_color = text_color
        self.hover_color = hover_color or self._lighten_color(bg_color, 20)
        self.normal_color = bg_color
        self.icon = icon
        self.is_hovered = False

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

        self._draw()

    def _lighten_color(self, color: str, percent: int) -> str:
        """Lighten a hex color by a percentage."""
        color = color.lstrip("#")
        r, g, b = int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)
        r = min(255, int(r + (255 - r) * percent / 100))
        g = min(255, int(g + (255 - g) * percent / 100))
        b = min(255, int(b + (255 - b) * percent / 100))
        return f"#{r:02x}{g:02x}{b:02x}"

    def _on_enter(self, event):
        self.is_hovered = True
        self._draw()

    def _on_leave(self, event):
        self.is_hovered = False
        self._draw()

    def _on_click(self, event):
        if self.command:
            self.command()

    def _draw(self):
        self.delete("all")
        bg = self.hover_color if self.is_hovered else self.normal_color

        # Draw button background with rounded corners
        self.create_rounded_rect(
            0, 0,
            int(self["width"]), int(self["height"]),
            radius=8,
            fill=bg,
            outline=""
        )

        # Draw text with icon
        text_x = int(self["width"]) // 2
        text_y = int(self["height"]) // 2
        display_text = f"{self.icon} {self.text}" if self.icon else self.text
        self.create_text(
            text_x, text_y,
            text=display_text,
            fill=self.text_color,
            font=("Segoe UI", 10, "bold")
        )

    def create_rounded_rect(self, x1, y1, x2, y2, radius=25, **kwargs):
        """Create a rounded rectangle."""
        points = [
            x1 + radius, y1,
            x1 + radius, y1,
            x2 - radius, y1,
            x2 - radius, y1,
            x2, y1,
            x2, y1 + radius,
            x2, y1 + radius,
            x2, y2 - radius,
            x2, y2 - radius,
            x2, y2,
            x2 - radius, y2,
            x2 - radius, y2,
            x1 + radius, y2,
            x1 + radius, y2,
            x1, y2,
            x1, y2 - radius,
            x1, y2 - radius,
            x1, y1 + radius,
            x1, y1 + radius,
            x1, y1,
        ]
        return self.create_polygon(points, **kwargs, smooth=True)


class ModernProgressBar(tk.Canvas):
    """A modern progress bar with cyberpunk styling."""

    def __init__(self, parent, width: int = 400, height: int = 30, **kwargs):
        super().__init__(
            parent,
            width=width,
            height=height,
            highlightthickness=0,
            bg=Colors.BG_PRIMARY,
            **kwargs
        )
        self.width = width
        self.height = height
        self.progress = 0
        self._draw()

    def _draw(self):
        self.delete("all")

        # Background track
        self.create_rounded_rect(
            0, 0, self.width, self.height,
            radius=15,
            fill=Colors.BG_SECONDARY,
            outline=""
        )

        # Progress fill with gradient effect
        if self.progress > 0:
            fill_width = int((self.width - 4) * self.progress / 100)
            self.create_rounded_rect(
                2, 2,
                2 + fill_width, self.height - 2,
                radius=15,
                fill=Colors.ACCENT_CYAN,
                outline=""
            )

        # Progress text
        self.create_text(
            self.width // 2, self.height // 2,
            text=f"{self.progress}%",
            fill=Colors.TEXT_PRIMARY,
            font=("Consolas", 10, "bold")
        )

    def create_rounded_rect(self, x1, y1, x2, y2, radius=25, **kwargs):
        """Create a rounded rectangle."""
        points = [
            x1 + radius, y1,
            x2 - radius, y1,
            x2, y1,
            x2, y2 - radius,
            x2, y2,
            x2 - radius, y2,
            x1 + radius, y2,
            x1, y2,
            x1, y2 - radius,
            x1, y1,
        ]
        return self.create_polygon(points, **kwargs, smooth=True)

    def set_progress(self, value: int):
        """Set the progress value (0-100)."""
        self.progress = max(0, min(100, value))
        self._draw()


class ModernSlider(tk.Canvas):
    """A modern slider control."""

    def __init__(
        self,
        parent,
        from_: int = 1,
        to: int = 100,
        initial: int = 50,
        width: int = 300,
        height: int = 30,
        command=None,
        **kwargs
    ):
        super().__init__(
            parent,
            width=width,
            height=height,
            highlightthickness=0,
            bg=Colors.BG_PRIMARY,
            **kwargs
        )
        self.from_ = from_
        self.to = to
        self.value = initial
        self.command = command
        self.width = width
        self.height = height
        self.is_dragging = False

        self.bind("<Button-1>", self._on_click)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)

        self._draw()

    def _get_value_from_x(self, x: int) -> int:
        """Convert x position to value."""
        track_start = 20
        track_end = self.width - 20
        ratio = (x - track_start) / (track_end - track_start)
        ratio = max(0, min(1, ratio))
        return int(self.from_ + ratio * (self.to - self.from_))

    def _get_x_from_value(self, value: int) -> int:
        """Convert value to x position."""
        track_start = 20
        track_end = self.width - 20
        ratio = (value - self.from_) / (self.to - self.from_)
        return int(track_start + ratio * (track_end - track_start))

    def _on_click(self, event):
        self.is_dragging = True
        self.value = self._get_value_from_x(event.x)
        self._draw()
        if self.command:
            self.command(self.value)

    def _on_drag(self, event):
        if self.is_dragging:
            self.value = self._get_value_from_x(event.x)
            self._draw()
            if self.command:
                self.command(self.value)

    def _on_release(self, event):
        self.is_dragging = False

    def _draw(self):
        self.delete("all")

        track_y = self.height // 2
        track_start = 20
        track_end = self.width - 20

        # Draw track
        self.create_line(
            track_start, track_y,
            track_end, track_y,
            fill=Colors.BG_SECONDARY,
            width=6
        )

        # Draw filled track
        handle_x = self._get_x_from_value(self.value)
        self.create_line(
            track_start, track_y,
            handle_x, track_y,
            fill=Colors.ACCENT_PURPLE,
            width=6
        )

        # Draw handle
        handle_radius = 10
        self.create_oval(
            handle_x - handle_radius, track_y - handle_radius,
            handle_x + handle_radius, track_y + handle_radius,
            fill=Colors.ACCENT_CYAN,
            outline=Colors.TEXT_PRIMARY,
            width=2
        )

        # Draw value text
        self.create_text(
            self.width - 40, track_y,
            text=str(self.value),
            fill=Colors.TEXT_PRIMARY,
            font=("Consolas", 10, "bold")
        )

    def get(self) -> int:
        return self.value


# ============================================================================
# Main Application
# ============================================================================

class AutoMarkItDownGUI:
    """
    Main GUI application for Auto-MarkItDown.

    Features:
    - Tech-themed dark interface
    - Real-time progress tracking
    - Thread-safe conversion
    - Configurable parameters
    """

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Auto-MarkItDown - Batch File to Markdown Converter")
        self.root.geometry("700x650")
        self.root.configure(bg=Colors.BG_PRIMARY)
        self.root.resizable(False, False)

        # Conversion state
        self.is_converting = False
        self.converter_thread: Optional[threading.Thread] = None
        self.log_queue: queue.Queue = queue.Queue()

        # Input variables
        self.input_dir = tk.StringVar(value=str(Path.cwd() / "Input"))
        self.thread_count = tk.IntVar(value=8)
        self.skip_existing = tk.BooleanVar(value=True)
        self.verbose = tk.BooleanVar(value=False)
        self.dry_run = tk.BooleanVar(value=False)

        self._setup_ui()
        self._start_log_processor()

    def _setup_ui(self):
        """Setup the user interface."""
        # Title bar
        self._create_title_bar()

        # Main container
        container = tk.Frame(self.root, bg=Colors.BG_PRIMARY)
        container.pack(fill="both", expand=True, padx=20, pady=20)

        # Input directory section
        self._create_input_section(container)

        # Parameters section
        self._create_parameters_section(container)

        # Progress section
        self._create_progress_section(container)

        # Log section
        self._create_log_section(container)

        # Buttons section
        self._create_buttons_section(container)

    def _create_title_bar(self):
        """Create the title bar with logo and title."""
        title_bar = tk.Frame(self.root, bg=Colors.BG_PRIMARY)
        title_bar.pack(fill="x", padx=20, pady=(20, 10))

        # Icon and title
        title_frame = tk.Frame(title_bar, bg=Colors.BG_PRIMARY)
        title_frame.pack()

        tk.Label(
            title_frame,
            text="🔥",
            font=("Segoe UI", 24),
            bg=Colors.BG_PRIMARY,
            fg=Colors.ACCENT_ORANGE
        ).pack(side="left", padx=(0, 10))

        title_text = tk.Label(
            title_frame,
            text="Auto-MarkItDown",
            font=("Segoe UI", 18, "bold"),
            bg=Colors.BG_PRIMARY,
            fg=Colors.ACCENT_CYAN
        )
        title_text.pack(side="left")

        subtitle = tk.Label(
            title_frame,
            text="Batch File to Markdown Converter",
            font=("Segoe UI", 10),
            bg=Colors.BG_PRIMARY,
            fg=Colors.TEXT_SECONDARY
        )
        subtitle.pack(side="left", padx=(10, 0))

    def _create_input_section(self, parent):
        """Create the input directory section."""
        section = tk.Frame(parent, bg=Colors.BG_TERTIARY, padx=15, pady=15)
        section.pack(fill="x", pady=(0, 15))
        section.pack_propagate(False)

        # Label
        tk.Label(
            section,
            text="📁 Input Directory",
            font=("Segoe UI", 10, "bold"),
            bg=Colors.BG_TERTIARY,
            fg=Colors.ACCENT_GREEN,
            anchor="w"
        ).pack(fill="x", pady=(0, 8))

        # Input row
        input_row = tk.Frame(section, bg=Colors.BG_TERTIARY)
        input_row.pack(fill="x")

        # Entry
        entry = tk.Entry(
            input_row,
            textvariable=self.input_dir,
            font=("Consolas", 10),
            bg=Colors.BG_PRIMARY,
            fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY,
            relief="flat",
            bd=5
        )
        entry.pack(side="left", fill="x", expand=True, ipady=8)

        # Browse button
        browse_btn = ModernButton(
            section,
            text="Browse",
            command=self._browse_directory,
            width=80,
            bg_color=Colors.ACCENT_PURPLE
        )
        browse_btn.pack(side="right", padx=(10, 0))

    def _create_parameters_section(self, parent):
        """Create the parameters section."""
        section = tk.Frame(parent, bg=Colors.BG_TERTIARY, padx=15, pady=15)
        section.pack(fill="x", pady=(0, 15))

        # Label
        tk.Label(
            section,
            text="⚙️ Parameters",
            font=("Segoe UI", 10, "bold"),
            bg=Colors.BG_TERTIARY,
            fg=Colors.ACCENT_GREEN,
            anchor="w"
        ).pack(fill="x", pady=(0, 12))

        # Thread count slider
        slider_row = tk.Frame(section, bg=Colors.BG_TERTIARY)
        slider_row.pack(fill="x", pady=(0, 12))

        tk.Label(
            slider_row,
            text="Thread Count:",
            font=("Segoe UI", 9),
            bg=Colors.BG_TERTIARY,
            fg=Colors.TEXT_SECONDARY,
            width=100,
            anchor="w"
        ).pack(side="left")

        self.thread_slider = ModernSlider(
            slider_row,
            from_=1,
            to=32,
            initial=self.thread_count.get(),
            width=300,
            command=lambda v: self.thread_count.set(v)
        )
        self.thread_slider.pack(side="left", padx=(20, 0))

        # Checkboxes
        checkbox_row = tk.Frame(section, bg=Colors.BG_TERTIARY)
        checkbox_row.pack(fill="x")

        self._create_checkbox(
            checkbox_row,
            "Skip existing .md files",
            self.skip_existing,
            0
        )
        self._create_checkbox(
            checkbox_row,
            "Verbose logging",
            self.verbose,
            1
        )
        self._create_checkbox(
            checkbox_row,
            "Dry run mode (preview only)",
            self.dry_run,
            2
        )

    def _create_checkbox(self, parent, text: str, variable: tk.BooleanVar, column: int):
        """Create a styled checkbox."""
        frame = tk.Frame(parent, bg=Colors.BG_TERTIARY)
        frame.grid(row=0, column=column, sticky="w", padx=20)

        # Custom checkbox indicator
        canvas = tk.Canvas(
            frame,
            width=20,
            height=20,
            highlightthickness=0,
            bg=Colors.BG_TERTIARY
        )
        canvas.pack(side="left", padx=(0, 8))
        canvas.bind("<Button-1>", lambda e: variable.set(not variable.get()))

        def draw_checkbox():
            canvas.delete("all")
            canvas.create_oval(
                2, 2, 18, 18,
                outline=Colors.ACCENT_CYAN,
                width=2
            )
            if variable.get():
                canvas.create_oval(
                    5, 5, 15, 15,
                    fill=Colors.ACCENT_CYAN,
                    outline=""
                )

        draw_checkbox()
        variable.trace_add("write", lambda *args: draw_checkbox())

        tk.Label(
            frame,
            text=text,
            font=("Segoe UI", 9),
            bg=Colors.BG_TERTIARY,
            fg=Colors.TEXT_PRIMARY
        ).pack(side="left")

    def _create_progress_section(self, parent):
        """Create the progress section."""
        section = tk.Frame(parent, bg=Colors.BG_TERTIARY, padx=15, pady=15)
        section.pack(fill="x", pady=(0, 15))

        tk.Label(
            section,
            text="📊 Progress",
            font=("Segoe UI", 10, "bold"),
            bg=Colors.BG_TERTIARY,
            fg=Colors.ACCENT_GREEN,
            anchor="w"
        ).pack(fill="x", pady=(0, 12))

        # Progress bar
        self.progress_bar = ModernProgressBar(section, width=650)
        self.progress_bar.pack()

        # Status label
        self.status_label = tk.Label(
            section,
            text="Ready to convert",
            font=("Segoe UI", 9),
            bg=Colors.BG_TERTIARY,
            fg=Colors.TEXT_SECONDARY
        )
        self.status_label.pack(pady=(10, 0))

    def _create_log_section(self, parent):
        """Create the log section."""
        section = tk.Frame(parent, bg=Colors.BG_TERTIARY, padx=15, pady=15)
        section.pack(fill="both", expand=True, pady=(0, 15))

        tk.Label(
            section,
            text="📜 Conversion Log",
            font=("Segoe UI", 10, "bold"),
            bg=Colors.BG_TERTIARY,
            fg=Colors.ACCENT_GREEN,
            anchor="w"
        ).pack(fill="x", pady=(0, 8))

        # Log text area
        self.log_text = scrolledtext.ScrolledText(
            section,
            height=12,
            font=("Consolas", 9),
            bg=Colors.BG_PRIMARY,
            fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY,
            relief="flat",
            bd=0,
            padx=10,
            pady=10
        )
        self.log_text.pack(fill="both", expand=True)

        # Configure text tags for colored output
        self.log_text.tag_config("info", foreground=Colors.TEXT_SECONDARY)
        self.log_text.tag_config("success", foreground=Colors.ACCENT_GREEN)
        self.log_text.tag_config("warning", foreground=Colors.ACCENT_ORANGE)
        self.log_text.tag_config("error", foreground=Colors.ACCENT_RED)
        self.log_text.tag_config("accent", foreground=Colors.ACCENT_CYAN)

    def _create_buttons_section(self, parent):
        """Create the buttons section."""
        button_row = tk.Frame(parent, bg=Colors.BG_PRIMARY)
        button_row.pack(fill="x", pady=(10, 0))

        # Start button
        self.start_btn = ModernButton(
            button_row,
            text="Start Conversion",
            icon="🚀",
            command=self._start_conversion,
            width=160,
            bg_color=Colors.ACCENT_CYAN,
            text_color=Colors.BG_PRIMARY
        )
        self.start_btn.pack(side="left", padx=(0, 10))

        # Stop button
        self.stop_btn = ModernButton(
            button_row,
            text="Stop",
            icon="⏹",
            command=self._stop_conversion,
            width=120,
            bg_color=Colors.ACCENT_RED,
            text_color=Colors.TEXT_PRIMARY
        )
        self.stop_btn.pack(side="left", padx=(0, 10))

        # Open output button
        ModernButton(
            button_row,
            text="Open Output",
            icon="📁",
            command=self._open_output,
            width=140,
            bg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")

    def _browse_directory(self):
        """Open directory browser."""
        directory = filedialog.askdirectory(
            title="Select Input Directory",
            initialdir=self.input_dir.get()
        )
        if directory:
            self.input_dir.set(directory)

    def _start_conversion(self):
        """Start the conversion process."""
        if self.is_converting:
            return

        input_path = Path(self.input_dir.get())
        if not input_path.exists():
            self._log("ERROR", f"Input directory not found: {input_path}", "error")
            return

        self.is_converting = True
        self._update_buttons()
        self._log("INFO", "Starting conversion...", "accent")

        # Clear log
        self.log_text.delete("1.0", "end")

        # Start conversion in background thread
        self.converter_thread = threading.Thread(
            target=self._run_conversion,
            daemon=True
        )
        self.converter_thread.start()

    def _stop_conversion(self):
        """Stop the conversion process."""
        if self.is_converting:
            self.is_converting = False
            self._log("WARNING", "Stopping conversion...", "warning")
            self._update_buttons()

    def _open_output(self):
        """Open the output directory."""
        input_path = Path(self.input_dir.get())
        if input_path.exists():
            os.startfile(input_path)

    def _run_conversion(self):
        """Run the conversion in background thread."""
        try:
            input_path = Path(self.input_dir.get())

            # Create custom converter with GUI callbacks
            converter = GUIL converter(
                input_dir=input_path,
                max_workers=self.thread_count.get(),
                skip_existing=self.skip_existing.get(),
                dry_run=self.dry_run.get(),
                verbose=self.verbose.get(),
                log_callback=self._log,
                progress_callback=self._update_progress
            )

            # Run conversion
            report = converter.convert()

            # Report results
            if not self.is_converting:
                self._log("WARNING", "Conversion was stopped by user", "warning")
            else:
                self._log("SUCCESS", f"Conversion complete! {report.stats.successful} files converted.", "success")
                self._log("INFO", f"Success rate: {report.stats.success_rate:.1f}%", "accent")

        except Exception as e:
            self._log("ERROR", f"Conversion failed: {str(e)}", "error")
        finally:
            self.is_converting = False
            self.root.after(0, self._update_buttons)

    def _update_progress(self, current: int, total: int, percentage: float):
        """Update the progress bar."""
        self.root.after(0, lambda: self.progress_bar.set_progress(int(percentage)))
        self.root.after(0, lambda: self.status_label.config(
            text=f"Processing: {current}/{total} files ({percentage:.1f}%)"
        ))

    def _log(self, level: str, message: str, tag: str = "info"):
        """Add a log message."""
        self.log_queue.put((level, message, tag))

    def _start_log_processor(self):
        """Start the log message processor."""
        def process_logs():
            while True:
                try:
                    level, message, tag = self.log_queue.get(timeout=0.1)
                    self.root.after(0, lambda: self._append_log(level, message, tag))
                except queue.Empty:
                    continue

        threading.Thread(target=process_logs, daemon=True).start()

    def _append_log(self, level: str, message: str, tag: str):
        """Append a log message to the text area."""
        timestamp = level[:3]
        self.log_text.insert("end", f"[{timestamp}] {message}\n", tag)
        self.log_text.see("end")

    def _update_buttons(self):
        """Update button states."""
        if self.is_converting:
            self.start_btn.config(state="disabled")
            self.stop_btn.config(state="normal")
        else:
            self.start_btn.config(state="normal")
            self.stop_btn.config(state="disabled")

    def run(self):
        """Run the GUI application."""
        self.root.mainloop()


# ============================================================================
# GUI-Specific Converter Wrapper
# ============================================================================

class GUIConverter(MarkItDownBatchConverter):
    """Converter wrapper with GUI callbacks."""

    def __init__(self, *args, log_callback=None, progress_callback=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.log_callback = log_callback
        self.progress_callback = progress_callback

    def _display_progress(self, processed: int, total: int, percentage: float):
        """Update progress via callback if available."""
        if self.progress_callback:
            self.progress_callback(processed, total, percentage)

    def _log(self, level: str, message: str):
        """Send log via callback if available."""
        if self.log_callback:
            self.log_callback(level, message)
        else:
            super()._log(level, message)


# ============================================================================
# Entry Point
# ============================================================================

def main():
    """Entry point for GUI mode."""
    app = AutoMarkItDownGUI()
    app.run()


if __name__ == "__main__":
    main()

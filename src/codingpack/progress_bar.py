import sys
import time

from .colors import Colors

class ProgressBar:
    SPINNER_FRAMES = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']

    def __init__(self, total=100, width=30):
        self.total = total
        self.width = width
        self.current = 0
        self.spinner_idx = 0
        self.message = ""
        self.start_time = time.time()

    def update(self, value, message=""):
        self.current = min(value, self.total)
        self.message = message
        self._draw()

    def increment(self, delta=1, message=""):
        self.current = min(self.current + delta, self.total)
        if message:
            self.message = message
        self._draw()

    def _draw(self):
        percent = self.current / self.total
        filled = int(self.width * percent)
        bar = '█' * filled + '░' * (self.width - filled)
        spinner = self.SPINNER_FRAMES[self.spinner_idx]
        self.spinner_idx = (self.spinner_idx + 1) % len(self.SPINNER_FRAMES)
        elapsed = time.time() - self.start_time
        eta = (elapsed / max(0.001, percent)) * (1 - percent) if percent > 0 else 0
        sys.stdout.write(f'\r{Colors.CYAN}{spinner}{Colors.ENDC} [{bar}] {percent:.1%} '
                        f'{self.message[:40]:40s} [{elapsed:.1f}s/{eta:.1f}s]')
        sys.stdout.flush()

    def finish(self, message=""):
        elapsed = time.time() - self.start_time
        sys.stdout.write(f'\r{Colors.GREEN}✓{Colors.ENDC} [{"█" * self.width}] 100% '
                        f'{message[:40]:40s} [{elapsed:.1f}s]\n')
        sys.stdout.flush()

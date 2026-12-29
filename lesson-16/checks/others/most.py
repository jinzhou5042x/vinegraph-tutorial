"""The most that a function has returned, asked four times a second in a thread of its own."""
import threading
import time


class Most:
    def __init__(self, look):
        self.look, self.values, self.on = look, [], True
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()

    def run(self):
        while self.on:
            try:
                self.values.append(self.look())
            except Exception as error:
                print("look failed", repr(error)[:100])
            time.sleep(0.25)

    def million(self):
        self.on = False
        self.thread.join()
        return f"at most {max(self.values) / 1e6:.1f} million bytes, at the end {self.values[-1] / 1e6:.1f}"

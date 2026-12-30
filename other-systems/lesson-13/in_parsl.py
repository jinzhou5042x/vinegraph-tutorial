import parsl
from parsl.app.app import python_app
from parsl.config import Config
from parsl.executors import HighThroughputExecutor
from parsl.providers import LocalProvider
from steps import clean, fit, noted, report, tiles

if __name__ == "__main__":
    with parsl.load(Config(executors=[HighThroughputExecutor(max_workers_per_node=4, address="127.0.0.1", provider=LocalProvider())])):
        step = python_app(noted)
        cleaned = [step(clean, tile) for tile in tiles()]
        fits = [step(fit, light) for light in cleaned]
        print(report([each.result() for each in fits]))

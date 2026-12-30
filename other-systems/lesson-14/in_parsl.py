"""The times of one fit in Parsl. Its monitoring writes a database, which stays after the program."""
import parsl
from parsl.app.app import python_app
from parsl.config import Config
from parsl.executors import HighThroughputExecutor
from parsl.monitoring.monitoring import MonitoringHub
from parsl.providers import LocalProvider
from steps import clean, fit, tiles

if __name__ == "__main__":
    executor = HighThroughputExecutor(max_workers_per_node=4, address="127.0.0.1", provider=LocalProvider())
    with parsl.load(Config(executors=[executor], monitoring=MonitoringHub(hub_address="127.0.0.1"))):
        clean, fit = python_app(clean), python_app(fit)
        cleaned = [clean(tile) for tile in tiles()]
        fits = [fit(light) for light in cleaned]
        [each.result() for each in fits]

"""Smoke tests verifying the initial package structure."""

import importlib

import soclab

CORE_MODULES = (
    "soclab.schema",
    "soclab.collectors",
    "soclab.parsers",
    "soclab.detection",
    "soclab.alerting",
    "soclab.storage",
    "soclab.cli",
)


def test_package_imports_and_version() -> None:
    assert soclab.__version__ == "0.1.0"
    for module_name in CORE_MODULES:
        module = importlib.import_module(module_name)
        assert module.__name__ == module_name

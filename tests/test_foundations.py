import importlib

import pytest


@pytest.mark.parametrize("module", ("streamlit", "pandas", "plotly"))
def test_runtime_dependency_can_be_imported(module: str) -> None:
    importlib.import_module(module)

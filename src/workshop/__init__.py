"""The workshop CLI behind the `.bat` wrappers, run as `python -m src.workshop <command>`.

`setup` runs on whatever Python the laptop has, before anything is installed, so no
module on its path may import a third-party package at the top.
"""

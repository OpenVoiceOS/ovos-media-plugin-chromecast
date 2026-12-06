"""The plugin reads only attributes that the installed pychromecast has.

The other tests stub pychromecast, and their fake device sets what the plugin
reads. This test reads the source of the installed package, so it needs no
import of it.
"""
import ast
from importlib.metadata import files, version
from pathlib import Path

import pytest

PLUGIN = Path(__file__).parent.parent / "ovos_media_plugin_chromecast" / "media.py"


def class_attributes(tree, name):
    """Methods, properties and ``self.x = ...`` names of class `name` and of
    its base classes in the same module."""
    classes = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)}
    cls = classes[name]
    names = {n.name for n in cls.body if isinstance(n, ast.FunctionDef)}
    names |= {n.target.id for n in cls.body if isinstance(n, ast.AnnAssign)}
    for base in cls.bases:
        if isinstance(base, ast.Name) and base.id in classes:
            names |= class_attributes(tree, base.id)
    for node in ast.walk(cls):
        if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store) \
                and isinstance(node.value, ast.Name) and node.value.id == "self":
            names.add(node.attr)
    return names


def chain(node):
    """``a.b.c`` as ``["a", "b", "c"]``."""
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    return parts[::-1]


def plugin_reads():
    """Attribute names that the plugin reads after ``media_controller``
    and after ``media_controller.status``."""
    controller, status = set(), set()
    for node in ast.walk(ast.parse(PLUGIN.read_text())):
        parts = chain(node)
        if "media_controller" not in parts[:-1]:
            continue
        after = parts[parts.index("media_controller") + 1:]
        controller.add(after[0])
        if after[0] == "status" and len(after) > 1:
            status.add(after[1])
    return controller, status


def test_plugin_reads_the_media_controller_directly():
    """A read through a local name hides an attribute from the test below."""
    tree = ast.parse(PLUGIN.read_text())
    dereferenced = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    bare = [n.lineno for n in ast.walk(tree)
            if isinstance(n, ast.Attribute) and n.attr in ("media_controller", "status")
            and "media_controller" in chain(n) and id(n) not in dereferenced]
    assert bare == [], f"media.py lines {bare}: media_controller or its status is not read directly"


def test_plugin_reads_only_attributes_of_the_installed_pychromecast():
    source = next(f for f in files("PyChromecast")
                  if f.parts[-2:] == ("controllers", "media.py")).locate()
    tree = ast.parse(Path(source).read_text())
    controller, status = plugin_reads()

    assert controller, "the plugin reads nothing from media_controller"
    missing = sorted(controller - class_attributes(tree, "MediaController"))
    missing += sorted(f"status.{name}" for name in status - class_attributes(tree, "MediaStatus"))
    assert missing == [], f"not in pychromecast {version('PyChromecast')}: {missing}"

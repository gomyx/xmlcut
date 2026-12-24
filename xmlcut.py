#!/usr/bin/env python3
"""Pull chosen elements out of an XML file as lines of text or tab-separated columns."""
import argparse, sys
import xml.etree.ElementTree as ET


def local(tag):
    return tag.rpartition("}")[2] if isinstance(tag, str) else ""


def strip_namespaces(root):
    for el in root.iter():
        if isinstance(el.tag, str):
            el.tag = local(el.tag)
        for key in [k for k in el.attrib if "}" in k]:
            el.attrib.setdefault(local(key), el.attrib.pop(key))
    return root


def value(el, field):
    """field is '.', '@attribute', 'child/path' or 'child/path/@attribute'."""
    path, _, attribute = field.rpartition("@") if "@" in field else (field, "", "")
    path = path.rstrip("/")
    node = el if path in ("", ".") else el.find(path)
    if node is None:
        return ""
    return " ".join((node.get(attribute, "") if attribute else "".join(node.itertext())).split())


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file")
    p.add_argument("element", help="element name or path, such as item or channel/item")
    p.add_argument("fields", nargs="*", default=["."], help="child, child/grandchild, @attribute or . for all text (default)")
    p.add_argument("--header", action="store_true", help="print the field names first")
    a = p.parse_args(argv)
    try:
        root = strip_namespaces(ET.parse(a.file).getroot())
        found = root.findall(a.element if a.element.startswith(".") else ".//" + a.element)
        rows = [[value(el, f) for f in a.fields] for el in found]
    except OSError as e:
        print(f"{a.file}: cannot read: {e}", file=sys.stderr)
        return 2
    except ET.ParseError as e:
        print(f"{a.file}: not valid XML: {e}", file=sys.stderr)
        return 2
    except (SyntaxError, KeyError) as e:
        print(f"bad path: {e}", file=sys.stderr)
        return 2
    if a.header:
        print("\t".join(a.fields))
    for row in rows:
        print("\t".join(row))
    if not rows:
        print(f"{a.file}: no <{a.element}> elements", file=sys.stderr)
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())

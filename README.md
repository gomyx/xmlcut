# xmlcut: pull chosen elements out of xml files

Pulls chosen elements out of an XML file and prints them as plain lines or tab separated columns, ready for a spreadsheet or for grep. You name the element that repeats, then the fields you want from each one.

xmlcut is one Python file with no dependencies. Copy `xmlcut.py` anywhere and run it with Python 3.9 or newer.

## Pick fields

A field can be a child, an attribute with @, or a path to an attribute of a child. A missing field leaves an empty column.

```sh
$ cat tests/books.xml
<?xml version="1.0"?>
<shop xmlns="http://example.com/s">
 <book id="b1"><title>Red &amp; Blue</title><price cur="EUR">9.50</price></book>
 <book id="b2"><title>Two
  lines</title></book>
</shop>
$ python3 xmlcut.py --header tests/books.xml book @id title price price/@cur
@id	title	price	price/@cur
b1	Red & Blue	9.50	EUR
b2	Two lines
```

## Just the text

```sh
$ python3 xmlcut.py tests/books.xml title
Red & Blue
Two lines
```

## Broken files

```sh
$ python3 xmlcut.py tests/broken.xml book
tests/broken.xml: not valid XML: mismatched tag: line 1, column 14
```

## How it works

The file is parsed as XML, so entities such as `&amp;` come out as plain characters and broken markup is reported with its line. The element can be a name, which is found at any depth, or a path such as channel/item. For every match one line is printed. Runs of spaces and line breaks inside a value become one space, so a value never breaks the table. A field that ends in @name reads an attribute instead of text.

## Exit codes

For use in scripts: 0 when something was found, 1 when no element matched, 2 when the file cannot be read.

## Get it

```sh
git clone https://github.com/gomyx/xmlcut
cd xmlcut
python3 xmlcut.py -h
```

## Options

```text
usage: xmlcut.py [-h] [--header] file element [fields ...]

Pull chosen elements out of an XML file as lines of text or tab-separated columns.

positional arguments:
  file
  element     element name or path, such as item or channel/item
  fields      child, child/grandchild, @attribute or . for all text (default)

options:
  -h, --help  show this help message and exit
  --header    print the field names first
```

## Limits

- Namespaces are ignored: write book, not s:book.
- Paths start below the root element.
- When a child occurs several times in one element, only the first is taken.
- The whole file is read into memory, so a file of several gigabytes needs a streaming parser.

## Tests

`tests/run.sh` runs the commands in `tests/cases.txt`, good input and bad, and compares what xmlcut prints and its exit code with `tests/expected.txt`.

```sh
sh tests/run.sh
```

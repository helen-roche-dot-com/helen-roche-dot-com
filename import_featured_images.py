#!/usr/bin/env python3
"""Import WordPress featured images into Astro blog frontmatter.

Run from the Astro project root:
  python3 import_featured_images.py             # report only
  python3 import_featured_images.py --apply     # update exact matches

Requires only the Python standard library.
"""
import argparse
import csv
import difflib
import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

COLUMNS = {"post_id", "post_title", "slug", "post_type", "image_id", "image_file"}
FRONTMATTER = re.compile(r"\A(\ufeff?---[ \t]*\r?\n)(.*?)(^---[ \t]*\r?\n)", re.DOTALL | re.MULTILINE)
IMAGE_KEY = re.compile(r"^image\s*:", re.MULTILINE)


def title_from_frontmatter(text):
    match = FRONTMATTER.match(text)
    if not match:
        return ""
    title = re.search(r"^title\s*:\s*(.*)$", match.group(2), re.MULTILINE)
    return title.group(1).strip().strip("\"'") if title else ""


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--apply", action="store_true", help="Write changes; default is dry-run")
    ap.add_argument("--root", type=Path, default=Path.cwd(), help="Astro project root")
    args = ap.parse_args()
    root = args.root.resolve()
    csv_path = root / "post_image_links.csv"
    blog = root / "src/content/blog"
    projects = root / "src/content/project"
    uploads = root / "public/wp-content/uploads"
    report_path = root / "featured-image-report.csv"
    if not csv_path.is_file() or not blog.is_dir() or not uploads.is_dir():
        ap.error("Expected post_image_links.csv, src/content/blog/, and public/wp-content/uploads/ in project root")

    blog_files = defaultdict(list)
    for p in blog.rglob("*.md"):
        blog_files[p.stem].append(p)
    project_files = defaultdict(list)
    if projects.is_dir():
        for p in projects.rglob("*.md"):
            project_files[p.stem].append(p)

    with csv_path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not COLUMNS.issubset(set(reader.fieldnames or [])):
            ap.error("CSV must contain: " + ", ".join(sorted(COLUMNS)))
        rows = list(reader)

    # Prevent ambiguous CSV rows from assigning conflicting images to one slug.
    by_slug = defaultdict(set)
    for row in rows:
        if row["slug"].strip() and row["image_file"].strip():
            by_slug[row["slug"].strip()].add(row["image_file"].strip())

    report = []
    changes = []
    for row in rows:
        slug = row["slug"].strip()
        image_file = row["image_file"].strip().replace("\\", "/").lstrip("/")
        record = {key: row.get(key, "") for key in ("post_id", "post_title", "slug", "image_id", "image_file")}
        record.update(status="", blog_file="", suggested_match="", image_url="")
        matches = blog_files.get(slug, [])
        if not slug or not image_file:
            record["status"] = "missing_csv_data"
        elif len(by_slug[slug]) > 1 or len(matches) > 1:
            record["status"] = "ambiguous_duplicate"
        elif not matches:
            record["status"] = "unmatched_slug"
            if project_files.get(slug):
                record["suggested_match"] = "project: " + str(project_files[slug][0].relative_to(root))
            else:
                suggestions = difflib.get_close_matches(slug, blog_files.keys(), n=3, cutoff=0.65)
                record["suggested_match"] = "; ".join(suggestions)
        else:
            target = matches[0]
            record["blog_file"] = str(target.relative_to(root))
            # Reject traversal and unexpected absolute paths from CSV.
            asset = (uploads / image_file).resolve()
            if not asset.is_relative_to(uploads.resolve()):
                record["status"] = "unsafe_image_path"
            elif not asset.is_file():
                record["status"] = "missing_image_file"
            else:
                text = target.read_text(encoding="utf-8")
                fm = FRONTMATTER.match(text)
                if not fm:
                    record["status"] = "invalid_frontmatter"
                elif IMAGE_KEY.search(fm.group(2)):
                    record["status"] = "already_has_image"
                else:
                    url = "/wp-content/uploads/" + quote(image_file, safe="/-._~")
                    record["image_url"] = url
                    record["status"] = "ready" if not args.apply else "updated"
                    newline = "\r\n" if "\r\n" in text else "\n"
                    new_text = text[:fm.end(2)] + "image: '" + url.replace("'", "''") + "'" + newline + text[fm.end(2):]
                    changes.append((target, new_text))
        report.append(record)

    # Write the report before any edits. No writes to Markdown without --apply.
    with report_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(report[0]) if report else ["post_id", "post_title", "slug", "image_id", "image_file", "status", "blog_file", "suggested_match", "image_url"])
        writer.writeheader()
        writer.writerows(report)
    if args.apply:
        for target, new_text in changes:
            target.write_text(new_text, encoding="utf-8")
    counts = defaultdict(int)
    for row in report:
        counts[row["status"]] += 1
    print("Mode:", "APPLY" if args.apply else "DRY RUN")
    for status, count in sorted(counts.items()):
        print(f"  {status}: {count}")
    print("Report:", report_path)
    print("Markdown files modified:", len(changes) if args.apply else 0)


if __name__ == "__main__":
    main()

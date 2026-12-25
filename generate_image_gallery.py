"""Generate a local HTML gallery for the homestead weather images."""

import argparse
from html import escape
import os
from pathlib import Path
from urllib.parse import quote

IMAGE_DIRECTORY = Path("/home/bakerjg/Projects/homestead-weather/images")
DEFAULT_OUTPUT = "image_gallery.html"
IMAGE_EXTENSIONS = {".bmp", ".gif", ".jpeg", ".jpg", ".png", ".svg", ".webp"}


def _relative_image_url(image_path: Path, output_directory: Path) -> str:
    relative_path = os.path.relpath(image_path, output_directory)
    return quote(Path(relative_path).as_posix(), safe="/")


def generate_gallery(image_directory: Path, output_path: Path) -> int:
    """Write a thumbnail gallery and return the number of images included."""

    if not image_directory.is_dir():
        raise FileNotFoundError(f"Image dir does not exist: {image_directory}")

    images = sorted(
        (
            path
            for path in image_directory.iterdir()
            if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
        ),
        key=lambda path: path.name.casefold(),
    )

    thumbnails = []
    viewers = []
    output_directory = output_path.parent
    for index, image_path in enumerate(images):
        image_url = escape(
            _relative_image_url(image_path, output_directory), quote=True
        )
        image_name = escape(image_path.name)
        viewer_id = f"image-{index}"

        thumbnails.append(
            f'\t\t\t<a class="thumbnail" href="#{viewer_id}">\n'
            f'\t\t\t\t<img src="{image_url}" alt="{image_name}" '
            f'width="150" height="150" loading="lazy">\n'
            f"\t\t\t\t<span>{image_name}</span>\n"
            f"\t\t\t</a>\n"
        )
        viewers.append(
            f'\t<section class="viewer" id="{viewer_id}">\n'
            f'\t\t<a class="close" href="#gallery" '
            f'aria-label="Close image">Close</a>\n'
            f'\t\t<img src="{image_url}" alt="{image_name}">\n'
            f"\t</section>\n"
        )

    empty_message = (
        '<p class="empty">No supported images found in this directory.</p>'
        if not images
        else ""
    )
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Weather Image Gallery</title>
  <link rel="stylesheet" type="text/css" href="assets/image_gallery.css">
</head>
<body>
  <main id="gallery">
    <h1>Weather Image Gallery</h1>
    {empty_message}
    <div class="gallery">
{"".join(thumbnails)}
    </div>
  </main>
{"".join(viewers)}
</body>
</html>
"""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")
    return len(images)


def main() -> None:
    """Entry point for html generation"""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=IMAGE_DIRECTORY / DEFAULT_OUTPUT,
        help=f"HTML output path (default: {IMAGE_DIRECTORY / DEFAULT_OUTPUT})",
    )
    args = parser.parse_args()

    count = generate_gallery(IMAGE_DIRECTORY, args.output)
    print(f"Generated {args.output} with {count} image(s).")


if __name__ == "__main__":
    main()

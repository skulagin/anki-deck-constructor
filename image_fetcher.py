"""
Image fetching for vocabulary cards using DuckDuckGo Image Search.
AI generates smart search queries for better image relevance.
"""
import hashlib
import time
import io
from pathlib import Path
from typing import Optional, List
from PIL import Image
import requests
from ddgs import DDGS
import config

# Rate limiting state
_last_request_time = 0

# Image settings
MAX_IMAGE_SIZE = 500  # Max width/height in pixels
MAX_RETRIES = 3  # Number of image URLs to try
REQUEST_TIMEOUT = 10


def _rate_limit():
    """Apply rate limiting between requests."""
    global _last_request_time
    elapsed = time.time() - _last_request_time
    if elapsed < config.IMAGE_REQUEST_DELAY:
        time.sleep(config.IMAGE_REQUEST_DELAY - elapsed)
    _last_request_time = time.time()


def get_image_filename(word: str) -> str:
    """
    Generate a safe filename for image based on word hash.

    Args:
        word: The word to generate filename for

    Returns:
        Safe filename string
    """
    word_hash = hashlib.md5(word.encode('utf-8')).hexdigest()[:12]
    safe_word = "".join(c if c.isalnum() else "_" for c in word)[:20]
    return f"{safe_word}_{word_hash}.jpg"


def resize_image(image_data: bytes, max_size: int = MAX_IMAGE_SIZE) -> bytes:
    """
    Resize image to fit within max dimensions while preserving aspect ratio.

    Args:
        image_data: Raw image bytes
        max_size: Maximum width or height

    Returns:
        Resized image as JPEG bytes
    """
    try:
        img = Image.open(io.BytesIO(image_data))

        # Convert to RGB if necessary (for PNG with transparency, etc.)
        if img.mode in ('RGBA', 'P', 'LA'):
            background = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
            img = background
        elif img.mode != 'RGB':
            img = img.convert('RGB')

        # Calculate new size
        width, height = img.size
        if width > max_size or height > max_size:
            if width > height:
                new_width = max_size
                new_height = int(height * (max_size / width))
            else:
                new_height = max_size
                new_width = int(width * (max_size / height))
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Save as JPEG
        output = io.BytesIO()
        img.save(output, format='JPEG', quality=85, optimize=True)
        return output.getvalue()

    except Exception as e:
        print(f"    [Warning] Image resize failed: {e}")
        return image_data


def search_images_ddg(query: str, max_results: int = 5) -> List[str]:
    """
    Search for images using DuckDuckGo.

    Args:
        query: Search query
        max_results: Maximum number of image URLs to return

    Returns:
        List of image URLs
    """
    _rate_limit()

    try:
        with DDGS() as ddgs:
            results = list(ddgs.images(
                query,
                max_results=max_results,
                safesearch="moderate",
                size="Medium"  # Request medium-sized images
            ))

        # Extract image URLs
        urls = [r.get('image') for r in results if r.get('image')]
        return urls[:max_results]

    except Exception as e:
        print(f"    [Warning] DuckDuckGo search failed for '{query}': {e}")
        return []


def download_image(url: str) -> Optional[bytes]:
    """
    Download image from URL with error handling.

    Args:
        url: Image URL

    Returns:
        Image bytes or None if failed
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()

        content_type = response.headers.get('content-type', '')
        if 'image' not in content_type.lower() and not url.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
            return None

        if len(response.content) < 1000:  # Likely an error page, not an image
            return None

        return response.content

    except Exception:
        return None


def fetch_image(word_ro: str, image_query: str, force: bool = False) -> Optional[str]:
    """
    Fetch and save image for a word using AI-generated search query.

    Args:
        word_ro: Romanian word (used for filename)
        image_query: AI-generated search query for finding relevant image
        force: If True, refetch even if file exists

    Returns:
        Filename of saved image, or None if failed
    """
    if config.SKIP_IMAGES:
        return None

    if not image_query:
        return None

    filename = get_image_filename(word_ro)
    filepath = config.IMAGES_DIR / filename

    # Skip if already exists
    if filepath.exists() and not force:
        return filename

    # Search for images
    image_urls = search_images_ddg(image_query, max_results=MAX_RETRIES)

    if not image_urls:
        # Fallback: try simpler query
        simple_query = image_query.split()[0] if ' ' in image_query else image_query
        image_urls = search_images_ddg(simple_query, max_results=MAX_RETRIES)

    # Try downloading from each URL until success
    for i, url in enumerate(image_urls):
        image_data = download_image(url)
        if image_data:
            # Resize image to reduce file size
            resized_data = resize_image(image_data, MAX_IMAGE_SIZE)
            filepath.write_bytes(resized_data)
            return filename

    return None


def fetch_image_with_fallback(word_ro: str, image_query: str, word_en: str) -> Optional[str]:
    """
    Fetch image with multiple fallback strategies.

    Args:
        word_ro: Romanian word
        image_query: AI-generated query (preferred)
        word_en: English translation (fallback)

    Returns:
        Filename or None
    """
    # Try AI-generated query first
    result = fetch_image(word_ro, image_query)

    # Fallback to English translation if AI query failed
    if result is None and word_en and word_en != image_query:
        result = fetch_image(word_ro, word_en, force=True)

    return result


def batch_fetch_images(words: list) -> dict:
    """
    Fetch images for a batch of word data.

    Args:
        words: List of dicts with 'word_ro', 'image_query', 'word_en'

    Returns:
        Dictionary mapping word_ro to image filename (or None)
    """
    results = {}

    if config.SKIP_IMAGES:
        print("  [Skip] Image fetching disabled")
        return {w['word_ro']: None for w in words}

    for i, word_data in enumerate(words):
        word_ro = word_data.get('word_ro', '')
        image_query = word_data.get('image_query', '')
        word_en = word_data.get('word_en', '')

        print(f"  Fetching image {i+1}/{len(words)}: '{image_query}'")
        filename = fetch_image_with_fallback(word_ro, image_query, word_en)
        results[word_ro] = filename

    return results


def get_image_tag(filename: Optional[str]) -> str:
    """
    Generate Anki image tag for a filename.

    Args:
        filename: Image filename or None

    Returns:
        Anki image tag string like <img src="filename.jpg">
    """
    if filename:
        return f'<img src="{filename}">'
    return ""

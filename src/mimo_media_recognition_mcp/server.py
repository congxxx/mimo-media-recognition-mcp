"""
MIMO Media Recognition MCP Server

An MCP server that enables AI assistants to understand and analyze
images, audio, and video using Xiaomi's MIMO multimodal model.
"""

import base64
import mimetypes
import os
from pathlib import Path
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP
from tenacity import retry, stop_after_attempt, wait_exponential

# Initialize MCP server
mcp = FastMCP("mimo-media-recognition")


# ============================================================================
# Configuration
# ============================================================================

def load_mimo_settings() -> dict[str, Any]:
    """Load MIMO configuration from environment variables."""
    api_key = os.getenv("MIMO_API_KEY", "").strip()
    api_base = os.getenv("MIMO_API_BASE", "").strip()
    model = os.getenv("MIMO_MODEL", "").strip()
    
    missing = []
    if not api_key:
        missing.append("MIMO_API_KEY")
    if not api_base:
        missing.append("MIMO_API_BASE")
    if not model:
        missing.append("MIMO_MODEL")
    
    if missing:
        raise RuntimeError(
            f"Missing required configuration: {', '.join(missing)}. "
            "Please set these environment variables in your MCP config."
        )
    
    return {
        "api_key": api_key,
        "api_base": api_base,
        "model": model,
        "max_image_size_mb": int(os.getenv("MIMO_MAX_IMAGE_SIZE_MB", "20")),
        "max_audio_size_mb": int(os.getenv("MIMO_MAX_AUDIO_SIZE_MB", "50")),
        "max_video_size_mb": int(os.getenv("MIMO_MAX_VIDEO_SIZE_MB", "200")),
        "max_images": int(os.getenv("MIMO_MAX_IMAGES", "6")),
        "max_audios": int(os.getenv("MIMO_MAX_AUDIOS", "3")),
        "max_videos": int(os.getenv("MIMO_MAX_VIDEOS", "1")),
    }


def build_chat_completions_url(api_base: str) -> str:
    """Build the complete chat completions URL."""
    api_base = api_base.rstrip("/")
    if api_base.endswith("/chat/completions"):
        return api_base
    return f"{api_base}/chat/completions"


# ============================================================================
# MIME Type Detection
# ============================================================================

def guess_mime_type(file_path: Path, media_type: str) -> str:
    """Guess MIME type from file extension."""
    mime_type, _ = mimetypes.guess_type(str(file_path))
    
    if mime_type is not None:
        return mime_type
    
    # Fallback to extension mapping
    ext = file_path.suffix.lower()
    
    if media_type == "image":
        mapping = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".webp": "image/webp",
            ".gif": "image/gif",
            ".bmp": "image/bmp",
        }
    elif media_type == "audio":
        mapping = {
            ".mp3": "audio/mpeg",
            ".wav": "audio/wav",
            ".m4a": "audio/mp4",
            ".ogg": "audio/ogg",
            ".flac": "audio/flac",
            ".aac": "audio/aac",
        }
    elif media_type == "video":
        mapping = {
            ".mp4": "video/mp4",
            ".mov": "video/quicktime",
            ".avi": "video/x-msvideo",
            ".mkv": "video/x-matroska",
            ".webm": "video/webm",
            ".flv": "video/x-flv",
        }
    else:
        raise ValueError(f"Unknown media type: {media_type}")
    
    if ext in mapping:
        return mapping[ext]
    
    supported = ', '.join(mapping.keys())
    raise ValueError(
        f"Unsupported {media_type} format: {ext}. Supported: {supported}"
    )


# ============================================================================
# File Processing
# ============================================================================

def local_file_to_data_url(
    file_path: str,
    media_type: str,
    max_size_mb: int
) -> str:
    """Convert local file to data URL."""
    if not file_path or not file_path.strip():
        raise ValueError(f"{media_type.capitalize()} path cannot be empty")
    
    path = Path(file_path).expanduser().resolve()
    
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if not path.is_file():
        raise ValueError(f"Path is not a file: {path}")
    
    size_mb = path.stat().st_size / 1024 / 1024
    if size_mb > max_size_mb:
        raise ValueError(
            f"File too large: {size_mb:.1f}MB (max: {max_size_mb}MB)"
        )
    
    mime_type = guess_mime_type(path, media_type)
    
    with path.open("rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    
    return f"data:{mime_type};base64,{encoded}"


def validate_url(url: str, media_type: str) -> str:
    """Validate URL format."""
    if not url or not url.strip():
        raise ValueError(f"{media_type.capitalize()} URL cannot be empty")
    
    url = url.strip()
    valid_prefixes = ("http://", "https://", "data:")
    
    if not any(url.startswith(p) for p in valid_prefixes):
        raise ValueError(
            f"URL must start with http://, https://, or data:"
        )
    
    return url


def build_media_urls(
    media_type: str,
    file_path: str | None = None,
    file_url: str | None = None,
    file_paths: list[str] | None = None,
    file_urls: list[str] | None = None,
    max_files: int = 6,
    max_size_mb: int = 20,
) -> list[str]:
    """Build list of media URLs from various input sources."""
    result: list[str] = []
    
    if file_path:
        result.append(local_file_to_data_url(file_path, media_type, max_size_mb))
    
    if file_paths:
        if not isinstance(file_paths, (list, tuple)):
            raise ValueError(f"{media_type}_paths must be a list")
        for path in file_paths:
            result.append(local_file_to_data_url(path, media_type, max_size_mb))
    
    if file_url:
        result.append(validate_url(file_url, media_type))
    
    if file_urls:
        if not isinstance(file_urls, (list, tuple)):
            raise ValueError(f"{media_type}_urls must be a list")
        for url in file_urls:
            result.append(validate_url(url, media_type))
    
    if not result:
        raise ValueError(
            f"At least one {media_type} required: "
            f"provide {media_type}_path, {media_type}_url, "
            f"{media_type}_paths, or {media_type}_urls"
        )
    
    if len(result) > max_files:
        raise ValueError(
            f"Too many {media_type} files: {len(result)} (max: {max_files})"
        )
    
    return result


# ============================================================================
# API Client
# ============================================================================

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    reraise=True,
)
async def call_mimo_api(
    media_urls: list[str],
    media_type: str,
    prompt: str,
    system_prompt: str | None,
    temperature: float,
    max_tokens: int,
) -> str:
    """Call MIMO API with retry logic."""
    if not prompt or not prompt.strip():
        raise ValueError("prompt cannot be empty")
    if not 0 <= temperature <= 2:
        raise ValueError("temperature must be between 0 and 2")
    if not 1 <= max_tokens <= 32000:
        raise ValueError("max_tokens must be between 1 and 32000")
    
    settings = load_mimo_settings()
    endpoint = build_chat_completions_url(settings["api_base"])
    
    messages: list[dict[str, Any]] = []
    if system_prompt and system_prompt.strip():
        messages.append({"role": "system", "content": system_prompt})
    
    # Build content based on media type
    content: list[dict[str, Any]] = []
    for url in media_urls:
        if media_type == "image":
            content.append({"type": "image_url", "image_url": {"url": url}})
        elif media_type == "audio":
            content.append({"type": "audio_url", "audio_url": {"url": url}})
        elif media_type == "video":
            content.append({"type": "video_url", "video_url": {"url": url}})
    
    content.append({"type": "text", "text": prompt})
    messages.append({"role": "user", "content": content})
    
    payload = {
        "model": settings["model"],
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    
    headers = {
        "api-key": settings["api_key"],
        "Content-Type": "application/json",
    }
    
    async with httpx.AsyncClient(timeout=180.0) as client:
        response = await client.post(endpoint, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]


# ============================================================================
# MCP Tools - Image
# ============================================================================

@mcp.tool()
async def understand_image(
    prompt: str,
    image_path: str | None = None,
    image_url: str | None = None,
    image_paths: list[str] | None = None,
    image_urls: list[str] | None = None,
    system_prompt: str | None = None,
    temperature: float = 0.2,
    max_tokens: int = 12000,
) -> str:
    """
    Analyze images using MIMO multimodal model.
    
    Args:
        prompt: Analysis task (e.g., "Describe this image", "Extract text")
        image_path: Path to a single local image
        image_url: URL of a single remote image
        image_paths: List of paths to local images
        image_urls: List of URLs to remote images
        system_prompt: Optional system prompt
        temperature: Randomness (0-2), default: 0.2
        max_tokens: Maximum response length
    
    Returns:
        MIMO model's analysis of the image(s)
    """
    settings = load_mimo_settings()
    
    urls = build_media_urls(
        media_type="image",
        file_path=image_path,
        file_url=image_url,
        file_paths=image_paths,
        file_urls=image_urls,
        max_files=settings["max_images"],
        max_size_mb=settings["max_image_size_mb"],
    )
    
    return await call_mimo_api(
        media_urls=urls,
        media_type="image",
        prompt=prompt,
        system_prompt=system_prompt,
        temperature=temperature,
        max_tokens=max_tokens,
    )


# ============================================================================
# MCP Tools - Audio
# ============================================================================

@mcp.tool()
async def understand_audio(
    prompt: str,
    audio_path: str | None = None,
    audio_url: str | None = None,
    audio_paths: list[str] | None = None,
    audio_urls: list[str] | None = None,
    system_prompt: str | None = None,
    temperature: float = 0.2,
    max_tokens: int = 12000,
) -> str:
    """
    Analyze audio files using MIMO multimodal model.
    
    Supports: speech recognition, audio content analysis, 
    music genre detection, sound event detection, etc.
    
    Args:
        prompt: Analysis task (e.g., "Transcribe this audio", "What genre is this music?")
        audio_path: Path to a single local audio file
        audio_url: URL of a single remote audio file
        audio_paths: List of paths to local audio files
        audio_urls: List of URLs to remote audio files
        system_prompt: Optional system prompt
        temperature: Randomness (0-2), default: 0.2
        max_tokens: Maximum response length
    
    Returns:
        MIMO model's analysis of the audio
    """
    settings = load_mimo_settings()
    
    urls = build_media_urls(
        media_type="audio",
        file_path=audio_path,
        file_url=audio_url,
        file_paths=audio_paths,
        file_urls=audio_urls,
        max_files=settings["max_audios"],
        max_size_mb=settings["max_audio_size_mb"],
    )
    
    return await call_mimo_api(
        media_urls=urls,
        media_type="audio",
        prompt=prompt,
        system_prompt=system_prompt,
        temperature=temperature,
        max_tokens=max_tokens,
    )


# ============================================================================
# MCP Tools - Video
# ============================================================================

@mcp.tool()
async def understand_video(
    prompt: str,
    video_path: str | None = None,
    video_url: str | None = None,
    system_prompt: str | None = None,
    temperature: float = 0.2,
    max_tokens: int = 12000,
) -> str:
    """
    Analyze video files using MIMO multimodal model.
    
    Supports: video content description, scene analysis,
    action recognition, object tracking, etc.
    
    Args:
        prompt: Analysis task (e.g., "Describe what's happening in this video")
        video_path: Path to a local video file
        video_url: URL of a remote video file
        system_prompt: Optional system prompt
        temperature: Randomness (0-2), default: 0.2
        max_tokens: Maximum response length
    
    Returns:
        MIMO model's analysis of the video
    """
    settings = load_mimo_settings()
    
    urls = build_media_urls(
        media_type="video",
        file_path=video_path,
        file_url=video_url,
        max_files=settings["max_videos"],
        max_size_mb=settings["max_video_size_mb"],
    )
    
    return await call_mimo_api(
        media_urls=urls,
        media_type="video",
        prompt=prompt,
        system_prompt=system_prompt,
        temperature=temperature,
        max_tokens=max_tokens,
    )


# ============================================================================
# MCP Resources
# ============================================================================

@mcp.resource("mimo://config")
def get_config() -> str:
    """Get current MIMO configuration (API key is masked)."""
    try:
        settings = load_mimo_settings()
        key = settings["api_key"]
        
        if len(key) >= 10:
            masked = f"{key[:6]}...{key[-4:]}"
        elif len(key) > 0:
            masked = "***"
        else:
            masked = "not set"
        
        return (
            f"MIMO_API_BASE={settings['api_base']}\n"
            f"MIMO_MODEL={settings['model']}\n"
            f"MIMO_API_KEY={masked}\n"
            f"\n"
            f"Image: max {settings['max_images']} files, "
            f"{settings['max_image_size_mb']}MB each\n"
            f"Audio: max {settings['max_audios']} files, "
            f"{settings['max_audio_size_mb']}MB each\n"
            f"Video: max {settings['max_videos']} files, "
            f"{settings['max_video_size_mb']}MB each\n"
        )
    except RuntimeError as e:
        return f"Configuration error: {e}"


# ============================================================================
# Entry Point
# ============================================================================

def main() -> None:
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()

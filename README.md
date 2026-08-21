

# MIMO Media Recognition MCP Server

[English](#english) | [中文](#中文)

---

<a name="english"></a>
## English

A Model Context Protocol (MCP) server that enables AI assistants to understand and analyze **images, audio, and video** using Xiaomi's MIMO multimodal model.

### Features

- **Image Recognition**: Describe, analyze, and extract information from images
- **Audio Recognition**: Speech-to-text, music genre detection, audio content analysis
- **Video Recognition**: Video content description, scene analysis, action recognition
- **Batch Processing**: Support for multiple files in a single request
- **Flexible Prompting**: Customizable prompts and system prompts
- **Configurable Limits**: Adjustable file size and count limits via environment variables
- **Robust Error Handling**: Comprehensive input validation and retry mechanisms

### Installation

Requires Python 3.10 or later.

#### Option 1: Install from Source

```bash
git clone https://github.com/yourusername/mimo-media-recognition-mcp.git
cd mimo-media-recognition-mcp
pip install -e .
```

#### Option 2: Install via pip (when published)

```bash
pip install mimo-media-recognition-mcp
```

### Configuration

#### For Claude Code (Recommended)

Claude Code supports three scopes for MCP configuration:

| Scope | Description | Use Case |
|-------|-------------|----------|
| `local` (default) | Current directory only | Single project |
| `project` | Current directory (commit to Git) | Team sharing |
| `user` | Global (all projects) | Personal universal use |

**Complete Installation Steps:**

```bash
# Step 1: Install uv (if not already installed)
pip install uv

# Step 2: Create virtual environment and install dependencies
# Note: Use pure English path to avoid encoding issues
cd F:\Learning\mimo-media-recognition-mcp
uv venv .venv
uv pip install -e .

# Step 3: Add to Claude Code (Global - Recommended)
claude mcp add mimo-media --scope user --env MIMO_API_KEY="your-api-key" --env MIMO_API_BASE="https://token-plan-cn.xiaomimimo.com/v1" --env MIMO_MODEL="mimo-v2-omni" -- "F:\Learning\mimo-media-recognition-mcp\.venv\Scripts\python.exe" -m mimo_media_recognition_mcp.server
```

**Verify Installation:**

```bash
claude mcp list                    # List MCPs in current scope
claude mcp list --scope user       # List global MCPs
claude mcp get mimo-media          # View MCP details (should show "✓ Connected")
```

**Remove MCP:**

```bash
claude mcp remove mimo-media --scope user
```

**Troubleshooting:**

| Issue | Solution |
|-------|----------|
| `failed` status | Check if the folder path contains Chinese characters; use pure English path |
| `Conflicting scopes` warning | Remove duplicate configs: `claude mcp remove mimo-media -s local` |
| Command not found | Use absolute path to Python executable in `.venv\Scripts\python.exe` |
| API Key exposed | Regenerate a new key from MIMO platform immediately |

#### For Claude Desktop / Cursor / Cherry Studio

Add to your MCP client configuration:

```json
{
  "mcpServers": {
    "mimo-media-recognition": {
      "command": "python",
      "args": ["-m", "mimo_media_recognition_mcp.server"],
      "env": {
        "MIMO_API_KEY": "your-api-key",
        "MIMO_API_BASE": "https://api.xiaomimimo.com/v1",
        "MIMO_MODEL": "mimo-v2-omni",
        "MIMO_MAX_IMAGE_SIZE_MB": "20",
        "MIMO_MAX_AUDIO_SIZE_MB": "50",
        "MIMO_MAX_VIDEO_SIZE_MB": "200",
        "MIMO_MAX_IMAGES": "6",
        "MIMO_MAX_AUDIOS": "3",
        "MIMO_MAX_VIDEOS": "1"
      }
    }
  }
}
```

#### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `MIMO_API_KEY` | Yes | - | Your MIMO API key |
| `MIMO_API_BASE` | Yes | - | MIMO API endpoint URL |
| `MIMO_MODEL` | Yes | - | Model name (e.g., `mimo-v2-omni`) |
| `MIMO_MAX_IMAGE_SIZE_MB` | No | 20 | Maximum image size in MB |
| `MIMO_MAX_AUDIO_SIZE_MB` | No | 50 | Maximum audio size in MB |
| `MIMO_MAX_VIDEO_SIZE_MB` | No | 200 | Maximum video size in MB |
| `MIMO_MAX_IMAGES` | No | 6 | Maximum number of images per request |
| `MIMO_MAX_AUDIOS` | No | 3 | Maximum number of audio files per request |
| `MIMO_MAX_VIDEOS` | No | 1 | Maximum number of videos per request |

### Usage Examples

Once installed, you can directly ask Claude Code:

```
Analyze this image: /path/to/photo.jpg
Transcribe this audio: /path/to/recording.mp3
Describe what's happening in this video: /path/to/video.mp4
```

### Available Tools

#### `understand_image`

Analyzes one or more images using the MIMO multimodal model.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `prompt` | string | Yes | The analysis task (e.g., "Describe this image", "Extract text") |
| `image_path` | string | No | Path to a single local image |
| `image_url` | string | No | URL of a single remote image |
| `image_paths` | string[] | No | Paths to multiple local images |
| `image_urls` | string[] | No | URLs of multiple remote images |
| `system_prompt` | string | No | System prompt to set AI behavior |
| `temperature` | float | No | Randomness (0-2), default: 0.2 |
| `max_tokens` | int | No | Maximum response length, default: 12000 |

**Example Usage:**

```python
# Analyze a single image
understand_image(
    prompt="Describe what's in this image",
    image_path="/path/to/photo.jpg"
)

# Compare two images
understand_image(
    prompt="What are the differences between these two screenshots?",
    image_paths=["/path/before.png", "/path/after.png"]
)
```

**Supported Formats:** JPEG, PNG, WebP, GIF, BMP

---

#### `understand_audio`

Analyzes audio files using the MIMO multimodal model.

**Use Cases:**
- Speech recognition and transcription
- Music genre and mood detection
- Audio content analysis
- Sound event detection

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `prompt` | string | Yes | The analysis task (e.g., "Transcribe this audio") |
| `audio_path` | string | No | Path to a single local audio file |
| `audio_url` | string | No | URL of a single remote audio file |
| `audio_paths` | string[] | No | Paths to multiple local audio files |
| `audio_urls` | string[] | No | URLs of multiple remote audio files |
| `system_prompt` | string | No | System prompt |
| `temperature` | float | No | Randomness (0-2), default: 0.2 |
| `max_tokens` | int | No | Maximum response length, default: 12000 |

**Example Usage:**

```python
# Transcribe speech
understand_audio(
    prompt="Transcribe the speech in this audio file",
    audio_path="/path/to/recording.mp3"
)

# Analyze music
understand_audio(
    prompt="What genre is this music? Describe the mood and instruments.",
    audio_path="/path/to/music.mp3"
)

# Compare two audio clips
understand_audio(
    prompt="Are these two audio clips from the same speaker?",
    audio_paths=["/path/sample1.wav", "/path/sample2.wav"]
)
```

**Supported Formats:** MP3, WAV, M4A, OGG, FLAC, AAC

---

#### `understand_video`

Analyzes video files using the MIMO multimodal model.

**Use Cases:**
- Video content description
- Scene analysis and summarization
- Action and event recognition
- Object tracking

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `prompt` | string | Yes | The analysis task (e.g., "Describe what's happening") |
| `video_path` | string | No | Path to a local video file |
| `video_url` | string | No | URL of a remote video file |
| `system_prompt` | string | No | System prompt |
| `temperature` | float | No | Randomness (0-2), default: 0.2 |
| `max_tokens` | int | No | Maximum response length, default: 12000 |

**Example Usage:**

```python
# Describe video content
understand_video(
    prompt="Describe what's happening in this video",
    video_path="/path/to/video.mp4"
)

# Analyze specific aspects
understand_video(
    prompt="List all the objects that appear in this video and when they appear",
    video_path="/path/to/video.mp4"
)

# Analyze video from URL
understand_video(
    prompt="Summarize the main events in this video",
    video_url="https://example.com/video.mp4"
)
```

**Supported Formats:** MP4, MOV, AVI, MKV, WebM, FLV

---

### Available Resources

#### `mimo://config`

Returns current configuration information (API key is masked for security).

---

### Architecture

```
┌─────────────┐     ┌─────────────────────────────┐     ┌─────────────┐
│   AI Host   │────→│   MIMO Media Recognition    │────→│  MIMO API   │
│(Claude/etc) │←────│         MCP Server          │←────│             │
└─────────────┘     └─────────────────────────────┘     └─────────────┘
                            │
            ┌───────────────┼───────────────┐
            │               │               │
    ┌───────▼──────┐ ┌──────▼─────┐ ┌──────▼──────┐
    │understand_image│ │understand_ │ │understand_  │
    │    (Tool)     │ │  audio     │ │  video      │
    │               │ │  (Tool)    │ │  (Tool)     │
    └───────────────┘ └────────────┘ └─────────────┘
```

---

### Development

#### Setup Development Environment

```bash
git clone https://github.com/yourusername/mimo-media-recognition-mcp.git
cd mimo-media-recognition-mcp
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e ".[dev]"
```

#### Debug with MCP Inspector

```bash
export MIMO_API_KEY="your-api-key"
export MIMO_API_BASE="https://api.xiaomimimo.com/v1"
export MIMO_MODEL="mimo-v2-omni"

mcp dev src/mimo_media_recognition_mcp/server.py
```

---

### License

MIT License - see [LICENSE](LICENSE) for details.

---

<a name="中文"></a>
## 中文

一个基于 Model Context Protocol (MCP) 的服务器，让 AI 助手能够使用小米 MIMO 多模态模型理解和分析**图片、音频和视频**。

### 功能特性

- **图片识别**：描述、分析图片，提取信息
- **音频识别**：语音转文字、音乐风格检测、音频内容分析
- **视频识别**：视频内容描述、场景分析、动作识别
- **批量处理**：单次请求支持多个文件
- **灵活提示**：可自定义提示词和系统提示词
- **可配置限制**：通过环境变量调整文件大小和数量限制
- **健壮的错误处理**：完善的输入验证和重试机制

### 安装

#### 方式一：从源码安装

```bash
git clone https://github.com/yourusername/mimo-media-recognition-mcp.git
cd mimo-media-recognition-mcp
pip install -e .
```

#### 方式二：通过 pip 安装（发布后）

```bash
pip install mimo-media-recognition-mcp
```

### 配置

#### Claude Code 配置（推荐）

Claude Code 支持三种作用域配置：

| 作用域 | 说明 | 适用场景 |
|--------|------|----------|
| `local` (默认) | 仅当前目录 | 单个项目 |
| `project` | 当前目录（可提交到 Git） | 团队共享 |
| `user` | 全局（所有项目） | 个人通用 |

**完整安装步骤：**

```bash
# 步骤 1：安装 uv（如未安装）
pip install uv

# 步骤 2：创建虚拟环境并安装依赖
# 注意：使用纯英文路径避免编码问题
cd F:\Learning\mimo-media-recognition-mcp
uv venv .venv
uv pip install -e .

# 步骤 3：添加到 Claude Code（全局 - 推荐）
claude mcp add mimo-media --scope user --env MIMO_API_KEY="你的 API Key" --env MIMO_API_BASE="https://token-plan-cn.xiaomimimo.com/v1" --env MIMO_MODEL="mimo-v2-omni" -- "F:\Learning\mimo-media-recognition-mcp\.venv\Scripts\python.exe" -m mimo_media_recognition_mcp.server
```

**验证安装：**

```bash
claude mcp list                    # 查看当前作用域的 MCP
claude mcp list --scope user       # 查看全局 MCP
claude mcp get mimo-media          # 查看 MCP 详情（应显示 "✓ Connected"）
```

**移除 MCP：**

```bash
claude mcp remove mimo-media --scope user
```

**常见问题：**

| 问题 | 解决方案 |
|------|---------|
| `failed` 状态 | 检查文件夹路径是否包含中文；使用纯英文路径 |
| `Conflicting scopes` 警告 | 删除重复配置：`claude mcp remove mimo-media -s local` |
| 命令找不到 | 使用 `.venv\Scripts\python.exe` 的绝对路径 |
| API Key 泄露 | 立即去 MIMO 平台重新生成新 Key |

#### Claude Desktop / Cursor / Cherry Studio 配置

在 MCP 客户端配置中添加：

```json
{
  "mcpServers": {
    "mimo-media-recognition": {
      "command": "python",
      "args": ["-m", "mimo_media_recognition_mcp.server"],
      "env": {
        "MIMO_API_KEY": "你的 API Key",
        "MIMO_API_BASE": "https://api.xiaomimimo.com/v1",
        "MIMO_MODEL": "mimo-v2-omni",
        "MIMO_MAX_IMAGE_SIZE_MB": "20",
        "MIMO_MAX_AUDIO_SIZE_MB": "50",
        "MIMO_MAX_VIDEO_SIZE_MB": "200",
        "MIMO_MAX_IMAGES": "6",
        "MIMO_MAX_AUDIOS": "3",
        "MIMO_MAX_VIDEOS": "1"
      }
    }
  }
}
```

#### 环境变量说明

| 变量 | 必需 | 默认值 | 说明 |
|------|------|--------|------|
| `MIMO_API_KEY` | 是 | - | 你的 MIMO API 密钥 |
| `MIMO_API_BASE` | 是 | - | MIMO API 请求地址 |
| `MIMO_MODEL` | 是 | - | 模型名称（如 `mimo-v2-omni`） |
| `MIMO_MAX_IMAGE_SIZE_MB` | 否 | 20 | 单张图片最大大小（MB） |
| `MIMO_MAX_AUDIO_SIZE_MB` | 否 | 50 | 单个音频最大大小（MB） |
| `MIMO_MAX_VIDEO_SIZE_MB` | 否 | 200 | 单个视频最大大小（MB） |
| `MIMO_MAX_IMAGES` | 否 | 6 | 单次请求最多图片数 |
| `MIMO_MAX_AUDIOS` | 否 | 3 | 单次请求最多音频数 |
| `MIMO_MAX_VIDEOS` | 否 | 1 | 单次请求最多视频数 |

### 使用示例

安装完成后，直接对 Claude Code 说：

```
分析这张图片：/path/to/photo.jpg
转录这段音频：/path/to/recording.mp3
描述这个视频的内容：/path/to/video.mp4
```

### 可用工具

#### `understand_image`

使用 MIMO 多模态模型分析一张或多张图片。

**参数：**

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `prompt` | string | 是 | 分析任务（如"描述这张图片"） |
| `image_path` | string | 否 | 单张本地图片路径 |
| `image_url` | string | 否 | 单张远程图片 URL |
| `image_paths` | string[] | 否 | 多张本地图片路径 |
| `image_urls` | string[] | 否 | 多张远程图片 URL |
| `system_prompt` | string | 否 | 系统提示词 |
| `temperature` | float | 否 | 随机性（0-2），默认 0.2 |
| `max_tokens` | int | 否 | 最大返回长度，默认 12000 |

**使用示例：**

```python
# 分析单张图片
understand_image(
    prompt="描述这张图片里有什么",
    image_path="/path/to/photo.jpg"
)

# 对比两张图片
understand_image(
    prompt="这两张截图有什么不同",
    image_paths=["/path/before.png", "/path/after.png"]
)
```

**支持格式：** JPEG、PNG、WebP、GIF、BMP

---

#### `understand_audio`

使用 MIMO 多模态模型分析音频文件。

**适用场景：**
- 语音识别和转录
- 音乐风格和情绪检测
- 音频内容分析
- 声音事件检测

**参数：**

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `prompt` | string | 是 | 分析任务（如"转录这段音频"） |
| `audio_path` | string | 否 | 单个本地音频文件路径 |
| `audio_url` | string | 否 | 单个远程音频文件 URL |
| `audio_paths` | string[] | 否 | 多个本地音频文件路径 |
| `audio_urls` | string[] | 否 | 多个远程音频文件 URL |
| `system_prompt` | string | 否 | 系统提示词 |
| `temperature` | float | 否 | 随机性（0-2），默认 0.2 |
| `max_tokens` | int | 否 | 最大返回长度，默认 12000 |

**使用示例：**

```python
# 语音转录
understand_audio(
    prompt="转录这段音频中的语音",
    audio_path="/path/to/recording.mp3"
)

# 音乐分析
understand_audio(
    prompt="这是什么风格的音乐？描述一下情绪和使用的乐器",
    audio_path="/path/to/music.mp3"
)

# 对比两段音频
understand_audio(
    prompt="这两段音频是同一个说话人吗？",
    audio_paths=["/path/sample1.wav", "/path/sample2.wav"]
)
```

**支持格式：** MP3、WAV、M4A、OGG、FLAC、AAC

---

#### `understand_video`

使用 MIMO 多模态模型分析视频文件。

**适用场景：**
- 视频内容描述
- 场景分析和摘要
- 动作和事件识别
- 物体追踪

**参数：**

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `prompt` | string | 是 | 分析任务（如"描述发生了什么"） |
| `video_path` | string | 否 | 本地视频文件路径 |
| `video_url` | string | 否 | 远程视频文件 URL |
| `system_prompt` | string | 否 | 系统提示词 |
| `temperature` | float | 否 | 随机性（0-2），默认 0.2 |
| `max_tokens` | int | 否 | 最大返回长度，默认 12000 |

**使用示例：**

```python
# 描述视频内容
understand_video(
    prompt="描述这个视频里发生了什么",
    video_path="/path/to/video.mp4"
)

# 分析特定方面
understand_video(
    prompt="列出视频中出现的所有物体以及它们出现的时间",
    video_path="/path/to/video.mp4"
)

# 分析 URL 视频
understand_video(
    prompt="总结这个视频的主要事件",
    video_url="https://example.com/video.mp4"
)
```

**支持格式：** MP4、MOV、AVI、MKV、WebM、FLV

---

### 可用资源

#### `mimo://config`

返回当前配置信息（API Key 已脱敏处理）。

---

### 架构

```
┌─────────────┐     ┌─────────────────────────────┐     ┌─────────────┐
│   AI 宿主   │────→│      MIMO 媒体识别 MCP       │────→│  MIMO API   │
│(Claude等)   │←────│          服务器              │←────│             │
└─────────────┘     └─────────────────────────────┘     └─────────────┘
                            │
            ┌───────────────┼───────────────┐
            │               │               │
    ┌───────▼──────┐ ┌──────▼─────┐ ┌──────▼──────┐
    │understand_image│ │understand_ │ │understand_  │
    │    （工具）    │ │  audio     │ │  video      │
    │               │ │  （工具）   │ │  （工具）   │
    └───────────────┘ └────────────┘ └─────────────┘
```

---

### 开发

#### 搭建开发环境

```bash
git clone https://github.com/yourusername/mimo-media-recognition-mcp.git
cd mimo-media-recognition-mcp
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -e ".[dev]"
```

#### 使用 MCP Inspector 调试

```bash
export MIMO_API_KEY="你的 API Key"
export MIMO_API_BASE="https://api.xiaomimimo.com/v1"
export MIMO_MODEL="mimo-v2-omni"

mcp dev src/mimo_media_recognition_mcp/server.py
```

---

### 许可证

MIT 许可证 - 详见 [LICENSE](LICENSE)。

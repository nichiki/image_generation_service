import asyncio
import os
import base64
import sys
import uuid
from datetime import datetime
from io import BytesIO
from typing import Any, Sequence

from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
from pydantic import AnyUrl
import mcp.server.stdio
from dotenv import load_dotenv
from google import genai
from google.genai import types as genai_types
from PIL import Image

# デバッグ用のログ出力
print("Starting image_generation_service...", file=sys.stderr)

# 環境変数の読み込み
load_dotenv()

# 一時保存用ディレクトリの作成
TEMP_DIR = os.path.join(os.getcwd(), "temp_images")
os.makedirs(TEMP_DIR, exist_ok=True)
print(f"Created temporary directory: {TEMP_DIR}", file=sys.stderr)

# APIキーの取得
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    print("GEMINI_API_KEY environment variable is required", file=sys.stderr)
    raise ValueError("GEMINI_API_KEY environment variable is required")

# Google Gemini APIクライアントの初期化
print("Initializing Google Gemini API client...", file=sys.stderr)
client = genai.Client(api_key=GEMINI_API_KEY)

server = Server("image_generation_service")


@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """
    画像生成ツールの一覧を提供します。
    """
    print("Listing tools...", file=sys.stderr)
    return [
        types.Tool(
            name="generate_image",
            description="Generate images from text prompts using Google Gemini",
            inputSchema={
                "type": "object",
                "properties": {
                    "prompt": {
                        "type": "string",
                        "description": "Text description of the image to generate"
                    },
                    "number_of_images": {
                        "type": "number",
                        "description": "Number of images to generate (1-4)",
                        "minimum": 1,
                        "maximum": 4
                    }
                },
                "required": ["prompt"]
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> Sequence[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    """
    画像生成ツールを実行します。
    参考: https://note.com/npaka/n/n8348d59b6ef3
    参考: https://github.com/AllAboutAI-YT/mcp-servers/blob/main/flux-server/src/index.ts
    """
    print(f"Calling tool: {name} with arguments: {arguments}", file=sys.stderr)
    
    if name != "generate_image":
        raise ValueError(f"Unknown tool: {name}")

    if not arguments:
        raise ValueError("Missing arguments")

    prompt = arguments.get("prompt")
    if not prompt:
        raise ValueError("Missing prompt")

    number_of_images = min(int(arguments.get("number_of_images", 1)), 4)

    try:
        print(f"Generating images with prompt: {prompt}", file=sys.stderr)
        
        # Google Gemini APIで画像生成
        response = client.models.generate_images(
            model='imagen-3.0-generate-002',
            prompt=prompt,
            config=genai_types.GenerateImagesConfig(
                number_of_images=number_of_images,
            )
        )

        results = []
        print(f"Processing generated images", file=sys.stderr)
        
        
        # 実際の生成画像も処理
        for i, generated_image in enumerate(response.generated_images):
            # 画像データを取得
            image_bytes = generated_image.image.image_bytes
            
            # 画像オブジェクトを作成
            image = Image.open(BytesIO(image_bytes))
            
            # 一意のファイル名を生成
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_id = uuid.uuid4().hex[:8]
            filename = f"image_{timestamp}_{unique_id}_{i}.png"
            filepath = os.path.join(TEMP_DIR, filename)
            
            # オリジナル画像をファイルとして保存
            image.save(filepath)
            print(f"Saved original image to: {filepath}", file=sys.stderr)
            
            # 画像をリサイズして圧縮
            max_width = 250
            width, height = image.size
            if width > max_width:
                ratio = max_width / width
                new_height = int(height * ratio)
                resized_image = image.resize((max_width, new_height), Image.LANCZOS)
            else:
                resized_image = image.copy()
            
            # WebP形式で圧縮
            buffered = BytesIO()
            resized_image.save(buffered, format="WEBP", quality=50)
            img_str = base64.b64encode(buffered.getvalue()).decode()

            results = [
                types.TextContent(
                    type="text",
                    text=f"Generated image:"
                ),
                types.ImageContent(
                    type="image",
                    data=img_str,
                    mimeType="image/webp"
                ),
                types.TextContent(
                    type="text",
                    text=f"Full quality image saved at: {filepath}"
                )
            ]
        
        return results
    
    except Exception as e:
        print(f"Error generating image: {str(e)}", file=sys.stderr)
        return [
            types.TextContent(
                type="text",
                text=f"Error generating image: {str(e)}"
            )
        ]

async def main():
    print("Starting main function...", file=sys.stderr)
    # Run the server using stdin/stdout streams
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        print("Server transport initialized", file=sys.stderr)
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="image_generation_service",
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

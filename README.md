# Image Generation Service MCP Server

Google Gemini APIを使用して画像生成機能を提供するMCPサーバー

## 機能

### ツール

このサーバーは以下のツールを提供します：

- `generate_image`: テキストプロンプトから画像を生成
  - 必須パラメータ: `prompt` (生成したい画像の説明テキスト)
  - オプションパラメータ: `number_of_images` (生成する画像の数、1〜4、デフォルト: 1)
- 生成された画像は`temp_images`ディレクトリに保存され、ファイルパスが返されます
- 圧縮版の画像（最大幅250px、WebP形式、品質50%）も生成され、Base64エンコードされて直接表示されます

## 設定

### 依存関係

このプロジェクトは新しいGoogle Gemini SDK (`google-genai`)を使用しています。

```bash
pip install -U -q "google-genai"
```

### 環境変数

`.env`ファイルに以下の環境変数を設定してください：

```
GEMINI_API_KEY=your_api_key_here
```

Google Gemini APIキーは[Google AI Studio](https://makersuite.google.com/app/apikey)から取得できます。

### 画像処理

- **オリジナル画像**: PNG形式で`temp_images`ディレクトリに保存されます
- **圧縮版画像**: 最大幅250pxにリサイズし、WebP形式（品質50%）で圧縮されます
- **表示方法**: 圧縮版はBase64エンコードされて直接表示され、オリジナルのファイルパスも提供されます

`temp_images`ディレクトリは自動的に作成されます。

## クイックスタート

### インストール

#### Claudeデスクトップ

1. 以下の場所にある設定ファイルを編集します：
   - macOS: `~/Library/Application\ Support/Claude/claude_desktop_config.json`
   - Windows: `%APPDATA%/Claude/claude_desktop_config.json`

2. 以下の設定を追加します：

```json
"mcpServers": {
  "image_generation_service": {
    "command": "uv",
    "args": [
      "--directory",
      "/Users/ichiki/Desktop/MCP/image_generation_service/",
      "run",
      "image-generation-service"
    ],
    "env": {
      "GEMINI_API_KEY": "your_gemini_api_key_here"
    }
  }
}
```

3. Claudeデスクトップを再起動します。

### 使用方法

Claudeデスクトップで以下のように質問できます：

- 「猫の画像を生成して」
- 「富士山の夕焼けの画像を4枚生成して」

生成された画像は圧縮版が直接表示され、オリジナル画像は`temp_images`ディレクトリに保存されます。Claudeはファイルシステム経由でオリジナル画像にもアクセスできます。

## 開発

### デバッグ

MCPサーバーはstdioを介して実行されるため、デバッグが難しい場合があります。最適なデバッグ体験のために、[MCP Inspector](https://github.com/modelcontextprotocol/inspector)の使用を強くお勧めします。

[`npm`](https://docs.npmjs.com/downloading-and-installing-node-js-and-npm)を使用して、以下のコマンドでMCP Inspectorを起動できます：

```bash
npx @modelcontextprotocol/inspector uv --directory /Users/ichiki/Desktop/MCP/image_generation_service run image-generation-service
```

起動すると、InspectorはブラウザでアクセスできるURLを表示し、デバッグを開始できます。

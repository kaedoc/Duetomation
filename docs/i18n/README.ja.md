# Duetomation (Duet2api) — プロジェクト概要

[English](README.en.md) | **日本語** | [한국어](README.ko.md) | [简体中文](README.zh-CN.md)

このページは概要であり、全文の翻訳ではありません。詳しいコマンドと現在の動作は、リンク先の主要ドキュメント（`README.md`、`API.md`、`OPERATIONS.md`）を参照してください。

Duetomation（Duet2api、韓国語別名：`듓동화`・`듓쫀쿠`・`듓2api`）は、macOS と Linux 向けに Claude Duet をローカルの OpenAI 互換 HTTP API、CLI、stdio MCP サーバーとして提供する、外部依存なしの Python ゲートウェイです。

## 主な内容

- **Duet2api ローカル HTTP ゲートウェイ (`python3 duet2api.py`)**: ループバック上の `http://127.0.0.1:8087/v1` で `/v1/models`、`/v1/chat/completions`、`/v1/responses` を提供し、モデル ID `duet2api` と `duetomation`、およびアカウント別の分離されたブラウザーアカウントプールに対応します。
- **コネクター・CLI・stdio MCP (`client.py`)**: 複数ワーカーのコネクター配信、ローカル stdio MCP 連携、権限制御付きワークスペースの読み取り・検索・編集・コマンド実行ツール（[WORKSPACE.md](../../WORKSPACE.md)）を備えています。

## はじめに

macOS または Linux 上の Python 3.10 以降（サーバー側の外部 Python パッケージ不要）と、ブラウザーモード用の Node.js 22 以降および Chrome / Chromium が必要です。対話型セットアップは `python3 duet2api.py`、自動化では `setup --url "https://claude.ai/duet/chan_YOUR_PRIVATE_CHANNEL"`、`login`、`allow-claude-plan`（ローカル端末での所有者承認）、`serve` を実行してください。ローカルの所有者認証キーは `~/.duetomation/owner.key` に保存されます。

## 対応範囲と制限

- macOS と Linux のみ対応しています（Windows は非対応です）。
- **所有者のみが参加する非公開 Duet チャンネル**が必要であり（共有チャンネルや未送信の下書きがある場合は送信しません）、共有 Claude プランの課金ゲートはローカル端末で `python3 -B duet2api.py allow-claude-plan` を明示承認するまでブロック状態で開始します。
- ブラウザーモードは専用の分離プロファイルを使用し（個人ブラウザーの Cookie は読み込まず）、リクエストは Claude Duet にのみ送信されます。
- 完了したテキスト応答を JSON または SSE で返します（リアルタイムのトークンストリーミングではありません）。ツール呼び出し、画像入力、トークン使用量、サーバー側 `previous_response_id` 連携は事前に拒否されます。

## よくある質問

### 標準の OpenAI SDK クライアントで動作しますか？

はい。`base_url="http://127.0.0.1:8087/v1"`、`~/.duetomation/owner.key` の API キー、モデル名 `duet2api` または `duetomation` を指定すれば利用できます。`openai` パッケージはクライアント側のみで使用します。

### なぜ実行前に `allow-claude-plan` が必要ですか？

共有サブスクリプションの利用ゲートは初期状態でブロックされています。ローカル端末で所有者本人が `python3 -B duet2api.py allow-claude-plan` を実行して明示的に承認した場合のみ有効になり、API リクエストやコネクターツールから変更することはできません。

## 関連ドキュメント

- [README](../../README.md)
- [API contract and client examples](../../API.md)
- [Operations (install, restart, recovery)](../../OPERATIONS.md)
- [Workspace tools and permission levels](../../WORKSPACE.md)
- [Third-party notices](../../THIRD_PARTY_NOTICES.md)
- [License](../../LICENSE)
- [Musemation · Muse2api (뮺동화)](https://github.com/remorser58/Musemation) — Meta Muse 接続プロジェクト
- [Dotomation (닷동화)](https://github.com/remorser58/dotomation) — Dots エージェント連携ツール
- [Gemination (제미네이션)](https://github.com/remorser58/gemination) — Gemini Web とローカル MCP コネクター

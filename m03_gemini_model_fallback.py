#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
m03 — Gemini モデルフォールバック列（無料枠 / 有料枠）

公式料金（2026年時点）の整理:
- 要約・照合（google_search なし）: gemini-3.5-flash-lite / gemini-3.1-flash-lite 等は
  無料枠で入出力トークン無料。
- 真実度・search_google（Google Search グラウンディング）: 無料枠で grounding が使えるのは
  gemini-2.5-flash と gemini-2.5-flash-lite のみ（合算 500 RPD）。
  Gemini 3.x は grounding は有料ティアのみ（無料では失敗しうる）。

環境変数:
  GEMINI_PAID_TIER=1 … 有料プロジェクト向け（真実度の先頭に 3.5-flash-lite を試す）
  GEMINI_SUMMARY_MODELS … 要約列の上書き（カンマ区切り）
  GEMINI_GROUNDING_MODELS … 検索グラウンディング列の上書き（カンマ区切り）
"""

from __future__ import annotations

import os

# 無料枠: 長文要約・JSON 照合（検索ツールなし）
FREE_TIER_SUMMARY_MODELS: tuple[str, ...] = (
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
)

# 無料枠: Google Search グラウンディング付き generateContent
FREE_TIER_GROUNDING_MODELS: tuple[str, ...] = (
    "gemini-2.5-flash-lite",
    "gemini-2.5-flash",
)

# 有料枠: 3.x も grounding クォータあり（月 5,000 検索リクエスト等・公式 pricing 参照）
PAID_TIER_GROUNDING_MODELS: tuple[str, ...] = (
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash-lite",
)


def _parse_csv_models(raw: str) -> tuple[str, ...]:
    parts = tuple(m.strip() for m in raw.split(",") if m.strip())
    return parts


def gemini_paid_tier_enabled() -> bool:
    raw = (os.getenv("GEMINI_PAID_TIER") or "").strip().lower()
    return raw in ("1", "true", "yes", "on")


def get_gemini_model_fallback_chain(
    *,
    for_summary: bool = False,
    for_grounding: bool = False,
) -> tuple[str, ...]:
    """
    モデル試行順を返す。
    - for_grounding=True … 真実度 / search_google / グラウンディングテスト用
    - for_summary=True … 要約・要約照合用（既定の要約列）
    - 両方 False … 要約列と同じ
    """
    if for_grounding:
        raw = (os.getenv("GEMINI_GROUNDING_MODELS") or "").strip()
        if raw:
            chain = _parse_csv_models(raw)
            if chain:
                return chain
        if gemini_paid_tier_enabled():
            return PAID_TIER_GROUNDING_MODELS
        return FREE_TIER_GROUNDING_MODELS

    raw = (os.getenv("GEMINI_SUMMARY_MODELS") or "").strip()
    if raw:
        chain = _parse_csv_models(raw)
        if chain:
            return chain
    return FREE_TIER_SUMMARY_MODELS
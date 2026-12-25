# -*- coding: utf-8 -*-
"""Regression tests for AkShare main index quote timeout handling."""

import sys
from types import SimpleNamespace

import pandas as pd

from data_provider.akshare_fetcher import (
    _AKSHARE_INDEX_SPOT_CALL_TIMEOUT,
    AkshareFetcher,
)


def _index_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "代码": ["sh000001"],
            "名称": ["上证指数"],
            "最新价": [3300.0],
            "昨收": [3000.0],
            "今开": [3010.0],
            "最高": [3310.0],
            "最低": [3000.0],
            "涨跌额": [300.0],
            "涨跌幅": [10.0],
            "成交量": [1000],
            "成交额": [2000],
        }
    )


def test_main_indices_call_uses_timeout_wrapper(monkeypatch) -> None:
    calls = []
    sina_index_api = object()

    def fake_call(func, *args, timeout=None, call_name="", **kwargs):
        calls.append((func, timeout, call_name))
        return _index_frame()

    monkeypatch.setitem(
        sys.modules,
        "akshare",
        SimpleNamespace(stock_zh_index_spot_sina=sina_index_api),
    )
    monkeypatch.setattr(
        "data_provider.akshare_fetcher._akshare_call_with_timeout",
        fake_call,
    )

    results = AkshareFetcher(sleep_min=0, sleep_max=0).get_main_indices()

    assert calls == [
        (
            sina_index_api,
            _AKSHARE_INDEX_SPOT_CALL_TIMEOUT,
            "ak.stock_zh_index_spot_sina",
        )
    ]
    assert [item["code"] for item in results] == ["sh000001"]


def test_main_indices_returns_none_when_call_times_out(monkeypatch) -> None:
    def hanging_call(func, *args, timeout=None, call_name="", **kwargs):
        raise TimeoutError(f"{call_name} 调用超过 {timeout:g}s，已放弃等待")

    monkeypatch.setitem(
        sys.modules,
        "akshare",
        SimpleNamespace(stock_zh_index_spot_sina=object()),
    )
    monkeypatch.setattr(
        "data_provider.akshare_fetcher._akshare_call_with_timeout",
        hanging_call,
    )

    assert AkshareFetcher(sleep_min=0, sleep_max=0).get_main_indices() is None

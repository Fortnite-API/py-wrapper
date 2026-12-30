"""
MIT License

Copyright (c) 2019-present Luc1412

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

from __future__ import annotations

import datetime
from unittest.mock import patch

import pytest
import requests

import fortnite_api as api

PAYLOAD: dict[str, object] = {
    "account": {"id": "abc", "name": "Player"},
    "timeWindow": {"type": "lifetime", "startTime": None, "endTime": None},
    "battleRoyale": {
        "summary": [
            {
                "family": "br",
                "overall": {"matchesPlayed": 5, "wins": 1, "calculated": {"deaths": 4, "kd": 1.5}},
                "inputs": [{"input": "gamepad", "kills": 0}],
            },
            {"family": "br_arena", "overall": {"matchesPlayed": 2}, "inputs": []},
        ],
        "entries": [
            {
                "family": "br",
                "playlist": "playlist_solo",
                "modifier": "m0",
                "input": "gamepad",
                "lastModified": "2026-12-10T00:00:00Z",
                "calculated": {"killsPerMatch": 0},
            }
        ],
    },
    "battlePass": [
        {
            "season": 41,
            "chapter": 7,
            "chapterSeason": 3,
            "isCurrent": False,
            "level": 20,
            "progress": 99,
            "rawValue": 2099,
        }
    ],
    "extra": True,
}


@pytest.mark.asyncio
@pytest.mark.parametrize("platform", [api.AccountType.EPIC, api.AccountType.PSN, api.AccountType.XBL])
async def test_beta_stats_name(platform: api.AccountType) -> None:
    async with api.Client(api_key="test", beta=True) as client:
        with patch.object(client.http, "request", return_value=PAYLOAD) as request:
            stats = await client.beta_fetch_br_stats_v3(name="Player", type=platform)

    route = request.call_args.args[0]
    assert route.method == "GET"
    assert route.url == "https://fortnite-api.com/beta/stats/br/v3"
    assert request.call_args.kwargs["params"] == {
        "name": "Player",
        "accountType": platform.value,
        "timeWindow": "lifetime",
        "includeCalculated": "true",
    }
    assert stats.to_dict() == PAYLOAD
    assert stats.user.name == "Player"
    assert stats.time_window.type is api.TimeWindow.LIFETIME
    assert stats.time_window.start_time is None
    br, arena = stats.battle_royale.summary
    assert br.overall.calculated and br.overall.calculated.deaths == 4
    assert br.overall.calculated.kd == 1.5
    assert br.inputs[0].kills == 0
    assert br.inputs[0].wins is None
    assert arena.family == "br_arena"
    assert arena.overall.matches_played == 2
    entry = stats.battle_royale.entries[0]
    assert entry.playlist == "playlist_solo"
    assert entry.last_modified == datetime.datetime(2026, 12, 10, tzinfo=datetime.UTC)
    assert entry.calculated and entry.calculated.kills_per_match == 0
    assert entry.calculated.deaths is None
    assert stats.battle_pass[0].chapter_season == 3
    assert stats.battle_pass[0].level == 20


@pytest.mark.parametrize("start,end", [(datetime.date(2026, 12, 10), "2026-12-12"), (0, 86400)])
def test_beta_stats_custom(start: datetime.date | int, end: str | int) -> None:
    data: dict[str, object] = {
        **PAYLOAD,
        "timeWindow": {"type": "custom", "startTime": "2026-12-10T00:00:00Z", "endTime": "2026-12-12T00:00:00Z"},
        "battleRoyale": {"summary": [{"family": "br", "overall": {"kills": 1}, "inputs": []}], "entries": []},
        "battlePass": [],
    }
    with (
        api.SyncClient(api_key="test", beta=True) as client,
        patch.object(client.http, "request", return_value=data) as request,
    ):
        stats = client.beta_fetch_br_stats_v3(
            account_id="abc",
            time_window=api.TimeWindow.CUSTOM,
            start_time=start,
            end_time=end,
            include_calculated=False,
        )
    assert request.call_args.args[0].url == "https://fortnite-api.com/beta/stats/br/v3/abc"
    assert request.call_args.kwargs["params"] == {
        "timeWindow": "custom",
        "startTime": str(start),
        "endTime": str(end),
        "includeCalculated": "false",
    }
    assert stats.time_window.end_time == datetime.datetime(2026, 12, 12, tzinfo=datetime.UTC)
    assert stats.battle_royale.summary[0].overall.calculated is None
    assert stats.battle_pass == []


def test_beta_stats_access() -> None:
    with api.SyncClient() as client, pytest.raises(api.BetaAccessNotEnabled):
        client.beta_fetch_br_stats_v3(name="Player")
    with api.SyncClient(beta=True) as client, pytest.raises(api.BetaUnknownException) as exc:
        client.beta_fetch_br_stats_v3(name="Player")
    assert isinstance(exc.value.original, api.MissingAPIKey)


def test_beta_stats_validation() -> None:
    with api.SyncClient(api_key="test", beta=True) as client, patch.object(client.http, "request") as request:
        with pytest.raises(api.BetaUnknownException, match="exactly one"):
            client.beta_fetch_br_stats_v3()
        with pytest.raises(api.BetaUnknownException, match="exactly one"):
            client.beta_fetch_br_stats_v3(name="Player", account_id="abc")
        with pytest.raises(api.BetaUnknownException, match="both"):
            client.beta_fetch_br_stats_v3(name="Player", time_window=api.TimeWindow.CUSTOM, start_time=0)
        with pytest.raises(api.BetaUnknownException, match="CUSTOM"):
            client.beta_fetch_br_stats_v3(name="Player", end_time=1)
        with pytest.raises(ValueError, match="Custom ranges"):
            client.fetch_br_stats(name="Player", time_window=api.TimeWindow.CUSTOM)
        request.assert_not_called()


def test_beta_stats_empty_season() -> None:
    error = api.NotFound("no stats for the requested time window", requests.Response(), {})
    with (
        api.SyncClient(api_key="test", beta=True) as client,
        patch.object(client.http, "request", side_effect=error) as request,
    ):
        with pytest.raises(api.BetaUnknownException) as exc:
            client.beta_fetch_br_stats_v3(name="Player", time_window=api.TimeWindow.SEASON)
    assert exc.value.original is error
    assert request.call_args.kwargs["params"]["timeWindow"] == "season"

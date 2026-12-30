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
from typing import Any

from .abc import ReconstructAble
from .account import Account
from .enums import TimeWindow
from .http import HTTPClientT
from .utils import parse_time

__all__ = (
    "BrPlayerStatsV3",
    "BrTimeWindowV3",
    "BrBattlePassV3",
    "BrBattleRoyaleV3",
    "BrSummaryV3",
    "BrStatsV3",
    "BrInputStatsV3",
    "BrPlaylistStatsV3",
    "BrCalculatedStatsV3",
)


class BrTimeWindowV3(ReconstructAble[dict[str, Any], HTTPClientT]):
    """The resolved time window, with UTC bounds and season when available."""

    def __init__(self, *, data: dict[str, Any], http: HTTPClientT) -> None:
        super().__init__(data=data, http=http)
        self.type: TimeWindow = TimeWindow(data["type"])
        self.season: int | None = data.get("season")
        self.start_time: datetime.datetime | None = parse_time(data["startTime"]) if data.get("startTime") else None
        self.end_time: datetime.datetime | None = parse_time(data["endTime"]) if data.get("endTime") else None


class BrBattlePassV3(ReconstructAble[dict[str, Any], HTTPClientT]):
    """Battle Pass level and progress for one season."""

    def __init__(self, *, data: dict[str, Any], http: HTTPClientT) -> None:
        super().__init__(data=data, http=http)
        self.season: int = data["season"]
        self.chapter: int | None = data.get("chapter")
        self.chapter_season: int | None = data.get("chapterSeason")
        self.is_current: bool = data["isCurrent"]
        self.level: int = data["level"]
        self.progress: int | None = data.get("progress")
        self.raw_value: int = data["rawValue"]


class BrCalculatedStatsV3(ReconstructAble[dict[str, Any], HTTPClientT]):
    """API-derived stats. Deaths are matches minus wins when both are reported."""

    def __init__(self, *, data: dict[str, Any], http: HTTPClientT) -> None:
        super().__init__(data=data, http=http)
        self.deaths: int | None = data.get("deaths")
        self.kd: float | None = data.get("kd")
        self.win_rate: float | None = data.get("winRate")
        self.kills_per_match: float | None = data.get("killsPerMatch")
        self.kills_per_minute: float | None = data.get("killsPerMinute")
        self.minutes_per_match: float | None = data.get("minutesPerMatch")
        self.players_outlived_per_match: float | None = data.get("playersOutlivedPerMatch")


class BrStatsV3(ReconstructAble[dict[str, Any], HTTPClientT]):
    """Battle Royale totals. Missing counters and excluded calculated stats are None."""

    def __init__(self, *, data: dict[str, Any], http: HTTPClientT) -> None:
        super().__init__(data=data, http=http)
        self.matches_played: int | None = data.get("matchesPlayed")
        self.wins: int | None = data.get("wins")
        self.kills: int | None = data.get("kills")
        self.minutes_played: int | None = data.get("minutesPlayed")
        self.players_outlived: int | None = data.get("playersOutlived")
        self.score: int | None = data.get("score")
        self.top3: int | None = data.get("top3")
        self.top5: int | None = data.get("top5")
        self.top6: int | None = data.get("top6")
        self.top10: int | None = data.get("top10")
        self.top12: int | None = data.get("top12")
        self.top25: int | None = data.get("top25")
        self.last_modified: datetime.datetime | None = (
            parse_time(data["lastModified"]) if data.get("lastModified") else None
        )
        calculated = data.get("calculated")
        self.calculated = BrCalculatedStatsV3(data=calculated, http=http) if calculated is not None else None


class BrInputStatsV3(BrStatsV3[HTTPClientT]):
    """Stats for a single input device."""

    def __init__(self, *, data: dict[str, Any], http: HTTPClientT) -> None:
        super().__init__(data=data, http=http)
        self.input: str = data["input"]


class BrPlaylistStatsV3(BrInputStatsV3[HTTPClientT]):
    """A playlist entry for a specific family, modifier and input device."""

    def __init__(self, *, data: dict[str, Any], http: HTTPClientT) -> None:
        super().__init__(data=data, http=http)
        self.family: str = data["family"]
        self.playlist: str = data["playlist"]
        self.modifier: str = data["modifier"]


class BrSummaryV3(ReconstructAble[dict[str, Any], HTTPClientT]):
    """Overall totals and input breakdowns for one family, such as br or br_arena."""

    def __init__(self, *, data: dict[str, Any], http: HTTPClientT) -> None:
        super().__init__(data=data, http=http)
        self.family: str = data["family"]
        self.overall = BrStatsV3(data=data["overall"], http=http)
        self.inputs = [BrInputStatsV3(data=item, http=http) for item in data["inputs"]]


class BrBattleRoyaleV3(ReconstructAble[dict[str, Any], HTTPClientT]):
    """Family summaries and individual playlist entries for Battle Royale, Arena and tournaments."""

    def __init__(self, *, data: dict[str, Any], http: HTTPClientT) -> None:
        super().__init__(data=data, http=http)
        self.summary = [BrSummaryV3(data=item, http=http) for item in data["summary"]]
        self.entries = [BrPlaylistStatsV3(data=item, http=http) for item in data["entries"]]
        self.last_modified: datetime.datetime | None = (
            parse_time(data["lastModified"]) if data.get("lastModified") else None
        )


class BrPlayerStatsV3(ReconstructAble[dict[str, Any], HTTPClientT]):
    """A player's Stats V3 beta response.

    Attributes
    ----------
    user: :class:`~fortnite_api.Account`
        The Epic account.
    time_window: :class:`~fortnite_api.BrTimeWindowV3`
        The requested period as resolved by the API.
    battle_royale: :class:`~fortnite_api.BrBattleRoyaleV3`
        Family summaries and playlist entries.
    battle_pass: List[:class:`~fortnite_api.BrBattlePassV3`]
        Battle Pass history by season.
    """

    def __init__(self, *, data: dict[str, Any], http: HTTPClientT) -> None:
        super().__init__(data=data, http=http)
        self.user = Account(data=data["account"], http=http)
        self.time_window = BrTimeWindowV3(data=data["timeWindow"], http=http)
        self.battle_royale = BrBattleRoyaleV3(data=data["battleRoyale"], http=http)
        self.battle_pass = [BrBattlePassV3(data=item, http=http) for item in data["battlePass"]]
        self.crucible: dict[str, object] = data.get("crucible", {})
        self.mash: dict[str, object] = data.get("mash", {})
        self.fish_collection: list[object] = data.get("fishCollection", [])
        self.unmapped: list[object] = data.get("unmapped", [])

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

from ..abc import ReconstructAble
from ..asset import Asset
from ..http import HTTPClientT
from ..utils import get_with_fallback, parse_time, simple_repr
from .common import Cosmetic, CosmeticImages, CosmeticRarityInfo, CosmeticSeriesInfo, CosmeticTypeInfo

__all__: tuple[str, ...] = (
    'CosmeticBrSet',
    'CosmeticBrIntroduction',
    'CosmeticBrVariant',
    'CosmeticBrVariantOption',
    'CosmeticBr',
)


@simple_repr
class CosmeticBrSet(ReconstructAble[dict[str, Any], HTTPClientT]):
    """
    .. attributetable:: fortnite_api.CosmeticBrSet

    Represents a set that a given cosmetic belongs to. This
    class inherits from :class:`fortnite_api.ReconstructAble`.

    .. container:: operations

        .. describe:: repr(x)

            Returns a representation of the account in the form of a string.

    Attributes
    ----------
    value: Optional[:class:`str`]
        The value of the set, also known as the name, if available.
    text: :class:`str`
        The display text of this set. In the form, ``"Part of the {{value}} set."``
    backend_value: :class:`str`
        The backend value of this set.
    """

    __slots__: tuple[str, ...] = ('value', 'text', 'backend_value')

    def __init__(self, *, data: dict[str, Any], http: HTTPClientT) -> None:
        super().__init__(data=data, http=http)

        self.value: str | None = data.get('value')
        self.text: str = data['text']
        self.backend_value: str = data['backendValue']


@simple_repr
class CosmeticBrIntroduction(ReconstructAble[dict[str, Any], HTTPClientT]):
    """
    .. attributetable:: fortnite_api.CosmeticBrIntroduction

    Holds some metadata about when a cosmetic was introduced. This
    class inherits from :class:`fortnite_api.ReconstructAble`.

    .. container:: operations

        .. describe:: repr(x)

            Returns a representation of the account in the form of a string.

    Attributes
    ----------
    chapter: :class:`int`
        The chapter the cosmetic was introduced in.
    season: :class:`str`
        The season the cosmetic was introduced in. Can be "OG" if the cosmetic was introduced before seasons.
    text: :class:`str`
        The display text of this introduction. In the form, ``"Introduced in Chapter {{chapter}}, Season {{season}}."``
    backend_value: :class:`int`
        The backend value of this introduction.
    """

    __slots__: tuple[str, ...] = ('chapter', 'season', 'text', 'backend_value')

    def __init__(self, *, data: dict[str, Any], http: HTTPClientT) -> None:
        super().__init__(data=data, http=http)
        self.chapter: int = int(data['chapter'])
        self.season: str = data['season']
        self.text: str = data['text']
        self.backend_value: int = data['backendValue']


@simple_repr
class CosmeticBrVariantOption(ReconstructAble[dict[str, Any], HTTPClientT]):
    """
    .. attributetable:: fortnite_api.CosmeticBrVariantOption

    Represents a variant option for a cosmetic. This class inherits
    from :class:`fortnite_api.ReconstructAble`.

    .. container:: operations

        .. describe:: repr(x)

            Returns a representation of the account in the form of a string.

    Attributes
    ----------
    tag: :class:`str`
        The tag of the variant option.
    name: Optional[:class:`str`]
        The option's name.
    unlock_requirements: Optional[:class:`str`]
        The unlock requirements of the variant option, if available.
    image: Optional[:class:`fortnite_api.Asset`]
        The image of the variant option, if available.
    """

    __slots__: tuple[str, ...] = ('tag', 'name', 'unlock_requirements', 'image')

    def __init__(self, *, data: dict[str, Any], http: HTTPClientT) -> None:
        super().__init__(data=data, http=http)

        self.tag: str = data['tag']
        self.name: str | None = data.get('name')
        self.unlock_requirements: str | None = data.get('unlockRequirements')
        image = data.get('image')
        self.image: Asset[HTTPClientT] | None = Asset(http=http, url=image) if image else None


@simple_repr
class CosmeticBrVariant(ReconstructAble[dict[str, Any], HTTPClientT]):
    """
    .. attributetable:: fortnite_api.CosmeticBrVariant

    Represents a variant for a cosmetic. This class
    inherits from :class:`fortnite_api.ReconstructAble`.

    .. container:: operations

        .. describe:: repr(x)

            Returns a representation of the account in the form of a string.

    Attributes
    ----------
    channel: :class:`str`
        The channel of the variant.
    type: Optional[:class:`str`]
        The type of the variant.
    options: List[:class:`fortnite_api.CosmeticBrVariantOption`]
        The options for the variant, if any.
    """

    __slots__: tuple[str, ...] = ('channel', 'type', 'options')

    def __init__(self, *, data: dict[str, Any], http: HTTPClientT) -> None:
        super().__init__(data=data, http=http)

        self.channel: str = data['channel']
        self.type: str | None = data.get('type')

        self.options: list[CosmeticBrVariantOption[HTTPClientT]] = [
            CosmeticBrVariantOption(data=option, http=http) for option in data['options']
        ]


@simple_repr
class CosmeticBr(Cosmetic[dict[str, Any], HTTPClientT]):
    """
    .. attributetable:: fortnite_api.CosmeticBr

    Represents a Battle Royale cosmetic.

    This class inherits from :class:`fortnite_api.Cosmetic`.

    .. container:: operations

        .. describe:: repr(x)

            Returns a representation of the account in the form of a string.

    Attributes
    ----------
    name: :class:`str`
        The name of the cosmetic.
    description: :class:`str`
        The description of the cosmetic.
    exclusive_description: Optional[:class:`str`]
        The exclusive description of the cosmetic, if available.
    unlock_requirements: Optional[:class:`str`]
        The unlock requirements of the cosmetic, if available.
    custom_exclusive_callout: Optional[:class:`str`]
        The custom exclusive callout of the cosmetic, if available.
    type: Optional[:class:`fortnite_api.CosmeticTypeInfo`]
        The type of the cosmetic.
    rarity: Optional[:class:`fortnite_api.CosmeticRarityInfo`]
        The cosmetic's rarity.
    series: Optional[:class:`fortnite_api.CosmeticSeriesInfo`]
        The series of the cosmetic, if any.
    set: Optional[:class:`fortnite_api.CosmeticBrSet`]
        The set that the cosmetic belongs to, if any.
    introduction: Optional[:class:`fortnite_api.CosmeticBrIntroduction`]
        Metadata about when the cosmetic was introduced, if available.
    images: Optional[:class:`fortnite_api.CosmeticImages`]
        The images of the cosmetic.
    variants: List[:class:`fortnite_api.CosmeticBrVariant`]
        The variants of the cosmetic, if any.
    built_in_emote_ids: List[:class:`str`]
        The built-in emote IDs of the cosmetic.
    search_tags: List[:class:`str`]
        The search tags of the cosmetic.
    gameplay_tags: List[:class:`str`]
        The gameplay tags of the cosmetic.

        .. opt-in:: INCLUDE_GAMEPLAY_TAGS
    meta_tags: List[:class:`str`]
        The meta tags of the cosmetic.
    showcase_video_id: Optional[:class:`str`]
        The showcase YouTube video ID of the cosmetic, if available.
    dynamic_pak_id: Optional[:class:`str`]
        The dynamic pak ID of the cosmetic, if available.
    item_preview_hero_path: Optional[:class:`str`]
        The item preview hero path of the cosmetic, if available.

        .. opt-in:: INCLUDE_PATHS
    display_asset_path: Optional[:class:`str`]
        The display asset path of the cosmetic, if available.

        .. opt-in:: INCLUDE_PATHS
    definition_path: Optional[:class:`str`]
        The definition path of the cosmetic, if available.

        .. opt-in:: INCLUDE_PATHS
    path: Optional[:class:`str`]
        The path of the cosmetic, if available.

        .. opt-in:: INCLUDE_PATHS
    shop_history: List[:class:`datetime.datetime`]
        The shop history of the cosmetic.

        .. opt-in:: INCLUDE_SHOP_HISTORY
    """

    __slots__: tuple[str, ...] = (
        'name',
        'description',
        'exclusive_description',
        'unlock_requirements',
        'custom_exclusive_callout',
        'type',
        'rarity',
        'series',
        'set',
        'introduction',
        'images',
        'variants',
        'built_in_emote_ids',
        'search_tags',
        'gameplay_tags',
        'meta_tags',
        'showcase_video_id',
        'dynamic_pak_id',
        'item_preview_hero_path',
        'display_asset_path',
        'definition_path',
        'path',
        'shop_history',
    )

    def __init__(
        self,
        *,
        data: dict[str, Any],
        http: HTTPClientT,
    ) -> None:
        super().__init__(http=http, data=data)

        self.name: str = data['name']
        self.description: str = data['description']
        self.exclusive_description: str | None = data.get('exclusiveDescription')
        self.unlock_requirements: str | None = data.get('unlockRequirements')
        self.custom_exclusive_callout: str | None = data.get('customExclusiveCallout')

        _type = data.get('type')
        self.type: CosmeticTypeInfo[HTTPClientT] | None = _type and CosmeticTypeInfo(data=_type, http=http)

        rarity = data.get('rarity')
        self.rarity: CosmeticRarityInfo[HTTPClientT] | None = rarity and CosmeticRarityInfo(data=rarity, http=http)

        series = data.get('series')
        self.series: CosmeticSeriesInfo[HTTPClientT] | None = series and CosmeticSeriesInfo(http=http, data=series)

        _set = data.get('set')
        self.set: CosmeticBrSet[HTTPClientT] | None = _set and CosmeticBrSet(data=_set, http=http)

        introduction = data.get('introduction')
        self.introduction: CosmeticBrIntroduction[HTTPClientT] | None = introduction and CosmeticBrIntroduction(
            data=introduction, http=http
        )

        images = data.get('images')
        self.images: CosmeticImages[HTTPClientT] | None = images and CosmeticImages(http=http, data=images)

        variants: list[dict[str, Any]] = get_with_fallback(data, 'variants', list)
        self.variants: list[CosmeticBrVariant[HTTPClientT]] = [
            CosmeticBrVariant(data=variant, http=http) for variant in variants
        ]

        built_in_emote_ids: list[str] = get_with_fallback(data, 'builtInEmoteId', list)
        self.built_in_emote_ids: list[str] = built_in_emote_ids

        self.search_tags: list[str] = get_with_fallback(data, 'searchTags', list)

        self.gameplay_tags: list[str] = get_with_fallback(data, 'gameplayTags', list)
        self.meta_tags: list[str] = get_with_fallback(data, 'metaTags', list)

        self.showcase_video_id: str | None = data.get('showcaseVideo')
        self.dynamic_pak_id: str | None = data.get('dynamicPakId')
        self.item_preview_hero_path: str | None = data.get('itemPreviewHeroPath')
        self.display_asset_path: str | None = data.get('displayAssetPath')
        self.definition_path: str | None = data.get('definitionPath')
        self.path: str | None = data.get('path')

        self.shop_history: list[datetime.datetime] = [
            parse_time(time) for time in get_with_fallback(data, 'shopHistory', list)
        ]

    @property
    def showcase_video_url(self) -> str | None:
        """Optional[:class:`str`]: The URL of the YouTube showcase video of the cosmetic, if any."""
        _id = self.showcase_video_id
        if not _id:
            return None

        return f"https://www.youtube.com/watch?v={_id}"

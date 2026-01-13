import itertools
import re
import secrets
from collections import defaultdict

import babel
import mmh3
from ruamel.yaml import CommentedMap


async def proxy_hash_name(proxy: dict | CommentedMap, comment: bool = False) -> dict | CommentedMap | None:
    name = proxy["name"]
    proxy_type = proxy["type"]
    proxy_server = proxy["server"]
    proxy_port = proxy["port"]

    fingerprint = None

    try:
        match proxy_type:
            case "ss" | "trojan":
                fingerprint = f"{proxy_type}://{proxy_server}:{proxy_port}"
            case "vmess" | "vless":
                fingerprint = f"{proxy_type}://{proxy['uuid']}@{proxy_server}:{proxy_port}"
            case "hysteria":
                fingerprint = f"{proxy_type}://{proxy['sni']}:{proxy['auth-str']}@{proxy_server}:{proxy_port}"
            case "hysteria2":
                fingerprint = f"{proxy_type}://{proxy['sni']}:{proxy['auth']}@{proxy_server}:{proxy_port}"
            case _:
                print(proxy_type)
    except Exception as e:
        print("Error:", str(e), "\n")

    if fingerprint:
        short_hash = mmh3.hash(fingerprint) & 0xFFFFFFFF
        fingerprint = f"{short_hash:08x}"
    else:
        return

    if comment and isinstance(proxy, CommentedMap):
        proxy.yaml_add_eol_comment(comment=name, key="name")

    if flag_emoji := re.findall(r"([🇦-🇿]{2})", f"{name}{proxy.get('country') or ''}"):
        proxy["name"] = f"{flag_emoji[0]} {fingerprint}"
        print(proxy["name"], "<-", name)
    else:
        proxy["name"] = f"{fingerprint}"
        print(proxy["name"], "<-", name)

    return proxy


def random_emoji() -> str:
    emojis = itertools.chain.from_iterable(
        [
            "🍓🌰🥝🌽🍄🌱🌲🌳🌴🌵🌷🌸🌹🌺🌻🌼🌾🌿🍀🍁🍂🍃🪴🪵🪷🪻💐",
            "🐍🐉🐋🐝🐞🐠🐡🦁🦀🦠🐌🐚🐛🐢🐳🐸🐼🐊🦋🦐🦆🦄🦊🦉🦅🦚🦢",
            "🏠🏡🏢🏣🏥🏦🏨🏩🏪🏫⛪🕌🕍🗼🎉🎊🎂🎁💫🎄🧨🎈🌟🍔🍟⛵🚢",
        ]
    )
    return secrets.choice(list(emojis))


class NameCounter:
    def __init__(self):
        self._counter = defaultdict(int)

    def count(self, name):
        self._counter[name] += 1
        return self._counter[name]

    def get(self, name):
        return self._counter[name]

    def all_counts(self):
        return dict(self._counter)


def code_to_chinese(code, lang="zh"):
    COUNTRY_CODE_MAP = {
        "CN": "中国",
        "HK": "香港",
        "US": "美国",
        "JP": "日本",
        "DE": "德国",
        "FR": "法国",
        "KR": "韩国",
        "RU": "俄罗斯",
        "SG": "新加坡",
    }
    try:
        code = code.upper()
        if country := COUNTRY_CODE_MAP.get(code):
            return country
        locale = babel.Locale.parse(lang)
        return locale.territories[code]
    except KeyError:
        return ""


def flag_emoji_to_code(flag: str) -> str:
    """
    将国旗 emoji 转换为 ISO 3166-1 alpha-2 国家代码（大写双字母）
    例如: '🇷🇺' -> 'RU', '🇨🇳' -> 'CN'
    """
    return "".join(chr(ord(c) - 0x1F1E6 + ord("A")) for c in flag)


def code_to_flag_emoji(code: str) -> str:
    """
    将 ISO 3166-1 alpha-2 国家代码（大写双字母）转换为 国旗 emoji
    例如: 'RU' -> '🇷🇺', 'CN' -> '🇨🇳'
    """
    return "".join(chr(ord(c) + 0x1F1E6 - ord("A")) for c in code.upper())


def format_proxy_name(name: str) -> str:
    flag = re.findall(r"([🇦-🇿]{2})", name)
    if flag:
        name = re.sub(r"([🇦-🇿]{2})", "", name).strip()
        code = flag_emoji_to_code(flag[0])
        chinese = code_to_chinese(code)
        if name.startswith(code):
            name = f"{flag[0]}{name}"
        else:
            name = f"{flag[0]}{code}{chinese} {name}"
    return name


EMOJI_THEMES = {
    "square": ["⬜", "🟩", "🟨", "🟧", "🟥", "⬛"],
    "circle": ["⚪", "🟢", "🟡", "🟠", "🔴", "⚫"],
}


def get_emoji(percentage_str: str, theme: str = "circle") -> str:
    config = EMOJI_THEMES.get(theme, EMOJI_THEMES["circle"])  # 默认圆形

    thresholds = [
        (10, config[0]),
        (30, config[1]),
        (50, config[2]),
        (70, config[3]),
        (90, config[4]),
    ]

    try:
        val = float(percentage_str.replace("%", ""))
        return next((emoji for limit, emoji in thresholds if val <= limit), config[5])
    except (ValueError, TypeError):
        return "❓"


def sort_proxies(proxies: list[str | dict]) -> list[str]:
    # 定义排序顺序（索引越小，优先级越高）
    SQUARE_ORDER = EMOJI_THEMES["square"]
    CIRCLE_ORDER = EMOJI_THEMES["circle"]

    SQUARE_PRIORITY = {e: i for i, e in enumerate(SQUARE_ORDER)}
    CIRCLE_PRIORITY = {e: i for i, e in enumerate(CIRCLE_ORDER)}

    def get_priority(proxy):
        if isinstance(proxy, dict):
            proxy = proxy.get("name")
        # 提取所有可能的 emoji（只取前两个）
        emojis = re.findall(r"[⬜🟩🟨🟧🟥⬛⚪🟢🟡🟠🔴⚫]", proxy)
        square_emoji = emojis[0] if len(emojis) > 0 else "⬛"
        circle_emoji = emojis[1] if len(emojis) > 1 else "⚫"

        square_prio = SQUARE_PRIORITY.get(square_emoji, len(SQUARE_ORDER))
        circle_prio = CIRCLE_PRIORITY.get(circle_emoji, len(CIRCLE_ORDER))

        return (square_prio, circle_prio)

    return sorted(proxies, key=get_priority)

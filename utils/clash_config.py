import re

from ruamel.yaml import CommentedMap

from utils.proxy_tools import sort_proxies


def clash_config(original_config: dict, proxies: dict | list | None = None) -> dict:
    new_proxies = []
    if isinstance(proxies, list):
        new_proxies = proxies
    elif isinstance(proxies, (dict, CommentedMap)):
        new_proxies = list(proxies.values())
    else:
        new_proxies = original_config["proxies"]

    new_proxies = list({d["name"]: d for d in new_proxies}.values())
    original_config["proxies"] = sort_proxies(new_proxies)

    new_groups = []
    if "proxy-groups" in original_config:
        for group in original_config["proxy-groups"]:
            if "proxies" in group:
                group_name = group["name"]
                if "🚀" in group_name:
                    group["proxies"] = ["♻️ 自动选择", "DIRECT"]
                    new_groups.append(group.copy())
                elif "♻️" in group_name:
                    group["proxies"] = sort_proxies(list(set(proxy["name"] for proxy in original_config["proxies"])))
                    new_groups.append(group.copy())
                elif re.findall(r"[🎯🛑🍃]", group_name):
                    new_groups.append(group.copy())
                elif "🐟" in group_name:  # 漏网之鱼
                    group["proxies"] = group["proxies"][:3]
                    new_groups.append(group.copy())
                else:
                    print("🧹 清理配置:", group_name)

    original_config["proxy-groups"] = new_groups

    original_config["rules"] = [rule for rule in original_config["rules"] if not re.findall(r"[📹🎥🌍📲🤖Ⓜ️🍎📢]", rule)]

    return original_config

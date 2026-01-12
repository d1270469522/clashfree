import re

from ruamel.yaml import CommentedMap


def clash_config(original_config: dict, proxies: dict | list | None = None) -> dict:
    if proxies is None:
        pass
    elif isinstance(proxies, list):
        original_config["proxies"] = proxies
    elif isinstance(proxies, (dict, CommentedMap)):
        original_config["proxies"] = list(proxies.values())
    else:
        pass

    new_groups = []
    if "proxy-groups" in original_config:
        for group in original_config["proxy-groups"]:
            if "proxies" in group:
                group_name = group["name"]
                if "🚀" in group_name:
                    group["proxies"] = ["♻️ 自动选择", "DIRECT"]
                    new_groups.append(group.copy())
                elif "♻️" in group_name:
                    group["proxies"] = list(set(proxy["name"] for proxy in original_config["proxies"]))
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

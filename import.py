import asyncio
import os
import re
import sys
from datetime import datetime

from core.clash_api import ClashController
from utils.config_loader import get_config_path, load_config, load_config_rt, sava_config_rt
from utils.proxy_tools import random_emoji, sort_proxies, proxy_hash_name

cfg = load_config("config.yaml") or {}
if profiles_name := cfg.get("profiles_name"):
    CLASH_CONFIG_PATH = get_config_path(profiles_name)
else:
    CLASH_CONFIG_PATH = cfg.get("yaml_path", r"YOUR_CLASH_CONFIG_PATH_HERE")
CLASH_API_URL = cfg.get("clash_api_url", "http://127.0.0.1:9097")
CLASH_API_SECRET = cfg.get("clash_api_secret", "123456")
CLASH_FREE = cfg.get("clash_free", "clash_free.yaml")
CLASH_BEST = cfg.get("clash_best", "clash_best.yaml")
OUTPUT_SUFFIX = cfg.get("output_suffix", "_checked")


async def main():
    base = os.path.basename(CLASH_CONFIG_PATH)
    filename, ext = os.path.splitext(base)
    output_filename = f"{filename}{OUTPUT_SUFFIX}{ext}"

    original_config = await load_config_rt("../clashfree/clash20260112.yml")

    new_proxies = {}
    for proxy in original_config["proxies"]:
        if new_proxy := await proxy_hash_name(proxy):
            new_proxies[new_proxy["name"]] = new_proxy

    free_nodes = await load_config_rt("../FreeNodes/nodes/all.yaml")
    for proxy in free_nodes["proxies"]:
        if new_proxy := await proxy_hash_name(proxy):
            new_proxies[new_proxy["name"]] = new_proxy

    best_nodes = await load_config_rt("../BestClash/proxies.yaml")
    for proxy in free_nodes["proxies"]:
        if new_proxy := await proxy_hash_name(proxy):
            new_proxies[new_proxy["name"]] = new_proxy

    original_config["proxies"] = list(new_proxies.values())

    # Update groups
    new_groups = []
    if "proxy-groups" in original_config:
        for group in original_config["proxy-groups"]:
            if "proxies" in group:
                group_name = group["name"]
                if "🚀" in group_name:
                    group["proxies"] = ["♻️ 自动选择", "DIRECT"]
                    new_groups.append(group.copy())
                elif "♻️" in group_name:
                    group["proxies"] = list(new_proxies.keys())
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

    sava_config_rt(original_config, CLASH_CONFIG_PATH)


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(main())

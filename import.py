import asyncio
import os
import re
import sys
from datetime import datetime

from core.clash_api import ClashController
from utils.config_loader import get_config_path, load_config_rt, save_config_rt, load_config
from utils.proxy_tools import random_emoji, sort_proxies, proxy_hash_name
from utils.clash_config import clash_config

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

    new_proxies = {}

    original_config = load_config_rt("profiles/clashfree.yaml")
    for proxy in original_config["proxies"]:
        if new_proxy := await proxy_hash_name(proxy):
            new_proxies[new_proxy["name"]] = new_proxy

    for profile in ["freenodes", "bestclash", "haodaili"]:
        node_path = f"profiles/{profile}.yaml"
        if os.path.exists(node_path):
            config = load_config_rt(f"profiles/{profile}.yaml")
            for proxy in config.get("proxies") or []:
                if new_proxy := await proxy_hash_name(proxy):
                    new_proxies[new_proxy["name"]] = new_proxy

    new_config = clash_config(original_config, new_proxies)

    save_config_rt(new_config, CLASH_CONFIG_PATH)


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(main())

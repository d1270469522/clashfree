import asyncio
import os
import re
import sys
from datetime import datetime

from core.clash_api import ClashController
from utils.config_loader import get_config_path, load_config, load_config_rt, save_config_rt
from utils.proxy_tools import random_emoji, sort_proxies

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

    original_config = load_config_rt(output_filename)

    clash_controller = ClashController(CLASH_API_URL, CLASH_API_SECRET)

    proxies = await clash_controller.get_proxies()
    valid_proxies = []
    best_proxies = []
    for k, v in proxies.items():
        if "♻️" in k and v["type"] == "URLTest":
            test_url = v["testUrl"]
            for name in v["all"]:
                if "❌" not in name:
                    delay = await clash_controller.get_proxies_delay(name, test_url)
                    if 0 < delay < 4000:
                        print(name, delay, "⏱️")
                        valid_proxies.append(name)
                        if delay < 1000:
                            best_proxies.append(name)

    # 保存好代理，默认追加
    #    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    #    best_clash = load_config_rt(CLASH_BEST)
    #    for proxy in original_config["proxies"]:
    #        if proxy["name"] in best_proxies:
    #            uuid = proxy["name"]
    #            new_proxy = proxy.copy()
    #            new_proxy["name"] = new_proxy["name"] + random_emoji()
    #            if uuid in best_clash:
    #                best_clash[uuid]["name"] = new_proxy["name"]
    #                best_clash[uuid].yaml_add_eol_comment(comment=f"Update {now_str}", key="name")
    #            else:
    #                best_clash[uuid] = new_proxy
    #                best_clash.yaml_add_eol_comment(comment=f"Create {now_str}", key=uuid)
    #                # best_clash.yaml_set_comment_before_after_key(key=uuid, before=f"Create {now_str}")
    #    save_config_rt(best_clash, CLASH_BEST)

    original_config["proxies"] = sort_proxies([x for x in original_config["proxies"] if x["name"] in valid_proxies])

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
                    group["proxies"] = sort_proxies(valid_proxies)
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

    save_config_rt(original_config, CLASH_FREE)


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(main())

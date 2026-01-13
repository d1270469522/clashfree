import asyncio
import os
import sys

from ruamel.yaml import CommentedMap

from core.clash_api import ClashController
from utils.clash_config import clash_config
from utils.config_loader import get_config_path, load_config, load_config_rt, save_config_rt
from utils.proxy_tools import NameCounter, proxy_hash_name, random_emoji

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

    original_config = load_config_rt(CLASH_CONFIG_PATH)

    clash_controller = ClashController(CLASH_API_URL, CLASH_API_SECRET)

    proxies = await clash_controller.get_proxies()
    valid_proxies = []
    for k, v in proxies.items():
        if "♻️" in k and v["type"] == "URLTest":
            test_url = v["testUrl"]
            for name in v["all"]:
                if "❌" not in name and "Timeout" not in name:
                    delay = await clash_controller.get_proxies_delay(name, test_url)
                    if 0 < delay < 3000:
                        print(name, delay, "⏱️")
                        valid_proxies.append(name)

    hao_daili = load_config_rt(CLASH_BEST)

    old_proxy = CommentedMap()
    if hao_daili and "proxies" in hao_daili:
        for proxy in hao_daili.get("proxies") or []:
            new_proxy = await proxy_hash_name(proxy.copy())
            hash_name = new_proxy["name"]
            old_proxy[hash_name] = proxy

    new_proxies = CommentedMap()
    for proxy in original_config["proxies"]:
        if proxy["name"] in valid_proxies:
            new_proxy = await proxy_hash_name(proxy.copy())
            hash_name = new_proxy["name"]
            if hash_name in old_proxy:
                proxy["name"] = old_proxy[hash_name]["name"] + random_emoji()
                old_proxy[hash_name] = proxy
            new_proxies[hash_name] = proxy

    hao_daili["proxies"] = list((new_proxies | old_proxy).values())

    save_config_rt(hao_daili, CLASH_BEST)
    # 保存好代理，默认追加
    # now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # hao_daili = load_config_rt("profiles/haodaili.yaml")
    # for proxy in original_config["proxies"]:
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

    name_counter = NameCounter()
    for _, proxy in new_proxies.items():
        name = str(proxy["name"]).split()
        name[1] = f"{name_counter.count(name[0]):02d}"
        proxy["name"] = f"{name[0]}-{name[1]}{''.join(name[2:])}"
    new_config = clash_config(original_config, new_proxies)

    save_config_rt(new_config, CLASH_FREE)


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(main())

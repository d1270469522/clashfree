import os
import platform

import yaml


def get_config_path(profiles_name):
    if platform.system() == "Darwin":
        home = os.path.expanduser("~")
        config_path = os.path.join(home, "Library/Application Support/io.github.clash-verge-rev.clash-verge-rev")
        cfg = load_config(os.path.join(config_path, "profiles.yaml"))
        for item in cfg["items"]:
            if item["name"] == profiles_name:
                return os.path.join(config_path, "profiles", item["file"])


def load_config(config_path="config.yaml"):
    """
    Load configuration from yaml file.
    If not found, returns None or specific default/error logic.
    """
    if not os.path.exists(config_path):
        return None

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except Exception as e:
        print(f"Error loading config file: {e}")
        return None


def save_config(config, output_path="checked.yaml"):
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            yaml.dump(
                config,
                f,
                allow_unicode=True,
                default_flow_style=False,
                sort_keys=False,
            )
        print(f"\nSuccess! Saved updated config to: {output_path}")
    except Exception as e:
        print(f"Error saving config: {e}")


def validate_config(config):
    """
    Validate essential config keys.
    """
    required = ["clash_api_url", "yaml_path"]
    missing = [k for k in required if k not in config or not config[k]]

    if missing:
        print(f"Missing required config fields: {', '.join(missing)}")
        return False

    if not os.path.exists(config["yaml_path"]):
        print(f"Config Error: Target YAML file not found at {config['yaml_path']}")
        return False

    return True


def load_config_rt(config_path="config.yaml"):
    """
    Load configuration from yaml file with roundtrip preservation of comments.
    If not found, returns None or specific default/error logic.
    """
    if not os.path.exists(config_path):
        return None

    try:
        from ruamel.yaml import YAML, CommentedMap

        yaml = YAML(typ="rt")
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.load(f) or CommentedMap()
    except Exception as e:
        print(f"Error loading config file: {e}")
        return CommentedMap()


def save_config_rt(config, output_path="config.yaml"):
    """
    Save configuration to yaml file with roundtrip preservation of comments.
    """
    try:
        from ruamel.yaml import YAML

        yaml = YAML(typ="rt")
        yaml.allow_unicode = True
        yaml.default_flow_style = False
        with open(output_path, "w", encoding="utf-8") as f:
            yaml.dump(
                config,
                f,
            )
        print(f"\nSuccess! Saved updated config to: {output_path}")
    except Exception as e:
        print(f"Error saving config: {e}")

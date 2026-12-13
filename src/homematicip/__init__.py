import configparser
import os
import platform
from collections import namedtuple


class HmipConfig(
    namedtuple(
        "HmipConfig", ["auth_token", "access_point", "log_level", "log_file", "raw_config"]
    )
):
    __slots__ = ()

    def __repr__(self):
        # raw_config holds the AUTH section too, so both stay out
        return (
            f"HmipConfig(access_point={self.access_point!r}, "
            f"log_level={self.log_level!r}, log_file={self.log_file!r})"
        )


def find_and_load_config_file() -> HmipConfig:
    for f in get_config_file_locations():
        try:
            return load_config_file(f)
        except FileNotFoundError:
            pass
    return None


def load_config_file(config_file: str) -> HmipConfig:
    """Loads the config ini file.
    :raises FileNotFoundError: when the config file does not exist."""
    expanded_config_file = os.path.expanduser(config_file)
    config = configparser.ConfigParser()
    with open(expanded_config_file) as fl:
        config.read_file(fl)
        logging_filename = config.get("LOGGING", "FileName", fallback="hmip.log")
        if logging_filename == "None":
            logging_filename = None

        _hmip_config = HmipConfig(
            config["AUTH"]["AuthToken"],
            config["AUTH"]["AccessPoint"],
            int(config.get("LOGGING", "Level", fallback=30)),
            logging_filename,
            config._sections,
        )
        return _hmip_config


def get_config_file_locations() -> []:
    search_locations = ["./config.ini"]

    os_name = platform.system()

    if os_name == "Windows":
        appdata = os.getenv("appdata")
        programdata = os.getenv("programdata")
        search_locations.append(
            os.path.join(appdata, "homematicip-rest-api\\config.ini")
        )
        search_locations.append(
            os.path.join(programdata, "homematicip-rest-api\\config.ini")
        )
    elif os_name == "Linux":
        search_locations.append("~/.homematicip-rest-api/config.ini")
        search_locations.append("/etc/homematicip-rest-api/config.ini")
    elif os_name == "Darwin":  # MAC
        # are these folders right?
        search_locations.append("~/Library/Preferences/homematicip-rest-api/config.ini")
        search_locations.append(
            "/Library/Application Support/homematicip-rest-api/config.ini"
        )
    return search_locations

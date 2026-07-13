import sys
import tomlkit

from pathlib import Path
from loguru import logger as log


CFG_PATH = Path(__file__).resolve().parent / "config.toml"
LOG_PATH = Path(__file__).resolve().parent / "app.log"


DEFAULT_CFG = """\
# CS2-Binder configuration file

[app]
name = "MyApp"

[logging]
debug = true
to_file = true
"""


class COLOR:
    # Color the console output.
    DARK =   "#404040"
    LIGHT =  "#afbfbf"
    BLUE =   "#3993d4"
    GREEN =  "#5a9325"
    ORANGE = "#b59412"
    RED =    "#d43e30"


def load_config():
    if not CFG_PATH.exists():
        log.warning("Config not found, creating default: {}", CFG_PATH)
        return restore_default_config()

    try:
        with open(CFG_PATH, "r", encoding="utf-8") as f:
            doc = tomlkit.load(f)
    except Exception as e:
        log.error("Config is corrupted ({}), restoring default", e)
        return restore_default_config()

    return ensure_defaults(doc)


def ensure_defaults(doc):
    # Fill in missing sections/keys without touching existing values.
    defaults = tomlkit.parse(DEFAULT_CFG)
    changed = False
    for section, keys in defaults.items():
        if section not in doc:
            doc[section] = keys
            changed = True
        else:
            for key, value in keys.items():
                if key not in doc[section]:
                    doc[section][key] = value
                    changed = True
    if changed:
        save_config(doc)
    return doc


def save_config(doc):
    # Save the document back to disk, preserving formatting.
    with open(CFG_PATH, "w", encoding="utf-8") as f:
        tomlkit.dump(doc, f)


def restore_default_config():
    # Overwrite the file with the default config and return it as a TOMLDocument.
    doc = tomlkit.parse(DEFAULT_CFG)
    save_config(doc)
    return doc


def init_logging(debug, to_file):
    # Initialize the logging module
    # redefine colors
    log.level("INFO",    color = "<fg %s>" % COLOR.LIGHT)
    log.level("DEBUG",   color = "<fg %s>" % COLOR.BLUE)
    log.level("SUCCESS", color = "<fg %s>" % COLOR.GREEN)
    log.level("WARNING", color = "<fg %s>" % COLOR.ORANGE)
    log.level("ERROR",   color = "<fg %s>" % COLOR.RED)
    # redefine handlers
    log.remove()
    gray_tag = "<fg " + COLOR.DARK + ">%s</fg " + COLOR.DARK + ">"
    filter_list = ("DEBUG", "INFO", "SUCCESS", "WARNING") if debug else ("SUCCESS", "WARNING")
    log_format = gray_tag % "{time:HH:mm:ss.SSS} [" + "<level>{level}</level>" + gray_tag % "] "
    log.add(sys.stderr,
            format = log_format + "{message}",
            filter = lambda record: record["level"].name in filter_list)
    log.add(sys.stderr,
            format = log_format + "\n{message}",
            level = "ERROR")
    if to_file: log.add(LOG_PATH, mode = "w", level = "DEBUG")
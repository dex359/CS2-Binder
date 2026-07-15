import sys
import tomlkit
from tomlkit.exceptions import ParseError
from pathlib import Path
from loguru import logger as log


CFG_PATH = Path(__file__).resolve().parent / "app.cfg"
LOG_PATH = Path(__file__).resolve().parent / "app.log"


DEFAULT_CFG = """\
# CS2-Binder configuration file

[app]
name = "CS2-Binder"
version = "1.0.0"

[logging]
debug = true
to_file = true
"""

cfg = tomlkit.parse(DEFAULT_CFG)


def load_config():
    if not CFG_PATH.exists():
        restore_default_config()
    else:
        try:
            with open(CFG_PATH, "r", encoding="utf-8") as f:
                cfg.clear()
                cfg.update(tomlkit.parse(f.read()))
                ensure_defaults()
        except ParseError, UnicodeDecodeError:
            restore_default_config()


def ensure_defaults():
    # Fill in missing sections/keys without touching existing values.
    defaults = tomlkit.parse(DEFAULT_CFG)
    changed = False
    for section, keys in defaults.items():
        if section not in cfg:
            cfg[section] = keys
            changed = True
        else:
            for key, value in keys.items():
                if key not in cfg[section]:
                    cfg[section][key] = value
                    changed = True
    if changed:
        save_config()


def save_config():
    # Save the document back to disk, preserving formatting.
    with open(CFG_PATH, "w", encoding="utf-8") as f:
        tomlkit.dump(cfg, f)


def restore_default_config():
    # Overwrite the file with the default config and return it as a TOMLDocument.
    cfg.clear()
    cfg.update(tomlkit.parse(DEFAULT_CFG))
    save_config()




class COLOR:
    # Color the console output.
    DARK =   "#404040"
    LIGHT =  "#afbfbf"
    BLUE =   "#3993d4"
    GREEN =  "#5a9325"
    ORANGE = "#b59412"
    RED =    "#d43e30"


def init_logging(sink = sys.stderr, debug = True, to_file = True):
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
    log.add(sink,
            format = log_format + "{message}",
            filter = lambda record: record["level"].name in filter_list,
            colorize = True)
    log.add(sink,
            format = log_format + "\n{message}",
            level = "ERROR",
            colorize = True)
    if to_file: log.add(LOG_PATH, mode = "w", level = "DEBUG")
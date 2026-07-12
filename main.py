import sys
from pathlib import Path

# Logging setup
from loguru import logger as log

# redefine colors
_log_grey = "<fg #404040>%s</fg #404040>"
log.level("INFO",    color = "<fg #afbfbf>")
log.level("DEBUG",   color = "<fg #3993d4>")
log.level("SUCCESS", color = "<fg #5a9325>")
log.level("WARNING", color = "<fg #b59412>")
log.level("ERROR",   color = "<fg #d43e30>")

# redefine handlers
log.remove()
log.add(sys.stderr,
        format = _log_grey % "{time:HH:mm:ss.SSS} [" +
                 "<level>{level}</level>" +
                 _log_grey % "] " +
                 "{message}",
        filter = lambda record: record["level"].name in ("DEBUG", "INFO", "SUCCESS", "WARNING"))
log.add(sys.stderr,
        format = _log_grey % "{time:HH:mm:ss.SSS} [" +
                 "<level>{level}</level>" +
                 _log_grey % "] " +
                 "\n{message}",
        level = "ERROR")
log.add(Path(__file__).resolve().with_suffix(".log"), mode="w", level="DEBUG")




log.trace("test")
log.info("test")
log.debug("test")
log.success("test")
log.warning("test")
log.error("test")
log.critical("test")

@log.catch
def test():
    1/0

test()

x = input("press any key to exit")



from setup import load_config, save_config, log, init_logging

cfg = load_config()
init_logging(cfg["logging"]["debug"], cfg["logging"]["to_file"])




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
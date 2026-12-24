from esphome.components.zephyr import (
    zephyr_add_prj_conf,
    zephyr_add_prj_conf_min,
    zephyr_data,
)
from esphome.components.zephyr.const import KEY_BOARD, KEY_OVERLAY
import esphome.config_validation as cv
from esphome.const import KEY_CORE, KEY_FRAMEWORK_VERSION
from esphome.core import CORE, coroutine_with_priority
from esphome.coroutine import CoroPriority

DEPENDENCIES = ["nrf52", "ota"]
CONFIG_SCHEMA = cv.Schema({})


@coroutine_with_priority(CoroPriority.WORKAROUNDS)
async def to_code(config):
    data = zephyr_data()
    framework_version = CORE.data[KEY_CORE][KEY_FRAMEWORK_VERSION]
    if data[KEY_BOARD] != "xiao_ble" or framework_version != cv.Version(2, 9, 2):
        raise cv.Invalid("xiao_thread_ota requires xiao_ble and SDK 2.9.2")

    overlays = data[KEY_OVERLAY]
    if "mcuboot" not in overlays:
        raise cv.Invalid("xiao_thread_ota requires the second-stage MCUboot overlay")

    zephyr_add_prj_conf_min("MCUMGR_TRANSPORT_UDP_STACK_SIZE", 1024)
    zephyr_add_prj_conf("THREAD_NAME", True)
    zephyr_add_prj_conf("SERIAL", False, image="mcuboot")
    for image in ("", "mcuboot"):
        overlays[image] = overlays[image].replace("/delete-node/ &reserved_partition_0;", "")

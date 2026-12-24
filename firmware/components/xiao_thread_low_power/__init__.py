import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components.openthread import OpenThreadComponent
from esphome.components.zephyr import zephyr_add_prj_conf
from esphome.const import CONF_ID

DEPENDENCIES = ["xiao_thread_ota", "openthread"]

CONF_OPENTHREAD_ID = "openthread_id"
XiaoThreadLowPower = cg.esphome_ns.namespace("xiao_thread_low_power").class_(
    "XiaoThreadLowPower", cg.Component
)

CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(XiaoThreadLowPower),
        cv.GenerateID(CONF_OPENTHREAD_ID): cv.use_id(OpenThreadComponent),
    }
).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    zephyr_add_prj_conf("PM_DEVICE", True)
    zephyr_add_prj_conf("MCUMGR_MGMT_NOTIFICATION_HOOKS", True)
    zephyr_add_prj_conf("MCUMGR_GRP_IMG_STATUS_HOOKS", True)
    thread = await cg.get_variable(config[CONF_OPENTHREAD_ID])
    var = cg.new_Pvariable(config[CONF_ID], thread)
    await cg.register_component(var, config)

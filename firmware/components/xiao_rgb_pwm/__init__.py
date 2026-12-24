from esphome.components.zephyr import zephyr_add_overlay
import esphome.config_validation as cv

DEPENDENCIES = ["nrf52"]
CONFIG_SCHEMA = cv.Schema({})


async def to_code(config):
    zephyr_add_overlay("""
&uart0 { status = "disabled"; };
&pinctrl {
    pwm0_default_custom {
        group1 {
            nordic,drive-mode = <NRF_DRIVE_H0S1>;
            nordic,invert;
        };
    };
};
""")

#include "xiao_thread_low_power.h"

#include <cerrno>
#include <openthread/link.h>
#include <openthread/thread.h>
#include <zephyr/device.h>
#include <zephyr/mgmt/mcumgr/mgmt/callbacks.h>
#include <zephyr/pm/device.h>

#include "esphome/core/log.h"

namespace esphome::xiao_thread_low_power {

static constexpr char TAG[] = "xiao_thread_low_power";
static constexpr char OTA_TIMEOUT[] = "ota_timeout";
static constexpr char OTA_START_RETRY[] = "ota_start_retry";
static constexpr uint32_t FAST_POLL_MS = 250;
static constexpr uint32_t OTA_INACTIVITY_MS = 60'000;
static const auto *const QSPI_FLASH = DEVICE_DT_GET(DT_NODELABEL(p25q16h));

void XiaoThreadLowPower::setup() {
  idle_poll_period_ms_ = thread_->get_poll_period();
  const int result = device_is_ready(QSPI_FLASH) ? pm_device_action_run(QSPI_FLASH, PM_DEVICE_ACTION_SUSPEND) : -ENODEV;
  if (result != 0 && result != -EALREADY)
    ESP_LOGW(TAG, "Could not suspend external QSPI flash: %d", result);

  static auto *const component = this;
  static mgmt_callback listener{
      .node = {},
      .callback = [](uint32_t, mgmt_cb_return, int32_t *, uint16_t *, bool *, void *, size_t) {
        component->defer("ota_progress", []() { component->note_ota_progress_(); });
        return MGMT_CB_OK;
      },
      .event_id = MGMT_EVT_OP_IMG_MGMT_DFU_STARTED | MGMT_EVT_OP_IMG_MGMT_DFU_CHUNK_WRITE_COMPLETE |
                  MGMT_EVT_OP_IMG_MGMT_DFU_PENDING,
  };
  mgmt_callback_register(&listener);
}

bool XiaoThreadLowPower::set_poll_period_(uint32_t interval_ms, bool require_child) {
  if (interval_ms == 0 || !thread_->is_lock_initialized())
    return false;
  auto lock = openthread::InstanceLock::try_acquire(100);
  if (!lock)
    return false;
  auto *instance = lock.get_instance();
  if (otThreadGetLinkMode(instance).mRxOnWhenIdle ||
      (require_child && otThreadGetDeviceRole(instance) != OT_DEVICE_ROLE_CHILD))
    return false;
  if (otLinkSetPollPeriod(instance, interval_ms) != OT_ERROR_NONE)
    return false;
  thread_->set_poll_period(interval_ms);
  return true;
}

void XiaoThreadLowPower::note_ota_progress_() {
  set_timeout(OTA_TIMEOUT, OTA_INACTIVITY_MS, [this]() { restore_idle_poll_(); });
  if (!fast_polling_)
    start_fast_poll_();
}

void XiaoThreadLowPower::start_fast_poll_() {
  cancel_timeout(OTA_START_RETRY);
  fast_polling_ = set_poll_period_(FAST_POLL_MS, true);
  if (!fast_polling_)
    set_timeout(OTA_START_RETRY, FAST_POLL_MS, [this]() { start_fast_poll_(); });
}

void XiaoThreadLowPower::restore_idle_poll_() {
  cancel_timeout(OTA_START_RETRY);
  if (!fast_polling_)
    return;
  if (set_poll_period_(idle_poll_period_ms_, false)) {
    fast_polling_ = false;
  } else {
    set_timeout(OTA_TIMEOUT, 1000, [this]() { restore_idle_poll_(); });
  }
}

}

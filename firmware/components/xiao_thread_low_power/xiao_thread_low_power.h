#pragma once

#include "esphome/components/openthread/openthread.h"
#include "esphome/core/component.h"

namespace esphome::xiao_thread_low_power {

class XiaoThreadLowPower final : public Component {
 public:
  explicit XiaoThreadLowPower(openthread::OpenThreadComponent *thread) : thread_(thread) {}

  float get_setup_priority() const override { return setup_priority::LATE; }
  void setup() override;

 protected:
  bool set_poll_period_(uint32_t interval_ms, bool require_child);
  void note_ota_progress_();
  void start_fast_poll_();
  void restore_idle_poll_();

  openthread::OpenThreadComponent *const thread_;
  uint32_t idle_poll_period_ms_{0};
  bool fast_polling_{false};
};

}

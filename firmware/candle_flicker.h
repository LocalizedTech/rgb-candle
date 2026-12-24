#pragma once

#include <cstdint>

namespace esphome::xiao_candle {

struct FlickerSettings {
  float depth_percent{40.0f};
  float speed_hz{8.0f};
  float dips_per_minute{20.0f};

  bool valid() const {
    return depth_percent >= 0.0f && depth_percent <= 100.0f && speed_hz >= 1.0f && speed_hz <= 20.0f &&
           dips_per_minute >= 0.0f && dips_per_minute <= 60.0f;
  }
};

class CandleFlicker {
 public:
  void reset(uint32_t now, FlickerSettings settings, uint32_t seed) {
    this->settings_ = settings;
    this->rng_ = seed == 0 ? 1 : seed;
    this->shimmer_start_ = this->dip_start_ = now;
    this->shimmer_ms_ = static_cast<uint32_t>(1000.0f / settings.speed_hz + 0.5f);
    this->from_ = 0.0f;
    this->to_ = this->shimmer_target_();
    this->dip_amp_ = 0.0f;
    this->dip_wait_ms_ = this->next_dip_wait_();
  }

  float sample(uint32_t now) {
    if (this->settings_.depth_percent == 0.0f)
      return 1.0f;

    uint32_t shimmer_age = now - this->shimmer_start_;
    if (shimmer_age >= this->shimmer_ms_) {
      this->from_ = this->to_;
      this->to_ = this->shimmer_target_();
      this->shimmer_start_ = now - shimmer_age % this->shimmer_ms_;
      shimmer_age %= this->shimmer_ms_;
    }
    const float shimmer = this->from_ + (this->to_ - this->from_) * ease_(shimmer_age, this->shimmer_ms_);

    uint32_t dip_age = now - this->dip_start_;
    if (this->dip_wait_ms_ != 0 && dip_age >= this->dip_wait_ms_) {
      this->dip_start_ = now;
      dip_age = 0;
      this->dip_amp_ = 0.5f + 0.5f * this->unit_();
      this->attack_ms_ = 55 + static_cast<uint32_t>(65.0f * this->unit_());
      this->recovery_ms_ = 155 + static_cast<uint32_t>(210.0f * this->unit_());
      this->dip_wait_ms_ = this->next_dip_wait_();
    }
    const float dip = dip_age < this->attack_ms_
                          ? this->dip_amp_ * ease_(dip_age, this->attack_ms_)
                          : this->dip_amp_ * (1.0f - ease_(dip_age - this->attack_ms_, this->recovery_ms_));
    const float reduction = shimmer + (1.0f - shimmer) * dip;
    return 1.0f - reduction * this->settings_.depth_percent / 100.0f;
  }

 private:
  static float ease_(uint32_t age, uint32_t duration) {
    if (age >= duration)
      return 1.0f;
    const float t = static_cast<float>(age) / duration;
    return t * t * (3.0f - 2.0f * t);
  }

  float unit_() {
    this->rng_ ^= this->rng_ << 13;
    this->rng_ ^= this->rng_ >> 17;
    this->rng_ ^= this->rng_ << 5;
    return (this->rng_ >> 8) * (1.0f / 16777216.0f);
  }

  float shimmer_target_() { return 0.35f * this->unit_(); }

  uint32_t next_dip_wait_() {
    if (this->settings_.dips_per_minute == 0.0f)
      return 0;
    const float mean_ms = 60000.0f / this->settings_.dips_per_minute;
    const float wait_ms = (0.5f + this->unit_()) * mean_ms;
    return wait_ms < 86400000.0f ? static_cast<uint32_t>(wait_ms) : 86400000U;
  }

  FlickerSettings settings_;
  uint32_t rng_{1};
  uint32_t shimmer_start_{0}, shimmer_ms_{125};
  uint32_t dip_start_{0}, dip_wait_ms_{0}, attack_ms_{1}, recovery_ms_{1};
  float from_{0}, to_{0}, dip_amp_{0};
};

}

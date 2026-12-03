#include <stdio.h>
#include <string.h>
#include "pico/stdlib.h"
#include "hardware/adc.h"
#include "hardware/clocks.h"
#include "hardware/pwm.h"

#define PWM_PIN 15
#define ADC_PIN 26
#define ADC_INPUT 0
#define COUNTER_HZ 1000000
#define MIN_FREQ_HZ 20
#define MAX_FREQ_HZ 100000
#define ADC_SAMPLES 16
#define LINE_LEN 64

static bool set_pwm(uint32_t freq_hz, uint32_t duty_pct) {
    if (freq_hz < MIN_FREQ_HZ || freq_hz > MAX_FREQ_HZ || duty_pct > 100) {
        return false;
    }
    uint slice = pwm_gpio_to_slice_num(PWM_PIN);

    uint32_t wrap = COUNTER_HZ / freq_hz - 1;

    pwm_set_clkdiv(slice, (float)clock_get_hz(clk_sys) / COUNTER_HZ);
    pwm_set_wrap(slice, (uint16_t)wrap);

    pwm_set_chan_level(slice, pwm_gpio_to_channel(PWM_PIN), (uint16_t)((wrap + 1) * duty_pct / 100));
    pwm_set_enabled(slice, true);
    return true;
}

static uint32_t read_adc_mv(void) {
    uint32_t sum = 0;
    for (int i = 0; i < ADC_SAMPLES; i++) {
        sum += adc_read();
    }
    return sum / ADC_SAMPLES * 3300 / 4095;
}

static void read_line(char *buf, size_t len) {
    size_t n = 0;
    while (true) {
        int c = getchar();
        if (c == '\r') {
            continue;
        }
        if (c == '\n') {
            break;
        }
        if (n < len - 1) {
            buf[n++] = (char)c;
        }
    }
    buf[n] = '\0';
}

int main(void) {
    stdio_init_all();

    adc_init();
    adc_gpio_init(ADC_PIN);
    adc_select_input(ADC_INPUT);

    gpio_set_function(PWM_PIN, GPIO_FUNC_PWM);

    char line[LINE_LEN];
    while (true) {
        read_line(line, sizeof line);
        unsigned freq, duty;

        if (strcmp(line, "ID?") == 0) {
            puts("HIL-PICO v1.0");
        } else if (strcmp(line, "ADC?") == 0) {
            printf("%lu\n", (unsigned long)read_adc_mv());
        } else if (strcmp(line, "PWM OFF") == 0) {
            pwm_set_chan_level(pwm_gpio_to_slice_num(PWM_PIN), pwm_gpio_to_channel(PWM_PIN), 0);
            puts("OK");
        } else if (sscanf(line, "PWM %u %u", &freq, &duty) == 2) {
            puts(set_pwm(freq, duty) ? "OK" : "ERR out of range");
        } else {
            puts("ERR unknown command");
        }
    }
}

#include <stdio.h>
#include <string.h>
#include "pico/stdlib.h"
#include "hardware/adc.h"
#include "hardware/clocks.h"
#include "hardware/pwm.h"

#define PWM_PIN 15  // pin where the PWM signal comes out
#define ADC_PIN 26  // pin that reads the voltage (ADC0)
#define ADC_INPUT 0
// the PWM counter counts at 1 MHz, so one step of the counter is 1 us
#define COUNTER_HZ 1000000
// under 20 Hz the wrap is too big for 16 bits, and over 100 kHz a period has too few steps
#define MIN_FREQ_HZ 20
#define MAX_FREQ_HZ 100000
#define ADC_SAMPLES 16  // the adc value is an average of 16 readings, so it is less noisy
#define LINE_LEN 64

// sets the PWM signal with the frequency and the duty cycle recieved from the python tests
static bool set_pwm(uint32_t freq_hz, uint32_t duty_pct) {
    if (freq_hz < MIN_FREQ_HZ || freq_hz > MAX_FREQ_HZ || duty_pct > 100) {
        return false;
    }
    uint slice = pwm_gpio_to_slice_num(PWM_PIN);

    // wrap is the value where the counter goes back to 0, so one period has wrap + 1 steps
    uint32_t wrap = COUNTER_HZ / freq_hz - 1;

    // the clock of the board (125 MHz on Pico, 150 MHz on Pico 2) is divided so the counter goes at exactly 1 MHz
    pwm_set_clkdiv(slice, (float)clock_get_hz(clk_sys) / COUNTER_HZ);
    pwm_set_wrap(slice, (uint16_t)wrap);

    // the pin stays high while the counter is under this level (for 50% its half of the period)
    pwm_set_chan_level(slice, pwm_gpio_to_channel(PWM_PIN), (uint16_t)((wrap + 1) * duty_pct / 100));
    pwm_set_enabled(slice, true);
    return true;
}

// reads the voltage on the ADC pin in mV
static uint32_t read_adc_mv(void) {
    uint32_t sum = 0;
    for (int i = 0; i < ADC_SAMPLES; i++) {
        sum += adc_read();
    }
    // the ADC has 12 bits (0..4095) for 0..3.3 V, so the value is converted to mV
    return sum / ADC_SAMPLES * 3300 / 4095;
}

// reads one comand from USB, untill enter (\n) is pressed
static void read_line(char *buf, size_t len) {
    size_t n = 0;
    while (true) {
        int c = getchar();
        if (c == '\r') {  // windows sends \r\n, so the \r is ignored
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

    // the board waits for comands and answers every one with a single line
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
        // sscanf returns 2 only if both numbers (frequency and duty) are found in the line
        } else if (sscanf(line, "PWM %u %u", &freq, &duty) == 2) {
            puts(set_pwm(freq, duty) ? "OK" : "ERR out of range");
        } else {
            puts("ERR unknown command");
        }
    }
}

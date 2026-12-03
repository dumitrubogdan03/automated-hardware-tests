cmake_minimum_required(VERSION 3.13)

include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)

project(hil_pico C CXX ASM)
set(CMAKE_C_STANDARD 11)
pico_sdk_init()

add_executable(hil_pico main.c)
target_link_libraries(hil_pico pico_stdlib hardware_pwm hardware_adc hardware_clocks)

pico_enable_stdio_usb(hil_pico 1)
pico_enable_stdio_uart(hil_pico 0)

pico_add_extra_outputs(hil_pico)

cmake_minimum_required(VERSION 3.16)
project(monitor C)
add_executable(monitor main.c)
target_compile_options(monitor PRIVATE -march=native)

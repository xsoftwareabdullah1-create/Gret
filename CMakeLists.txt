cmake_minimum_required(VERSION 3.16)
project(gret_vm LANGUAGES CXX)
add_executable(gret-vm runtime/vm.cpp)
target_compile_features(gret-vm PRIVATE cxx_std_17)

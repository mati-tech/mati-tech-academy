---
title: Compilers, CMake and your first program
module: 1
position: 2
minutes: 30
objectives:
  - Compile and run programs with g++ or clang++
  - Build a project with CMake
  - Use warnings and debug and release builds
skills: [cpp-fundamentals]
sources:
  - title: "CMake: Tutorial"
    url: https://cmake.org/cmake/help/latest/guide/tutorial/index.html
  - title: "GCC: Warning options"
    url: https://gcc.gnu.org/onlinedocs/gcc/Warning-Options.html
  - title: "cppreference: Compiler support for C++20 and C++23"
    url: https://en.cppreference.com/w/cpp/compiler_support
---

## Why this matters

Unlike Python, C++ needs a toolchain: a compiler, a linker and usually a build system. Real projects have many files, libraries and build configurations; **CMake** is the de-facto standard that IDEs, CI systems and package managers understand. Setting this up properly, with warnings on, catches many bugs before the program ever runs.

## Compilers

| Compiler | Platforms | Notes |
| --- | --- | --- |
| **GCC** (`g++`) | Linux, Windows (MinGW), macOS | Default on most Linux distributions |
| **Clang** (`clang++`) | All | Default on macOS (Xcode), excellent error messages and tools (clang-tidy, clang-format) |
| **MSVC** (`cl`) | Windows | Part of Visual Studio |

Install: Linux `sudo apt install build-essential cmake gdb`; macOS `xcode-select --install` and `brew install cmake`; Windows Visual Studio Community with "Desktop development with C++", or MSYS2/WSL.

## Compiling by hand

```cpp
#include <iostream>
#include <string>

int main() {
    std::string name = "Amir";
    int lessons = 18;
    std::cout << "Welcome, " << name << "! This course has " << lessons << " lessons.\n";
}
```

```text
Welcome, Amir! This course has 18 lessons.
```

```text
g++ -std=c++23 -Wall -Wextra -Wpedantic -g main.cpp -o welcome    # debug build with warnings
g++ -std=c++23 -O2 -DNDEBUG main.cpp -o welcome                    # optimised release build
./welcome
```

- `-std=c++23` (or `c++20`) selects the language standard.
- `-Wall -Wextra -Wpedantic` turn on useful warnings; add `-Werror` in CI to fail on warnings.
- `-g` includes debug information; `-O2` optimises.
- `main` returning without `return` returns 0 (only `main` is allowed to do that).

## A CMake project

```text
hello/
  CMakeLists.txt
  src/main.cpp
  src/greeting.cpp
  include/greeting.hpp
```

```text
cmake_minimum_required(VERSION 3.20)
project(Hello LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)         # helps editors and clang-tidy

add_executable(hello src/main.cpp src/greeting.cpp)
target_include_directories(hello PRIVATE include)
target_compile_options(hello PRIVATE -Wall -Wextra -Wpedantic)
```

Build out of the source tree:

```text
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug     # configure (Release for optimised builds)
cmake --build build                               # compile and link
./build/hello
```

Modern CMake is **target-based**: settings attach to targets (`target_include_directories`, `target_link_libraries`) rather than global variables.

## Libraries and packages

Link libraries with `target_link_libraries(hello PRIVATE fmt::fmt)` after finding them (`find_package`). Package managers such as **vcpkg** and **Conan** install third-party libraries; CMake's `FetchContent` downloads small dependencies (GoogleTest, lesson 5.3).

## Editors and tools

Visual Studio Code (C/C++ or clangd extensions, CMake Tools), CLion, Visual Studio, Qt Creator. Add **clang-format** (consistent style) and **clang-tidy** (static analysis) early.

## Reading compiler errors

Read the **first** error first: later ones are often consequences. The message shows file, line and column. Template errors can be long; look for "required from here" and your own file names.

## Common mistakes

- **No warnings enabled.**
- **Building in the source folder** instead of a separate `build/`.
- **Old-style global CMake settings** (`include_directories`, `CMAKE_CXX_FLAGS`) everywhere.
- **Forgetting to rebuild** after changing code.

## Try it

Create a CMake project with `main.cpp`, `math_utils.hpp` and `math_utils.cpp` providing `int square(int)`, build it in Debug and Release, and make the build fail on warnings.

Possible answer: declare `int square(int x);` in the header (with an include guard or `#pragma once`), define it in `math_utils.cpp`, include the header in `main.cpp`; CMakeLists with `add_executable(app src/main.cpp src/math_utils.cpp)`, `target_compile_options(app PRIVATE -Wall -Wextra -Wpedantic -Werror)`; `cmake -S . -B build-debug -DCMAKE_BUILD_TYPE=Debug` and `cmake -S . -B build-release -DCMAKE_BUILD_TYPE=Release`, then `cmake --build` each.

## Summary

- Use GCC, Clang or MSVC with a chosen standard and warnings enabled.
- Build real projects with target-based CMake in a separate build directory; Debug for development, Release for speed.
- Manage dependencies with vcpkg, Conan or FetchContent; add clang-format and clang-tidy early.

## Key terms

- **Compiler:** Translates source code into object code.
- **CMake:** A cross-platform build system generator.
- **Target:** An executable or library defined in CMake.
- **Debug / Release build:** Builds for debugging vs optimised performance.
- **Warning flags:** Options that make the compiler report suspicious code.

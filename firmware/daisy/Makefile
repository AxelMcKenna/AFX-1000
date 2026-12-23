# Requires libDaisy and Arm GNU Toolchain (GCC 12+ with C++20/PMR).
# Pinned versions and checksums are in dependencies.lock.json.
-include ../../.tools/firmware-env.mk
TARGET = rmx_seed
LIBDAISY_DIR ?= ../../.tools/libDaisy-8.1.0
SYSTEM_FILES_DIR = $(LIBDAISY_DIR)/core
APP_TYPE = BOOT_QSPI
CPP_SOURCES = main.cpp CardStorage.cpp ../../engine/src/core/CardSamples.cpp ../../engine/src/core/CardSettings.cpp ../../engine/src/core/Spiral.cpp ../../engine/src/core/CutAdd.cpp ../../engine/src/core/TransRoll.cpp ../../engine/src/core/GateDrive.cpp ../../engine/src/core/FactoryRelease.cpp ../../engine/src/core/Engine.cpp ../../engine/src/core/Isolator.cpp ../../engine/src/core/Scene.cpp ../../engine/src/core/ReverbDown.cpp ../../engine/src/core/ReverbUp.cpp ../../engine/src/core/drums/Kick.cpp ../../engine/src/core/drums/Snare.cpp ../../engine/src/core/drums/Clap.cpp ../../engine/src/core/drums/Hat.cpp
USE_FATFS = 1
C_INCLUDES = -I../../engine/include -I../../hardware/generated
CPP_STANDARD = -std=gnu++20
OPT = -O3
include $(SYSTEM_FILES_DIR)/Makefile
# The bounded SDRAM resource reports exhaustion via bad_alloc at startup.
# Keep this recursively expanded: CFLAGS contains $@ for each object's .d file.
# Eager expansion loses header dependencies and can mix incompatible class sizes.
# GCC's final option wins over the SDK's earlier -fno-* defaults.
CPPFLAGS += -fexceptions -frtti -funwind-tables
$(BUILD_DIR)/Spiral.o $(BUILD_DIR)/CutAdd.o $(BUILD_DIR)/TransRoll.o $(BUILD_DIR)/GateDrive.o $(BUILD_DIR)/FactoryRelease.o $(BUILD_DIR)/ReverbDown.o $(BUILD_DIR)/ReverbUp.o $(BUILD_DIR)/Kick.o $(BUILD_DIR)/Snare.o $(BUILD_DIR)/Clap.o $(BUILD_DIR)/Hat.o: CPPFLAGS += -ffp-contract=off

TARGET = rmx_full_engine
PROFILE ?= onboard
ifneq ($(filter c09 c15 c33 c43 c44 c49 c53,$(PROFILE)),)
TARGET = afx_1000c_$(PROFILE)
override BUILD_DIR := $(if $(BUILD_DIR),$(BUILD_DIR),build-$(PROFILE))
C_DEFS += -DAFX_C07=1 -DAFX_C08=1 -DAFX_C09=1
ifneq ($(filter c15 c33 c43 c44 c49 c53,$(PROFILE)),)
C_DEFS += -DAFX_C15=1
endif
ifneq ($(filter c33 c43 c44 c49 c53,$(PROFILE)),)
C_DEFS += -DAFX_C33=1
endif
ifeq ($(PROFILE),c43)
C_DEFS += -DAFX_C43=1
else ifneq ($(filter c44 c49 c53,$(PROFILE)),)
C_DEFS += -DAFX_C44=1
ifneq ($(filter c49 c53,$(PROFILE)),)
C_DEFS += -DAFX_C49=1
endif
endif
else ifeq ($(PROFILE),c08)
TARGET = afx_1000c_c08
override BUILD_DIR := $(if $(BUILD_DIR),$(BUILD_DIR),build-c08)
C_DEFS += -DAFX_C07=1 -DAFX_C08=1
else ifeq ($(PROFILE),c07)
TARGET = afx_1000c_c07
override BUILD_DIR := $(if $(BUILD_DIR),$(BUILD_DIR),build-c07)
C_DEFS += -DAFX_C07=1
else ifeq ($(PROFILE),external)
TARGET = rmx_full_engine_external
override BUILD_DIR := $(if $(BUILD_DIR),$(BUILD_DIR),build-external)
C_DEFS += -DRMX_EXTERNAL_CONVERTER=1
CPP_SOURCES_EXTRA = ../ExternalAudio.cpp
else ifneq ($(PROFILE),onboard)
$(error PROFILE must be onboard, c07, c08, c09, c15, c33, c43, c44, c49, c53 or external)
endif
LIBDAISY_DIR ?= ../../../build-hardware/libDaisy
SYSTEM_FILES_DIR = $(LIBDAISY_DIR)/core
APP_TYPE = BOOT_SRAM
CPP_STANDARD = -std=gnu++20
OPT = -O3
DSP_UNITS = Spiral CutAdd TransRoll GateDrive FactoryRelease Engine Scene Isolator CardSamples CardSettings ReverbDown ReverbUp drums/Kick drums/Snare drums/Clap drums/Hat
CPP_SOURCES = main.cpp Memory.cpp BootStorage.cpp KernelTransport.cpp ../BootCard.cpp $(addprefix ../../../src/core/,$(addsuffix .cpp,$(DSP_UNITS))) $(CPP_SOURCES_EXTRA)
C_DEFS += -DRMX_EMBEDDED_COMPRESSED_KERNELS=1
C_INCLUDES = -Iinclude -I../../../include -I..
C_SOURCES += $(LIBDAISY_DIR)/Middlewares/Third_Party/FatFs/src/option/ccsbcs.c
ifneq ($(filter c09 c15 c33 c43 c44 c49 c53,$(PROFILE)),)
C09_DIR := ../../models/afx-1000c/c09/firmware
LDSCRIPT := $(BUILD_DIR)/c09.lds
ifeq ($(PROFILE),c53)
# nano.specs redirects -lstdc++ to a build without C++ unwind information.
# Select the target multilib archive explicitly, retaining newlib-nano for C.
LIBS += -l:libstdc++.a
CPP_SOURCES += ../../models/afx-1000c/c53/firmware/Runtime.cpp
endif
CPP_SOURCES += ../../../src/core/NoiseModulator.cpp
endif
include $(LIBDAISY_DIR)/core/Makefile
ifneq ($(filter c09 c15 c33 c43 c44 c49 c53,$(PROFILE)),)
$(LDSCRIPT): $(LIBDAISY_DIR)/core/STM32H750IB_sram.lds $(C09_DIR)/image.py | $(BUILD_DIR)
	python3 $(C09_DIR)/image.py $(if $(filter c53,$(PROFILE)),script-c53,script) $< $@
$(BUILD_DIR)/$(TARGET).elf: $(LDSCRIPT)
$(BUILD_DIR)/$(TARGET).bin: $(BUILD_DIR)/$(TARGET).elf $(C09_DIR)/image.py
	python3 $(C09_DIR)/image.py pack $< $@
$(BUILD_DIR)/NoiseModulator.o: CPPFLAGS += -ffp-contract=off
endif
CPPFLAGS += -fexceptions -frtti -funwind-tables
$(BUILD_DIR)/startup_stm32h750xx.o: CFLAGS += -mgeneral-regs-only
LDFLAGS += -T../StorageMemory.ld
$(BUILD_DIR)/$(TARGET).elf: ../StorageMemory.ld Makefile

$(BUILD_DIR)/Spiral.o $(BUILD_DIR)/CutAdd.o $(BUILD_DIR)/TransRoll.o $(BUILD_DIR)/GateDrive.o $(BUILD_DIR)/FactoryRelease.o $(BUILD_DIR)/ReverbDown.o $(BUILD_DIR)/ReverbUp.o $(BUILD_DIR)/Kick.o $(BUILD_DIR)/Snare.o $(BUILD_DIR)/Clap.o $(BUILD_DIR)/Hat.o: CPPFLAGS += -ffp-contract=off

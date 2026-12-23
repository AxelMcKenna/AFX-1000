# Reads the engine's own source list, so a new engine file needs no change here.
# Set ENGINE_CORE to engine/src/core before including this.
ENGINE_LIST = $(ENGINE_CORE)/sources.txt
ifeq ($(wildcard $(ENGINE_LIST)),)
$(error $(ENGINE_LIST) is missing. Run: git submodule update --init --depth 1)
endif
ENGINE_EXACT := $(shell sed -n 's/^exact //p' $(ENGINE_LIST))
ENGINE_SOURCES := $(addprefix $(ENGINE_CORE)/,$(ENGINE_EXACT) $(shell sed -n 's/^core //p' $(ENGINE_LIST)))
# Recursive: BUILD_DIR is only known once the SDK Makefile has been read.
ENGINE_EXACT_OBJECTS = $(addprefix $(BUILD_DIR)/,$(notdir $(ENGINE_EXACT:.cpp=.o)))

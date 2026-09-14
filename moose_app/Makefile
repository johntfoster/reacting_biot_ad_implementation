MOOSE_DIR ?= $(CURDIR)/../.agent-runtime/moose
FRAMEWORK_DIR := $(MOOSE_DIR)/framework

include $(FRAMEWORK_DIR)/build.mk
include $(FRAMEWORK_DIR)/moose.mk

ALL_MODULES := no
SOLID_MECHANICS := yes

include $(MOOSE_DIR)/modules/modules.mk

APPLICATION_DIR := $(CURDIR)
APPLICATION_NAME := reacting_biot_ad
BUILD_EXEC := yes
GEN_REVISION := no

include $(FRAMEWORK_DIR)/app.mk

# Preserve the executable name used by inherited regression scripts. The
# reacting application and every tracked source file are owned here.
$(APPLICATION_DIR)/nonlinear_biot_ad-opt: $(app_EXEC)
	ln -sfn $(APPLICATION_NAME)-$(METHOD) $@

.PHONY: app_alias
app_alias: $(APPLICATION_DIR)/nonlinear_biot_ad-opt

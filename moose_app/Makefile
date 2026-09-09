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

# Executable-name alias consumed by the master-synchronized Mandel verification
# driver (APP_CANDIDATES in validation/scripts/check_mandel_implicit_biot.py).
# The shared driver cannot be renamed locally without diverging the
# synchronization manifest, so the renamed build exposes the legacy name as a
# symlink until the authoritative repository adopts the reacting app name.
$(APPLICATION_DIR)/nonlinear_biot_ad-opt: $(app_EXEC)
	ln -sfn $(APPLICATION_NAME)-$(METHOD) $@

.PHONY: app_alias
app_alias: $(APPLICATION_DIR)/nonlinear_biot_ad-opt

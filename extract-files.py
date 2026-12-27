#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ims_fixup import remove_ims_overlay

from extract_utils.fixups_blob import blob_fixup
from extract_utils.fixups_lib import lib_fixups
from extract_utils.main import ExtractUtils, ExtractUtilsModule


def lib_fixup_system_ext_suffix(lib, partition):
    return f'{lib}_system_ext' if partition == 'system_ext' else None


module = ExtractUtilsModule(
    'sm8550-common',
    'meizu',
    lib_fixups={
        **lib_fixups,
        (
            'vendor.qti.diaghal@1.0',
            'vendor.qti.imsrtpservice@3.0',
            'vendor.qti.imsrtpservice@3.1',
        ): lib_fixup_system_ext_suffix,
    },
    namespace_imports=[
        'device/meizu/sm8550-common',
        'hardware/qcom-caf/bootctrl',
        'hardware/qcom-caf/sm8550',
        'hardware/qcom-caf/thermal',
        'hardware/qcom-caf/wlan/qcwcn',
        'hardware/qcom-caf/wlan',
        'vendor/qcom/opensource/commonsys/display',
        'vendor/qcom/opensource/commonsys-intf/display',
        'vendor/qcom/opensource/dataservices',
    ],
    blob_fixups={
        # The audio service is 64-bit, including the legacy effects fallback.
        'vendor/etc/audio/sku_kalama/audio_effects.conf':
            blob_fixup().regex_replace('/vendor/lib/soundfx/', '/vendor/lib64/soundfx/'),
        'system_ext/priv-app/ims/ims.apk': blob_fixup().call(remove_ims_overlay),
        # Audio/modem bridge has the same QSSI self-overlay gate.
        'system_ext/app/QtiTelephonyService/QtiTelephonyService.apk':
            blob_fixup().call(remove_ims_overlay),
        # Qualcomm's Android 13 display/power consumers embed the old
        # XMLDocument layout; current TinyXML2 corrupts those objects.
        (
            'vendor/bin/poweropt-service',
            'vendor/lib64/libaodoptfeature.so',
            'vendor/lib64/libpowercore.so',
            'vendor/lib64/libpsmoptfeature.so',
            'vendor/lib64/libstandbyfeature.so',
            'vendor/lib64/libvideooptfeature.so',
        ): blob_fixup().replace_needed('libtinyxml2.so', 'libtinyxml2-v34.so'),
        (
            'vendor/bin/hw/android.hardware.security.keymint-service-qti',
            'vendor/bin/hw/android.hardware.security.keymint-service-spu-qti',
            'vendor/lib64/libqtikeymint.so',
            'vendor/lib64/libspukeymint.so',
        ): blob_fixup().add_needed('android.hardware.security.rkp-V2-ndk.so'),
        'vendor/lib64/libqcodec2_core.so': blob_fixup().add_needed('libcodec2_sm8550.so'),
        'vendor/lib64/vendor.libdpmframework.so': blob_fixup().replace_needed(
            'libhidlbase.so', 'libhidlbase-v32.so',
        ),
        'vendor/bin/slim_daemon': blob_fixup().add_needed('libemutls_sm8550.so'),
        # Proprietary HIDL interface has no source metadata for init's checker.
        'vendor/etc/init/vendor.qti.hardware.wifi.wifilearner@1.0-service.rc': blob_fixup()
        .regex_replace(r'(?m)^[ \t]*interface .*\n', '')
        .regex_replace(r'(?m)^[ \t]*disabled\n', ''),
        # Drop factory init import for the removed factory test stack.
        'vendor/etc/init/hw/init.qcom.rc': blob_fixup().regex_replace(
            r'(?m)^import /vendor/etc/init/hw/init\.qcom\.factory\.rc\n', '',
        ),
    },
)

if __name__ == '__main__':
    ExtractUtils.device(module).run()

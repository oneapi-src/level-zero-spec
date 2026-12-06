
:orphan:

.. _ZES_extension_device_ras_cper_on_query:

=====================================
 Device RAS CPER On Query Extension
=====================================

.. rst-class:: ext-version

*Introduced in Level Zero version 1.22*

API
----

* Functions

    * :ref:`zesDeviceRasGetCperOnQueryExt`
    * :ref:`zesDeviceRasSetCperOnQueryExt`

* Enumerations

    * :ref:`zes-device-ras-cper-on-query-ext-version-t`

* Macros

    * ZES_DEVICE_RAS_CPER_ON_QUERY_EXT_NAME

Device RAS CPER On Query Overview
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The Device RAS CPER On Query extension enables or disables the generation of a UEFI
Common Platform Error Record (CPER) when a RAS error counter of the device is queried.

The setting is shared by all processes using the device and persists after the process that
set it exits. While enabled, RAS error counter queries from any process generate CPER log records.

When CPER generation on a counter query is enabled, the generated records can be read from
the info log with :ref:`zesInfoLogInstanceReadWithMetadataExt` or
:ref:`zesInfoLogInstancePeekWithMetadataExt`\, as described in the
:ref:`Info Logs extension <ZES_extension_info_logs>`. If
:ref:`ZES_EVENT_TYPE_FLAG_INFO_LOG_CPER_DATA_AVAILABLE_EXT <zes-event-type-flags-t>` is registered with
:ref:`zesDriverEventRegisterExt`\, an event is also generated when a record is available.

Enabling CPER Log Generation on a Counter Query
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. parsed-literal::

    :ref:`ze-bool-t` enabled = false;
    :ref:`zesDeviceRasGetCperOnQueryExt`\(hDevice, &enabled);

    if (!enabled) {
        :ref:`zesDeviceRasSetCperOnQueryExt`\(hDevice, true);
    }

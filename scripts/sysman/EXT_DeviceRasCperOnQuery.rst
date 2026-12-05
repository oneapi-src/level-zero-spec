<%
import re
from templates import helper as th
%><%
    OneApi=tags['$OneApi']
    x=tags['$x']
    X=x.upper()
    s=tags['$s']
    S=s.upper()
%>
:orphan:

.. _ZES_extension_device_ras_cper_on_query:

=====================================
 Device RAS CPER On Query Extension
=====================================

API
----

* Functions

    * ${s}DeviceRasGetCperOnQueryExt
    * ${s}DeviceRasSetCperOnQueryExt

* Enumerations

    * ${s}_device_ras_cper_on_query_ext_version_t

* Macros

    * ${S}_DEVICE_RAS_CPER_ON_QUERY_EXT_NAME

Device RAS CPER On Query Overview
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The Device RAS CPER On Query extension enables or disables the generation of a UEFI
Common Platform Error Record (CPER) when a RAS error counter of the device is queried.

The setting is shared by all processes using the device and persists after the process that
set it exits. While enabled, RAS error counter queries from any process generate CPER log records.

When CPER generation on a counter query is enabled, the generated records can be read from
the info log with ${s}InfoLogInstanceReadWithMetadataExt or
${s}InfoLogInstancePeekWithMetadataExt, as described in the
:ref:`Info Logs extension <ZES_extension_info_logs>`. If
${S}_EVENT_TYPE_FLAG_INFO_LOG_CPER_DATA_AVAILABLE_EXT is registered with
${s}DriverEventRegisterExt, an event is also generated when a record is available.

Enabling CPER Log Generation on a Counter Query
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. parsed-literal::

    ${x}_bool_t enabled = false;
    ${s}DeviceRasGetCperOnQueryExt(hDevice, &enabled);

    if (!enabled) {
        ${s}DeviceRasSetCperOnQueryExt(hDevice, true);
    }

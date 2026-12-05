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

.. _ZES_extension_device_state:

============================
 Device State Extension
============================

API
----

* Enumerations
    * ${s}_device_ext_state_version_t
    * ${s}_device_state_ext_flags_t
    * ${s}_device_power_event_reason_ext_flags_t

* Structures

    * ${s}_device_ext_state_t
    * ${s}_device_power_event_reason_ext_t

* Functions

    * ${s}DeviceGetPowerEventReasonExt


Device State
~~~~~~~~~~~~~~

This extension provides additional device state information beyond the basic reset and repair status
available through the standard ${s}DeviceGetState API. The extension allows applications to query
extended device states including wedged condition, survivability mode, flash override status, GPU
lost condition, kernel driver binding status, and whether a device power event (power removal,
power cycle or reset) is pending.

The ${s}_device_ext_state_t structure can be passed via the pNext chain of ${s}_device_state_t to
retrieve these additional state flags.

Multiple flags may be set simultaneously if the device is in multiple states.

Usage Example
~~~~~~~~~~~~~

.. parsed-literal::

    // Query basic device state
    ${s}_device_state_t deviceState = {};
    deviceState.stype = ${S}_STRUCTURE_TYPE_DEVICE_STATE;
    deviceState.pNext = nullptr;
    
    // Add extended state structure to pNext chain
    ${s}_device_ext_state_t extendedState = {};
    extendedState.stype = ${S}_STRUCTURE_TYPE_DEVICE_EXT_STATE;
    extendedState.pNext = nullptr;
    deviceState.pNext = &extendedState;
    
    // Get device state including extended flags
    ${s}DeviceGetState(hDevice, &deviceState);
    
    // Check extended device state flags
    if (extendedState.flags & ${S}_DEVICE_STATE_EXT_FLAG_WEDGED) {
        // Device is wedged - recovery action needed
    }
    
    if (extendedState.flags & ${S}_DEVICE_STATE_EXT_FLAG_SURVIVABILITY) {
        // Device is in survivability mode
    }
    
    if (extendedState.flags & ${S}_DEVICE_STATE_EXT_FLAG_FLASH_OVERRIDE) {
        // Device has flash override enabled
    }

    if (extendedState.flags & ${S}_DEVICE_STATE_EXT_FLAG_GPU_LOST) {
        // Device PCI path is inaccessible - the GPU is lost
    }

    if (extendedState.flags & ${S}_DEVICE_STATE_EXT_FLAG_DRIVER_NOT_LOADED) {
        // No kernel driver is bound to the device
    }

    if (extendedState.flags & ${S}_DEVICE_STATE_EXT_FLAG_POWER_EVENT_PENDING) {
        ${s}_device_power_event_reason_ext_t reason = {};
        reason.stype = ${S}_STRUCTURE_TYPE_DEVICE_POWER_EVENT_REASON_EXT;
        reason.pNext = nullptr;
        ${s}DeviceGetPowerEventReasonExt(hDevice, &reason);
    }

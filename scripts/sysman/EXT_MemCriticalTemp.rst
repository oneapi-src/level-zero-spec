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

.. _ZES_extension_mem_critical_temp:

======================================
 Memory Critical Temperature Extension
======================================

API
----

* Enumerations

    * ${s}_mem_critical_temp_ext_version_t

* Structures

    * ${s}_mem_critical_temp_ext_properties_t

* Macros

    * ${S}_MEM_CRITICAL_TEMP_EXT_NAME

Memory Critical Temperature Overview
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The Memory Critical Temperature extension reports the critical temperature of a
memory module. When the memory temperature reaches the critical temperature, the
hardware throttles the memory to reduce its temperature.

Applications can compare the current memory temperature, read with
${s}TemperatureGetState, against the critical temperature to tell how close the
memory is to being throttled.

Querying the Critical Temperature
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Pass ${s}_mem_critical_temp_ext_properties_t to ${s}MemoryGetProperties as the
``pNext`` member of ${s}_mem_properties_t. A value of 0 means that the critical
temperature is not known.

.. parsed-literal::

    ${s}_mem_critical_temp_ext_properties_t criticalTempProps = {};
    criticalTempProps.stype = ${S}_STRUCTURE_TYPE_MEM_CRITICAL_TEMP_EXT_PROPERTIES;
    criticalTempProps.pNext = nullptr;

    ${s}_mem_properties_t memProps = {};
    memProps.stype = ${S}_STRUCTURE_TYPE_MEM_PROPERTIES;
    memProps.pNext = &criticalTempProps;

    if (${s}MemoryGetProperties(hMemory, &memProps) == ${X}_RESULT_SUCCESS) {
        if (criticalTempProps.criticalTemperature != 0) {
            output("    Critical temperature: %.2f C\\n", criticalTempProps.criticalTemperature);
        } else {
            output("    Critical temperature not known\\n");
        }
    }

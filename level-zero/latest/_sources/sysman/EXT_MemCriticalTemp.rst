
:orphan:

.. _ZES_extension_mem_critical_temp:

======================================
 Memory Critical Temperature Extension
======================================

.. rst-class:: ext-version

*Introduced in Level Zero version 1.22*

API
----

* Enumerations

    * :ref:`zes-mem-critical-temp-ext-version-t`

* Structures

    * :ref:`zes-mem-critical-temp-ext-properties-t`

* Macros

    * ZES_MEM_CRITICAL_TEMP_EXT_NAME

Memory Critical Temperature Overview
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The Memory Critical Temperature extension reports the critical temperature of a
memory module. When the memory temperature reaches the critical temperature, the
hardware throttles the memory to reduce its temperature.

Applications can compare the current memory temperature, read with
:ref:`zesTemperatureGetState`\, against the critical temperature to tell how close the
memory is to being throttled.

Querying the Critical Temperature
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Pass :ref:`zes-mem-critical-temp-ext-properties-t` to :ref:`zesMemoryGetProperties` as the
``pNext`` member of :ref:`zes-mem-properties-t`\. A value of 0 means that the critical
temperature is not known.

.. parsed-literal::

    :ref:`zes-mem-critical-temp-ext-properties-t` criticalTempProps = {};
    criticalTempProps.stype = :ref:`ZES_STRUCTURE_TYPE_MEM_CRITICAL_TEMP_EXT_PROPERTIES <zes-structure-type-t>`\;
    criticalTempProps.pNext = nullptr;

    :ref:`zes-mem-properties-t` memProps = {};
    memProps.stype = :ref:`ZES_STRUCTURE_TYPE_MEM_PROPERTIES <zes-structure-type-t>`\;
    memProps.pNext = &criticalTempProps;

    if (:ref:`zesMemoryGetProperties`\(hMemory, &memProps) == :ref:`ZE_RESULT_SUCCESS <ze-result-t>`\) {
        if (criticalTempProps.criticalTemperature != 0) {
            output("    Critical temperature: %.2f C\\n", criticalTempProps.criticalTemperature);
        } else {
            output("    Critical temperature not known\\n");
        }
    }

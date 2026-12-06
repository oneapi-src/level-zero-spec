============================================================
Command Queue - Extensions
============================================================
oneAPI Level Zero Specification - Version 1.22.20




Command Queue - Extension Functions
===================================


.. _zeCommandQueueSetPriorityExt:

zeCommandQueueSetPriorityExt
----------------------------

.. rst-class:: api-version

*Added in version 1.18*

.. doxygenfunction:: zeCommandQueueSetPriorityExt
    :project: LevelZero


.. _zeCommandQueueSetQosExt:

zeCommandQueueSetQosExt
-----------------------

.. rst-class:: api-version

*Added in version 1.19*

.. doxygenfunction:: zeCommandQueueSetQosExt
    :project: LevelZero


.. _zeCommandQueueGetQosExt:

zeCommandQueueGetQosExt
-----------------------

.. rst-class:: api-version

*Added in version 1.19*

.. doxygenfunction:: zeCommandQueueGetQosExt
    :project: LevelZero


.. _zeCommandQueueSignalExternalSemaphoreExt:

zeCommandQueueSignalExternalSemaphoreExt
----------------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenfunction:: zeCommandQueueSignalExternalSemaphoreExt
    :project: LevelZero


.. _zeCommandQueueWaitExternalSemaphoreExt:

zeCommandQueueWaitExternalSemaphoreExt
--------------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenfunction:: zeCommandQueueWaitExternalSemaphoreExt
    :project: LevelZero



Command Queue - Extension Enums
===============================


.. _ze-command-queue-qos-ext-t:

ze_command_queue_qos_ext_t
--------------------------

.. rst-class:: api-version

*Added in version 1.19*

.. container:: api-usage

   | **Member of:** :ref:`ze-command-queue-qos-ext-desc-t`, :ref:`ze-command-queue-qos-ext-properties-t`

.. doxygenenum:: ze_command_queue_qos_ext_t
    :project: LevelZero



 
Command Queue - Extension Structures
====================================


.. _ze-command-queue-qos-ext-desc-t:

ze_command_queue_qos_ext_desc_t
-------------------------------

.. rst-class:: api-version

*Added in version 1.19*

.. container:: api-usage

   | **Used by:** :ref:`zeCommandQueueSetQosExt`
   | **Goes in pNext of:** :ref:`ze-command-queue-desc-t`

.. doxygenstruct:: ze_command_queue_qos_ext_desc_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-command-queue-qos-ext-properties-t:

ze_command_queue_qos_ext_properties_t
-------------------------------------

.. rst-class:: api-version

*Added in version 1.19*

.. container:: api-usage

   | **Used by:** :ref:`zeCommandQueueGetQosExt`

.. doxygenstruct:: ze_command_queue_qos_ext_properties_t
    :project: LevelZero
    :members:
    :undoc-members:


============================================================
Command List - Extensions
============================================================
oneAPI Level Zero Specification - Version 1.22.20




Command List - Extension Functions
==================================


.. _zeCommandListAppendImageCopyToMemoryExt:

zeCommandListAppendImageCopyToMemoryExt
---------------------------------------

.. rst-class:: api-version

*Added in version 1.3*

.. doxygenfunction:: zeCommandListAppendImageCopyToMemoryExt
    :project: LevelZero


.. _zeCommandListAppendImageCopyFromMemoryExt:

zeCommandListAppendImageCopyFromMemoryExt
-----------------------------------------

.. rst-class:: api-version

*Added in version 1.3*

.. doxygenfunction:: zeCommandListAppendImageCopyFromMemoryExt
    :project: LevelZero


.. _zeCommandListAppendSignalExternalSemaphoreExt:

zeCommandListAppendSignalExternalSemaphoreExt
---------------------------------------------

.. rst-class:: api-version

*Added in version 1.12*

.. doxygenfunction:: zeCommandListAppendSignalExternalSemaphoreExt
    :project: LevelZero


.. _zeCommandListAppendWaitExternalSemaphoreExt:

zeCommandListAppendWaitExternalSemaphoreExt
-------------------------------------------

.. rst-class:: api-version

*Added in version 1.12*

.. doxygenfunction:: zeCommandListAppendWaitExternalSemaphoreExt
    :project: LevelZero


.. _zeCommandListBeginGraphCaptureExt:

zeCommandListBeginGraphCaptureExt
---------------------------------

.. rst-class:: api-version

*Added in version 1.17*

.. doxygenfunction:: zeCommandListBeginGraphCaptureExt
    :project: LevelZero


.. _zeCommandListBeginCaptureIntoGraphExt:

zeCommandListBeginCaptureIntoGraphExt
-------------------------------------

.. rst-class:: api-version

*Added in version 1.17*

.. doxygenfunction:: zeCommandListBeginCaptureIntoGraphExt
    :project: LevelZero


.. _zeCommandListIsGraphCaptureEnabledExt:

zeCommandListIsGraphCaptureEnabledExt
-------------------------------------

.. rst-class:: api-version

*Added in version 1.17*

.. doxygenfunction:: zeCommandListIsGraphCaptureEnabledExt
    :project: LevelZero


.. _zeCommandListEndGraphCaptureExt:

zeCommandListEndGraphCaptureExt
-------------------------------

.. rst-class:: api-version

*Added in version 1.17*

.. doxygenfunction:: zeCommandListEndGraphCaptureExt
    :project: LevelZero


.. _zeCommandListGetGraphExt:

zeCommandListGetGraphExt
------------------------

.. rst-class:: api-version

*Added in version 1.17*

.. doxygenfunction:: zeCommandListGetGraphExt
    :project: LevelZero


.. _zeCommandListAppendGraphExt:

zeCommandListAppendGraphExt
---------------------------

.. rst-class:: api-version

*Added in version 1.17*

.. doxygenfunction:: zeCommandListAppendGraphExt
    :project: LevelZero


.. _zeCommandListVisitExt:

zeCommandListVisitExt
---------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenfunction:: zeCommandListVisitExt
    :project: LevelZero


.. _zeCommandListGetNextCommandIdExt:

zeCommandListGetNextCommandIdExt
--------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenfunction:: zeCommandListGetNextCommandIdExt
    :project: LevelZero


.. _zeCommandListGetNextCommandIdWithKernelsExt:

zeCommandListGetNextCommandIdWithKernelsExt
-------------------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenfunction:: zeCommandListGetNextCommandIdWithKernelsExt
    :project: LevelZero


.. _zeCommandListUpdateMutableCommandsExt:

zeCommandListUpdateMutableCommandsExt
-------------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenfunction:: zeCommandListUpdateMutableCommandsExt
    :project: LevelZero


.. _zeCommandListIsMutableExt:

zeCommandListIsMutableExt
-------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenfunction:: zeCommandListIsMutableExt
    :project: LevelZero


.. _zeCommandListUpdateMutableCommandSignalEventExt:

zeCommandListUpdateMutableCommandSignalEventExt
-----------------------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenfunction:: zeCommandListUpdateMutableCommandSignalEventExt
    :project: LevelZero


.. _zeCommandListUpdateMutableCommandWaitEventsExt:

zeCommandListUpdateMutableCommandWaitEventsExt
----------------------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenfunction:: zeCommandListUpdateMutableCommandWaitEventsExt
    :project: LevelZero


.. _zeCommandListUpdateMutableCommandKernelsExt:

zeCommandListUpdateMutableCommandKernelsExt
-------------------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenfunction:: zeCommandListUpdateMutableCommandKernelsExt
    :project: LevelZero



Command List - Extension Enums
==============================


.. _ze-mutable-command-ext-flags-t:

ze_mutable_command_ext_flags_t
------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. container:: api-usage

   | **Member of:** :ref:`ze-mutable-command-id-ext-desc-t`, :ref:`ze-mutable-command-list-ext-properties-t`

.. doxygentypedef:: ze_mutable_command_ext_flags_t
    :project: LevelZero

.. doxygenenum:: ze_mutable_command_ext_flag_t
    :project: LevelZero


.. _ze-mutable-command-list-ext-flags-t:

ze_mutable_command_list_ext_flags_t
-----------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. container:: api-usage

   | **Member of:** :ref:`ze-mutable-command-list-ext-properties-t`, :ref:`ze-mutable-command-list-ext-desc-t`

.. doxygentypedef:: ze_mutable_command_list_ext_flags_t
    :project: LevelZero

.. doxygenenum:: ze_mutable_command_list_ext_flag_t
    :project: LevelZero



 
Command List - Extension Structures
===================================


.. _ze-mutable-command-id-ext-desc-t:

ze_mutable_command_id_ext_desc_t
--------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. container:: api-usage

   | **Used by:** :ref:`zeCommandListGetNextCommandIdExt`, :ref:`zeCommandListGetNextCommandIdWithKernelsExt`

.. doxygenstruct:: ze_mutable_command_id_ext_desc_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-mutable-command-list-ext-properties-t:

ze_mutable_command_list_ext_properties_t
----------------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenstruct:: ze_mutable_command_list_ext_properties_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-mutable-command-list-ext-desc-t:

ze_mutable_command_list_ext_desc_t
----------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenstruct:: ze_mutable_command_list_ext_desc_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-mutable-commands-ext-desc-t:

ze_mutable_commands_ext_desc_t
------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. container:: api-usage

   | **Used by:** :ref:`zeCommandListUpdateMutableCommandsExt`

.. doxygenstruct:: ze_mutable_commands_ext_desc_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-mutable-kernel-argument-ext-desc-t:

ze_mutable_kernel_argument_ext_desc_t
-------------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenstruct:: ze_mutable_kernel_argument_ext_desc_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-mutable-group-count-ext-desc-t:

ze_mutable_group_count_ext_desc_t
---------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenstruct:: ze_mutable_group_count_ext_desc_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-mutable-group-size-ext-desc-t:

ze_mutable_group_size_ext_desc_t
--------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenstruct:: ze_mutable_group_size_ext_desc_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-mutable-global-offset-ext-desc-t:

ze_mutable_global_offset_ext_desc_t
-----------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenstruct:: ze_mutable_global_offset_ext_desc_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-mutable-graph-argument-ext-desc-t:

ze_mutable_graph_argument_ext_desc_t
------------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenstruct:: ze_mutable_graph_argument_ext_desc_t
    :project: LevelZero
    :members:
    :undoc-members:


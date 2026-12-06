============================================================
Device
============================================================
oneAPI Level Zero Specification - Version 1.22.20


Device Handles
==============


.. _ze-device-handle-t:

ze_device_handle_t
------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Obtained from:** :ref:`zeDeviceGet`, :ref:`zeDeviceGetRootDevice`, :ref:`zeDeviceGetSubDevices`, :ref:`zeCommandListGetDeviceHandle`, :ref:`zeMemGetAllocProperties`, :ref:`zeModuleGetDeviceHandle`, :ref:`zeFabricVertexGetDeviceExp`
   | **Used by:** :raw-html:`<span class="api-usage-fold"><input type="checkbox" id="usage-ze-device-handle-t-3"><span class="api-usage-links">` :ref:`zeDeviceGetRootDevice`, :ref:`zeDeviceGetSubDevices`, :ref:`zeDeviceGetProperties`, :ref:`zeDeviceGetComputeProperties`, :ref:`zeDeviceGetModuleProperties`, :ref:`zeDeviceGetCommandQueueGroupProperties`, :ref:`zeDeviceGetMemoryProperties`, :ref:`zeDeviceGetMemoryAccessProperties`, :ref:`zeDeviceGetCacheProperties`, :ref:`zeDeviceGetImageProperties`, :ref:`zeDeviceGetExternalMemoryProperties`, :ref:`zeDeviceGetP2PProperties`, :ref:`zeDeviceCanAccessPeer`, :ref:`zeDeviceGetStatus`, :ref:`zeDeviceGetGlobalTimestamps`, :ref:`zeDeviceSynchronize`, :ref:`zeDeviceGetAggregatedCopyOffloadIncrementValue`, :ref:`zeDeviceGetCounterBasedEventMaxValue`, :ref:`zeDeviceGetRuntimeRequirements`, :ref:`zeDeviceGetRuntimeRequirementsKey`, :ref:`zeDeviceValidateRuntimeRequirements`, :ref:`zeContextCreateEx`, :ref:`zeCommandQueueCreate`, :ref:`zeCommandListCreate`, :ref:`zeCommandListCreateImmediate`, :ref:`zeContextSystemBarrier`, :ref:`zeCommandListAppendMemAdvise`, :ref:`zeEventPoolCreate`, :ref:`zeEventCounterBasedCreate`, :ref:`zeImageGetProperties`, :ref:`zeImageCreate`, :ref:`zeMemAllocShared`, :ref:`zeMemAllocDevice`, :ref:`zeMemOpenIpcHandle`, :ref:`zeMemSetAtomicAccessAttributeExp`, :ref:`zeMemGetAtomicAccessAttributeExp`, :ref:`zeModuleCreate`, :ref:`zeModuleCheckCompatibility`, :ref:`zeContextMakeMemoryResident`, :ref:`zeContextEvictMemory`, :ref:`zeContextMakeImageResident`, :ref:`zeContextEvictImage`, :ref:`zeSamplerCreate`, :ref:`zeVirtualMemQueryPageSize`, :ref:`zePhysicalMemCreate`, :ref:`zeDeviceReserveCacheExt`, :ref:`zeDeviceSetCacheAdviceExt`, :ref:`zeEventQueryTimestampsExp`, :ref:`zeImageViewCreateExt`, :ref:`zeImageViewCreateExp`, :ref:`zeDevicePciGetPropertiesExt`, :ref:`zeDeviceGetFabricVertexExp`, :ref:`zeEventQueryKernelTimestampsExt`, :ref:`zeMemGetPitchFor2dImage`, :ref:`zeDeviceImportExternalSemaphoreExt`, :ref:`zeDeviceGetVectorWidthPropertiesExt`, :ref:`zeDeviceGetCompilerInfo`, :ref:`zeDeviceGetCompilerInfoSupported` :raw-html:`</span><label for="usage-ze-device-handle-t-3"><span class="more">Show all 58</span><span class="less">Show less</span></label></span>`
   | **See also:** `Device (Programming Guide) <../../PROG.html#device>`__

.. cpp:type:: ze_device_handle_t

    Handle of driver's device object.



Device Functions
================


.. _zeDeviceGet:

zeDeviceGet
-----------

.. rst-class:: api-version

*Added in version 1.0*

.. doxygenfunction:: zeDeviceGet
    :project: LevelZero


.. _zeDeviceGetSubDevices:

zeDeviceGetSubDevices
---------------------

.. rst-class:: api-version

*Added in version 1.0*

.. doxygenfunction:: zeDeviceGetSubDevices
    :project: LevelZero


.. _zeDeviceGetProperties:

zeDeviceGetProperties
---------------------

.. rst-class:: api-version

*Added in version 1.0*

.. doxygenfunction:: zeDeviceGetProperties
    :project: LevelZero


.. _zeDeviceGetComputeProperties:

zeDeviceGetComputeProperties
----------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. doxygenfunction:: zeDeviceGetComputeProperties
    :project: LevelZero


.. _zeDeviceGetModuleProperties:

zeDeviceGetModuleProperties
---------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. doxygenfunction:: zeDeviceGetModuleProperties
    :project: LevelZero


.. _zeDeviceGetCommandQueueGroupProperties:

zeDeviceGetCommandQueueGroupProperties
--------------------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. doxygenfunction:: zeDeviceGetCommandQueueGroupProperties
    :project: LevelZero


.. _zeDeviceGetMemoryProperties:

zeDeviceGetMemoryProperties
---------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. doxygenfunction:: zeDeviceGetMemoryProperties
    :project: LevelZero


.. _zeDeviceGetMemoryAccessProperties:

zeDeviceGetMemoryAccessProperties
---------------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. doxygenfunction:: zeDeviceGetMemoryAccessProperties
    :project: LevelZero


.. _zeDeviceGetCacheProperties:

zeDeviceGetCacheProperties
--------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. doxygenfunction:: zeDeviceGetCacheProperties
    :project: LevelZero


.. _zeDeviceGetImageProperties:

zeDeviceGetImageProperties
--------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. doxygenfunction:: zeDeviceGetImageProperties
    :project: LevelZero


.. _zeDeviceGetExternalMemoryProperties:

zeDeviceGetExternalMemoryProperties
-----------------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. doxygenfunction:: zeDeviceGetExternalMemoryProperties
    :project: LevelZero


.. _zeDeviceGetP2PProperties:

zeDeviceGetP2PProperties
------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. doxygenfunction:: zeDeviceGetP2PProperties
    :project: LevelZero


.. _zeDeviceCanAccessPeer:

zeDeviceCanAccessPeer
---------------------

.. rst-class:: api-version

*Added in version 1.0*

.. doxygenfunction:: zeDeviceCanAccessPeer
    :project: LevelZero


.. _zeDeviceGetStatus:

zeDeviceGetStatus
-----------------

.. rst-class:: api-version

*Added in version 1.0*

.. doxygenfunction:: zeDeviceGetStatus
    :project: LevelZero


.. _zeDeviceGetGlobalTimestamps:

zeDeviceGetGlobalTimestamps
---------------------------

.. rst-class:: api-version

*Added in version 1.1*

.. doxygenfunction:: zeDeviceGetGlobalTimestamps
    :project: LevelZero


.. _zeDeviceGetRootDevice:

zeDeviceGetRootDevice
---------------------

.. rst-class:: api-version

*Added in version 1.7*

.. doxygenfunction:: zeDeviceGetRootDevice
    :project: LevelZero


.. _zeDeviceSynchronize:

zeDeviceSynchronize
-------------------

.. rst-class:: api-version

*Added in version 1.14*

.. doxygenfunction:: zeDeviceSynchronize
    :project: LevelZero


.. _zeDeviceGetAggregatedCopyOffloadIncrementValue:

zeDeviceGetAggregatedCopyOffloadIncrementValue
----------------------------------------------

.. rst-class:: api-version

*Added in version 1.15*

.. doxygenfunction:: zeDeviceGetAggregatedCopyOffloadIncrementValue
    :project: LevelZero


.. _zeDeviceGetRuntimeRequirements:

zeDeviceGetRuntimeRequirements
------------------------------

.. rst-class:: api-version

*Added in version 1.16*

.. doxygenfunction:: zeDeviceGetRuntimeRequirements
    :project: LevelZero


.. _zeDeviceGetRuntimeRequirementsKey:

zeDeviceGetRuntimeRequirementsKey
---------------------------------

.. rst-class:: api-version

*Added in version 1.16*

.. doxygenfunction:: zeDeviceGetRuntimeRequirementsKey
    :project: LevelZero


.. _zeDeviceValidateRuntimeRequirements:

zeDeviceValidateRuntimeRequirements
-----------------------------------

.. rst-class:: api-version

*Added in version 1.16*

.. doxygenfunction:: zeDeviceValidateRuntimeRequirements
    :project: LevelZero


.. _zeDeviceGetCounterBasedEventMaxValue:

zeDeviceGetCounterBasedEventMaxValue
------------------------------------

.. rst-class:: api-version

*Added in version 1.17*

.. doxygenfunction:: zeDeviceGetCounterBasedEventMaxValue
    :project: LevelZero


.. _zeDeviceGetCompilerInfo:

zeDeviceGetCompilerInfo
-----------------------

.. rst-class:: api-version

*Added in version 1.18*

.. doxygenfunction:: zeDeviceGetCompilerInfo
    :project: LevelZero


.. _zeDeviceGetCompilerInfoSupported:

zeDeviceGetCompilerInfoSupported
--------------------------------

.. rst-class:: api-version

*Added in version 1.20*

.. doxygenfunction:: zeDeviceGetCompilerInfoSupported
    :project: LevelZero



Device Enums
============


.. _ze-device-type-t:

ze_device_type_t
----------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Member of:** :ref:`ze-device-properties-t`

.. doxygenenum:: ze_device_type_t
    :project: LevelZero


.. _ze-device-property-flags-t:

ze_device_property_flags_t
--------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Member of:** :ref:`ze-device-properties-t`

.. doxygentypedef:: ze_device_property_flags_t
    :project: LevelZero

.. doxygenenum:: ze_device_property_flag_t
    :project: LevelZero


.. _ze-device-dp-capability-flags-t:

ze_device_dp_capability_flags_t
-------------------------------

.. rst-class:: api-version

*Added in version 1.16*

.. container:: api-usage

   | **Member of:** :ref:`ze-device-compute-dotproduct-ext-properties-t`

.. doxygentypedef:: ze_device_dp_capability_flags_t
    :project: LevelZero

.. doxygenenum:: ze_device_dp_capability_flag_t
    :project: LevelZero


.. _ze-device-input-data-type-flags-t:

ze_device_input_data_type_flags_t
---------------------------------

.. rst-class:: api-version

*Added in version 1.16*

.. container:: api-usage

   | **Member of:** :ref:`ze-device-compute-dotproduct-ext-properties-t`

.. doxygentypedef:: ze_device_input_data_type_flags_t
    :project: LevelZero

.. doxygenenum:: ze_device_input_data_type_flag_t
    :project: LevelZero


.. _ze-device-output-data-type-flags-t:

ze_device_output_data_type_flags_t
----------------------------------

.. rst-class:: api-version

*Added in version 1.16*

.. container:: api-usage

   | **Member of:** :ref:`ze-device-compute-dotproduct-ext-properties-t`

.. doxygentypedef:: ze_device_output_data_type_flags_t
    :project: LevelZero

.. doxygenenum:: ze_device_output_data_type_flag_t
    :project: LevelZero


.. _ze-device-module-flags-t:

ze_device_module_flags_t
------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Member of:** :ref:`ze-device-module-properties-t`

.. doxygentypedef:: ze_device_module_flags_t
    :project: LevelZero

.. doxygenenum:: ze_device_module_flag_t
    :project: LevelZero


.. _ze-device-fp-flags-t:

ze_device_fp_flags_t
--------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Member of:** :ref:`ze-device-module-properties-t`

.. doxygentypedef:: ze_device_fp_flags_t
    :project: LevelZero

.. doxygenenum:: ze_device_fp_flag_t
    :project: LevelZero


.. _ze-command-queue-group-property-flags-t:

ze_command_queue_group_property_flags_t
---------------------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Member of:** :ref:`ze-command-queue-group-properties-t`

.. doxygentypedef:: ze_command_queue_group_property_flags_t
    :project: LevelZero

.. doxygenenum:: ze_command_queue_group_property_flag_t
    :project: LevelZero


.. _ze-device-memory-property-flags-t:

ze_device_memory_property_flags_t
---------------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Member of:** :ref:`ze-device-memory-properties-t`

.. doxygentypedef:: ze_device_memory_property_flags_t
    :project: LevelZero

.. doxygenenum:: ze_device_memory_property_flag_t
    :project: LevelZero


.. _ze-memory-access-cap-flags-t:

ze_memory_access_cap_flags_t
----------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Member of:** :ref:`ze-device-memory-access-properties-t`

.. doxygentypedef:: ze_memory_access_cap_flags_t
    :project: LevelZero

.. doxygenenum:: ze_memory_access_cap_flag_t
    :project: LevelZero


.. _ze-device-cache-property-flags-t:

ze_device_cache_property_flags_t
--------------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Member of:** :ref:`ze-device-cache-properties-t`

.. doxygentypedef:: ze_device_cache_property_flags_t
    :project: LevelZero

.. doxygenenum:: ze_device_cache_property_flag_t
    :project: LevelZero


.. _ze-device-p2p-property-flags-t:

ze_device_p2p_property_flags_t
------------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Member of:** :ref:`ze-device-p2p-properties-t`

.. doxygentypedef:: ze_device_p2p_property_flags_t
    :project: LevelZero

.. doxygenenum:: ze_device_p2p_property_flag_t
    :project: LevelZero


.. _ze-device-event-properties-flags-t:

ze_device_event_properties_flags_t
----------------------------------

.. rst-class:: api-version

*Added in version 1.15*

.. container:: api-usage

   | **Member of:** :ref:`ze-device-event-properties-t`

.. doxygentypedef:: ze_device_event_properties_flags_t
    :project: LevelZero

.. doxygenenum:: ze_device_event_properties_flag_t
    :project: LevelZero


.. _ze-validate-runtime-requirements-result-t:

ze_validate_runtime_requirements_result_t
-----------------------------------------

.. rst-class:: api-version

*Added in version 1.16*

.. container:: api-usage

   | **Member of:** :ref:`ze-validate-runtime-requirements-output-t`

.. doxygenenum:: ze_validate_runtime_requirements_result_t
    :project: LevelZero


.. _ze-device-readonly-memory-capability-t:

ze_device_readonly_memory_capability_t
--------------------------------------

.. rst-class:: api-version

*Added in version 1.17*

.. container:: api-usage

   | **Member of:** :ref:`ze-device-readonly-memory-ext-properties-t`

.. doxygenenum:: ze_device_readonly_memory_capability_t
    :project: LevelZero



 
Device Structures
=================


.. _ze-device-properties-t:

ze_device_properties_t
----------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Used by:** :ref:`zeDeviceGetProperties`
   | **Member of (Sysman):** :ref:`zes-device-properties-t`
   | **pNext may point to:** :raw-html:`<span class="api-usage-fold"><input type="checkbox" id="usage-ze-device-properties-t-16"><span class="api-usage-links">` :ref:`ze-device-event-properties-t`, :ref:`ze-eu-count-ext-t`, :ref:`ze-device-luid-ext-properties-t`, :ref:`ze-device-ip-version-ext-t`, :ref:`ze-event-query-kernel-timestamps-ext-properties-t`, :ref:`ze-rtas-device-exp-properties-t`, :ref:`ze-rtas-device-ext-properties-t`, :ref:`ze-device-usablemem-size-ext-properties-t`, :ref:`ze-record-replay-graph-ext-properties-t`, :ref:`ze-device-readonly-memory-ext-properties-t`, :ref:`ze-device-npu-properties-ext-t` :raw-html:`</span><label for="usage-ze-device-properties-t-16"><span class="more">Show all 11</span><span class="less">Show less</span></label></span>`

.. doxygenstruct:: ze_device_properties_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-device-thread-t:

ze_device_thread_t
------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Used by (Tools):** :ref:`zetDebugInterrupt`, :ref:`zetDebugResume`, :ref:`zetDebugReadMemory`, :ref:`zetDebugWriteMemory`, :ref:`zetDebugGetThreadRegisterSetProperties`, :ref:`zetDebugReadRegisters`, :ref:`zetDebugWriteRegisters`
   | **Member of (Tools):** :ref:`zet-debug-event-info-thread-stopped-t`

.. doxygenstruct:: ze_device_thread_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-device-compute-properties-t:

ze_device_compute_properties_t
------------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Used by:** :ref:`zeDeviceGetComputeProperties`

.. doxygenstruct:: ze_device_compute_properties_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-native-kernel-uuid-t:

ze_native_kernel_uuid_t
-----------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Member of:** :ref:`ze-device-module-properties-t`

.. doxygenstruct:: ze_native_kernel_uuid_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-device-module-properties-t:

ze_device_module_properties_t
-----------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Used by:** :ref:`zeDeviceGetModuleProperties`
   | **pNext may point to:** :ref:`ze-device-raytracing-ext-properties-t`, :ref:`ze-float-atomic-ext-properties-t`, :ref:`ze-scheduling-hint-exp-properties-t`, :ref:`ze-device-igca-target-ext-properties-t`

.. doxygenstruct:: ze_device_module_properties_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-command-queue-group-properties-t:

ze_command_queue_group_properties_t
-----------------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Used by:** :ref:`zeDeviceGetCommandQueueGroupProperties`
   | **pNext may point to:** :ref:`ze-copy-bandwidth-exp-properties-t`

.. doxygenstruct:: ze_command_queue_group_properties_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-device-memory-properties-t:

ze_device_memory_properties_t
-----------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Used by:** :ref:`zeDeviceGetMemoryProperties`
   | **pNext may point to:** :ref:`ze-device-memory-ext-properties-t`

.. doxygenstruct:: ze_device_memory_properties_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-device-memory-access-properties-t:

ze_device_memory_access_properties_t
------------------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Used by:** :ref:`zeDeviceGetMemoryAccessProperties`

.. doxygenstruct:: ze_device_memory_access_properties_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-device-cache-properties-t:

ze_device_cache_properties_t
----------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Used by:** :ref:`zeDeviceGetCacheProperties`
   | **pNext may point to:** :ref:`ze-cache-reservation-ext-desc-t`, :ref:`ze-device-cache-line-size-ext-t`

.. doxygenstruct:: ze_device_cache_properties_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-device-image-properties-t:

ze_device_image_properties_t
----------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Used by:** :ref:`zeDeviceGetImageProperties`
   | **pNext may point to:** :ref:`ze-device-pitched-alloc-exp-properties-t`

.. doxygenstruct:: ze_device_image_properties_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-device-external-memory-properties-t:

ze_device_external_memory_properties_t
--------------------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Used by:** :ref:`zeDeviceGetExternalMemoryProperties`

.. doxygenstruct:: ze_device_external_memory_properties_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-device-p2p-properties-t:

ze_device_p2p_properties_t
--------------------------

.. rst-class:: api-version

*Added in version 1.0*

.. container:: api-usage

   | **Used by:** :ref:`zeDeviceGetP2PProperties`
   | **pNext may point to:** :ref:`ze-device-p2p-bandwidth-exp-properties-t`

.. doxygenstruct:: ze_device_p2p_properties_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-runtime-requirements-module-desc-t:

ze_runtime_requirements_module_desc_t
-------------------------------------

.. rst-class:: api-version

*Added in version 1.16*

.. container:: api-usage

   | **Used by:** :ref:`zeDeviceGetRuntimeRequirements`

.. doxygenstruct:: ze_runtime_requirements_module_desc_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-runtime-requirements-graph-desc-t:

ze_runtime_requirements_graph_desc_t
------------------------------------

.. rst-class:: api-version

*Added in version 1.16*

.. container:: api-usage

   | **Used by:** :ref:`zeDeviceGetRuntimeRequirements`

.. doxygenstruct:: ze_runtime_requirements_graph_desc_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-validate-runtime-requirements-output-t:

ze_validate_runtime_requirements_output_t
-----------------------------------------

.. rst-class:: api-version

*Added in version 1.16*

.. container:: api-usage

   | **Used by:** :ref:`zeDeviceValidateRuntimeRequirements`

.. doxygenstruct:: ze_validate_runtime_requirements_output_t
    :project: LevelZero
    :members:
    :undoc-members:


.. _ze-compiler-name-version-t:

ze_compiler_name_version_t
--------------------------

.. rst-class:: api-version

*Added in version 1.18*

.. doxygenstruct:: ze_compiler_name_version_t
    :project: LevelZero
    :members:
    :undoc-members:


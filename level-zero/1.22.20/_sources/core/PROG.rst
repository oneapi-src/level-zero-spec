

.. _core-programming-guide:

========================
 Core Programming Guide
========================

Drivers and Devices
===================

The API architecture exposes both physical and logical abstraction of the underlying devices capabilities.
The device, sub-device and memory are exposed at physical level while command queues, events and
synchronization methods are defined as logical entities.
All logical entities will be bound to device level physical capabilities.

Device discovery APIs enumerate the accelerators functional features.
These APIs provide interface to query information like compute unit count within the device or sub device,
available memory and affinity to the compute, user managed cache size and work submission command queues.

Drivers
-------

A driver object represents a collection of physical devices in the system accessed by the same Level-Zero driver.

- The application may query the number of Level-Zero drivers installed on the system, and their respective handles, using zeInitDrivers, NOTE zeDriverGet is deprecated as of v1.10 of the L0 Spec.
- zeInitDrivers replaces both zeInit and zeDriverGet as of v1.10 of the L0 Spec to both initialize the driver and query the number of drivers.
- Usage of zeInitDrivers and zeDriverGet is mutually exclusive and should not be used together. Usage of them together will result in undefined behavior.
- More than one driver may be available in the system. For example, one driver may support two GPUs from one vendor, another driver supports a GPU from a different vendor, and finally a different driver may support an NPU.
- Driver objects are read-only, global constructs. i.e. Multiple calls to zeInitDrivers with the same flags will return identical driver handles.
- A driver handle is primarily used during device discovery and during creation and management of contexts.

Device
------

A device object represents a physical device in the system that supports Level-Zero.

- The application may query the number devices supported by a driver, and their respective handles, using :ref:`zeDeviceGet`\.
- Device objects are read-only, global constructs. i.e. Multiple calls to :ref:`zeDeviceGet` will return identical device handles.
- A device handle is primarily used during creation and management of resources that are specific to a device.
- The application is responsible for sharing memory and explicit submission and synchronization across multiple devices.
- Device may expose sub-devices that allow finer-grained control of physical or logical partitions of a device.

The following diagram illustrates the relationship between the driver, device and other objects described in this document.

.. image:: ../images/core_device.png

Level Zero device model hierarchy is composed of **Root Devices** and **Sub-Devices**: A root-device may contain two or more sub-devices and a sub-device shall belong to a single root-device.
A root-device may not contain a single sub-device, as that would be the same root-device. A root device may also be a device with no sub-devices.

Sub-devices belonging to a root-device may be queried using :ref:`zeDeviceGetSubDevices`\. The root-device of a sub-device may be queried using :ref:`zeDeviceGetRootDevice`\.
The definition of what a root-device and a sub-device is for a specific device is implementation specific.

Initialization and Discovery
----------------------------

The Level-Zero API must be initialized by calling zeInitDrivers before calling any other API function. NOTE: zeInit is deprecated as of v1.10 of the L0 Spec.
These functions will load all Level-Zero driver(s) in the system into memory for the current process, for use by all Host threads.
Simultaneous calls to zeInitDrivers are thread-safe and only one instance of each driver will be loaded.

The following pseudo-code demonstrates a basic initialization and device discovery sequence for Core Drivers:

.. parsed-literal::
       // Discover all the driver instances
       ze_init_driver_type_desc_t desc = {ZE_STRUCTURE_TYPE_INIT_DRIVER_TYPE_DESC};
       desc.pNext = nullptr;
       desc.flags = UINT32_MAX; // all driver types requested
       uint32_t driverCount = 0;
       ze_result_t result = zeInitDrivers(&driverCount, nullptr, &desc); // Query the number of drivers
       if (result != ZE_RESULT_SUCCESS) {
           return result; // no drivers found
       }

       ze_driver_handle_t* allDrivers = allocate(driverCount * sizeof(ze_driver_handle_t));
       result = zeInitDrivers(&driverCount, allDrivers, &desc); // Read the driver handles
       if (result != ZE_RESULT_SUCCESS) {
           return result; // no driver handles found
       }

       // Find a driver Handle that supports a GPU device type
       ze_driver_handle_t hDriver = nullptr;
       ze_device_handle_t hDevice = nullptr;
       for(uint32_t i = 0; i < driverCount; ++i) {
           uint32_t deviceCount = 0;
           zeDeviceGet(allDrivers[i], &deviceCount, nullptr);

           ze_device_handle_t* allDevices = allocate(deviceCount * sizeof(ze_device_handle_t));
           zeDeviceGet(allDrivers[i], &deviceCount, allDevices);

           for(uint32_t d = 0; d < deviceCount; ++d) {
               ze_device_properties_t deviceProperties {};
               deviceProperties.stype = ZE_STRUCTURE_TYPE_DEVICE_PROPERTIES_1_2; // ZE_STRUCTURE_TYPE_DEVICE_PROPERTIES deprecated since 1.17
               zeDeviceGetProperties(allDevices[d], &deviceProperties);

               if(ZE_DEVICE_TYPE_GPU == deviceProperties.type) {
                   hDriver = allDrivers[i];
                   hDevice = allDevices[d];
                   break;
               }
           }

           free(allDevices);
           if(nullptr != hDriver) {
               break;
           }
       }

       free(allDrivers);
       if(nullptr == hDevice)
           return; // no GPU devices found

       ...

Contexts
========

A context is a logical object used by the driver for managing all memory, command queues/lists, modules, synchronization objects, etc.

- A context handle is primarily used during creation and management of resources that may be used by multiple devices.
- For example, memory is not implicitly shared across all devices supported by a driver. However, it is available to be explicitly shared.

The following pseudo-code demonstrates a basic context creation:

.. parsed-literal::

        // Create context
        :ref:`ze-context-desc-t` ctxtDesc = {
           :ref:`ZE_STRUCTURE_TYPE_CONTEXT_DESC <ze-structure-type-t>`\,
           nullptr,
           0
        };
        :ref:`zeContextCreate`\(hDriver, &ctxtDesc, &hContext);


An application may optionally create multiple contexts using :ref:`zeContextCreate`\.

- The primary usage-model for multiple contexts is isolation of memory and objects for multiple libraries within the same process.
- The same context may be used simultaneously on multiple Host threads.

The following pseudo-code demonstrates a basic context creation and activation sequence:

.. parsed-literal::

        // Create context(s)
        :ref:`zeContextCreate`\(hDriver, &ctxtDesc, &hContextA);
        :ref:`zeContextCreate`\(hDriver, &ctxtDesc, &hContextB);

        :ref:`zeMemAllocHost`\(hContextA, &desc, 80, 0, &ptrA);
        :ref:`zeMemAllocHost`\(hContextB, &desc, 88, 0, &ptrB);

        memcpy(ptrA, ptrB, 0xe); // ok
        :ref:`zeMemGetAllocProperties`\(hContextA, ptrB, &props, &hDevice); // illegal: Context A has no knowledge of ptrB


If a device was hung or reset, then the context is no longer valid and all APIs will return :ref:`ZE_RESULT_ERROR_DEVICE_LOST <ze-result-t>` when any object associated with that context is used.
All pointers to memory allocations and handles to objects (including other contexts) created on the context will be invalid and should no longer be used.
An application can use :ref:`zeContextGetStatus` at any time to check the status of a context.

In order to recover, the context must be destroyed using :ref:`zeContextDestroy`\.
After the device is reset, the application can create a new context and continue operation.
An application must call :ref:`zeDeviceGetStatus` to confirm the device has been reset and update the OS handle attached to the device handle.
Otherwise, even after the device has been reset, the call to :ref:`zeContextCreate` will fail.

Memory and Images
=================

Memory is visible to the upper-level software stack as unified memory with a single virtual address space
covering both the Host and a specific device.

For GPUs, the API exposes two levels of the device memory hierarchy:

1. Local Device Memory: can be managed at the device and/or sub device level.
2. Device Cache(s):

    + Last Level Cache (L3) can be controlled through memory allocation APIs.
    + Low Level Cache (L1) can be controlled through program language intrinsics.

The API allows allocation of buffers and images at device and sub device granularity with full cacheablity hints.

- Buffers are transparent memory accessed through virtual address pointers
- Images are opaque objects accessed through handles

The memory APIs provide allocation methods to allocate either device, host or shared memory.
The APIs enable both implicit and explicit management of the resources by the application or runtimes.
The interface also provides query capabilities for all memory objects.

There are two types of allocations:

1. :ref:`LinearMemory` - linear, unformatted allocations for direct access from both the host and device.
2. :ref:`Images` - non-linear, formatted allocations for direct access from the device.

.. _LinearMemory:

Memory
------

Linear, unformatted memory allocations are represented as pointers in the host application.
A pointer on the Host has the same size as a pointer on the device.

Types
~~~~~

Three types of allocations are supported.
The type of allocation describes the *ownership* of the allocation:

1. **Host** allocations are owned by the host and are intended to be allocated out of system memory.

    + Host allocations are accessible by the host and one or more devices.
    + The same pointer to a host allocation may be used on the host and all supported devices; they have *address equivalence*.
    + Host allocations are not expected to migrate between system memory and device local memory.
    + Host allocations trade off wide accessibility and transfer benefits for potentially higher per-access costs, such as over PCI express.

2. **Device** allocations are owned by a specific device and are intended to be allocated out of device local memory, if present.

    + Device allocations generally trade off access limitations for higher performance.
    + With very few exceptions, device allocations may only be accessed by the specific device that they are allocated on,
      or copied to another device or Host allocation.
    + The same pointer to a device allocation may be used on any supported device.

3. **Shared** allocations share ownership and are intended to migrate between the host and one or more devices.

    + Shared allocations are accessible by at least the host and an associated device.
    + Shared allocations may be accessed by other devices in some cases.
    + Shared allocations trade off transfer costs for per-access benefits.
    + The same pointer to a shared allocation may be used on the host and all supported devices.

A **Shared System** allocation is a sub-class of a **Shared** allocation,
where the memory is allocated by a *system allocator* (such as ``malloc`` or ``new``) rather than by an allocation API.
Shared system allocations have no associated device; they are inherently cross-device.
Like other shared allocations, shared system allocations are intended to migrate between the host and supported devices,
and the same pointer to a shared system allocation may be used on the host and all supported devices.

In summary:

+-------------------+---------------------------------------+-----------------+----------------------------+----------------+----------+
| Name              | Initial Location                      | Accessible By   |                            | Migratable To  |          |
+===================+=======================================+=================+============================+================+==========+
| **Host**          | Host                                  | Host            | Yes                        | Host           | N/A      |
|                   |                                       +-----------------+----------------------------+----------------+----------+
|                   |                                       | Any Device      | Yes (perhaps over PCIe)    | Device         | No       |
+-------------------+---------------------------------------+-----------------+----------------------------+----------------+----------+
| **Device**        | Specific Device                       | Host            | No                         | Host           | No       |
|                   |                                       +-----------------+----------------------------+----------------+----------+
|                   |                                       | Specific Device | Yes                        | Device         | N/A      |
|                   |                                       +-----------------+----------------------------+----------------+----------+
|                   |                                       | Another Device  | Optional (may require p2p) | Another Device | No       |
+-------------------+---------------------------------------+-----------------+----------------------------+----------------+----------+
| **Shared**        | Host, Specific Device, or Unspecified | Host            | Yes                        | Host           | Yes      |
|                   |                                       +-----------------+----------------------------+----------------+----------+
|                   |                                       | Specific Device | Yes                        | Device         | Yes      |
|                   |                                       +-----------------+----------------------------+----------------+----------+
|                   |                                       | Another Device  | Optional (may require p2p) | Another Device | Optional |
+-------------------+---------------------------------------+-----------------+----------------------------+----------------+----------+
| **Shared System** | Host                                  | Host            | Yes                        | Host           | Yes      |
|                   |                                       +-----------------+----------------------------+----------------+----------+
|                   |                                       | Device          | Yes                        | Device         | Yes      |
+-------------------+---------------------------------------+-----------------+----------------------------+----------------+----------+

At a minimum, drivers will assign unique physical pages for each device and shared memory allocation.
However, it is undefined behavior for an application to access memory outside of the allocation size requested.
The actual page size used for an allocation can be queried from :ref:`ze-memory-allocation-properties-t`\.pageSize using :ref:`zeMemGetAllocProperties`\.
Applications should implement usage-specific allocators from device memory pools (e.g., small and/or fixed-sized allocations, lock-free, etc.).

Furthermore, drivers may *oversubscribe* some **shared** allocations.
When and how such oversubscription occurs, including which allocations are evicted when the working set changes, are considered implementation details.

Access Capabilities
~~~~~~~~~~~~~~~~~~~

Devices may support different access capabilities for each type of allocation. Supported capabilities are:

1. **Host Allocations**: Assume a buffer allocated on the host via :ref:`zeMemAllocHost` that is accessed from device hDevice:

    + :ref:`ZE_MEMORY_ACCESS_CAP_FLAG_RW <ze-memory-access-cap-flags-t>`\: Buffer can be accessed (read from as well as written to) from hDevice as well as from the host.
    + :ref:`ZE_MEMORY_ACCESS_CAP_FLAG_ATOMIC <ze-memory-access-cap-flags-t>`\: Buffer can be atomically accessed from hDevice. Atomic operations may include relaxed consistency read-modify-write atomics and atomic operations that enforce memory consistency for non-atomic operations.
    + :ref:`ZE_MEMORY_ACCESS_CAP_FLAG_CONCURRENT <ze-memory-access-cap-flags-t>`\: Buffer can be accessed from hDevice concurrently with another device that also supports concurrent access as well as with the host itself. Concurrent access is at the granularity of the whole allocation. This capability makes no guarantees about coherency or memory consistency. Undefined behavior occurs if concurrent accesses are made to an allocation from devices that do not support concurrent access. Devices that support concurrent access but do not support concurrent atomic access must write to unique non-overlapping memory locations to avoid data races and hence undefined behavior.
    + :ref:`ZE_MEMORY_ACCESS_CAP_FLAG_CONCURRENT_ATOMIC <ze-memory-access-cap-flags-t>`\: Buffer can be atomically accessed from hDevice concurrently with another device that also supports concurrent atomic access as well as with the host itself. Concurrent atomic access is at the granularity of the whole allocation. Memory consistency can be enforced between the host & devices that support concurrent atomic access using atomic operations. Undefined behavior occurs if concurrent atomic accesses are made to an allocation from devices that do not support concurrent atomic access.

2. **Device Allocations**: Assume a buffer allocated on device hDevice via :ref:`zeMemAllocDevice`\:

    + :ref:`ZE_MEMORY_ACCESS_CAP_FLAG_RW <ze-memory-access-cap-flags-t>`\: Buffer can be accessed (read from as well as written to) from hDevice.
    + :ref:`ZE_MEMORY_ACCESS_CAP_FLAG_ATOMIC <ze-memory-access-cap-flags-t>`\: Buffer can be atomically accessed from hDevice. Atomic operations may include relaxed consistency read-modify-write atomics and atomic operations that enforce memory consistency for non-atomic operations.
    + :ref:`ZE_MEMORY_ACCESS_CAP_FLAG_CONCURRENT <ze-memory-access-cap-flags-t>`\: Buffer can be accessed from hDevice concurrently with another device that also supports concurrent access. By symmetry, the buffer could be located on either device and be accessed concurrently from both devices. Concurrent access is at the granularity of the whole allocation. This capability makes no guarantees about coherency or memory consistency. Undefined behavior occurs if concurrent accesses are made to an allocation from devices that do not support concurrent access. Devices that support concurrent access but do not support concurrent atomic access must write to unique non-overlapping memory locations to avoid data races and hence undefined behavior. A device can concurrently access a buffer on another device if both devices support concurrent access and both devices also support peer-to-peer access. If one device does not permit concurrent access, but peer-to-peer access is permitted, then the devices support peer-to-peer access but not concurrently to the same buffer.
    + :ref:`ZE_MEMORY_ACCESS_CAP_FLAG_CONCURRENT_ATOMIC <ze-memory-access-cap-flags-t>`\: Buffer can be atomically accessed from hDevice concurrently with another device that also supports concurrent atomic access. By symmetry, the buffer could be located on either device and be atomically accessed concurrently from both devices. Concurrent atomic access is at the granularity of the whole allocation. Memory consistency can be enforced between devices that support concurrent atomic access using atomic operations. Undefined behavior occurs if concurrent atomic accesses are made to an allocation from devices that do not support concurrent atomic access. A device can concurrently perform atomic access to a device buffer on another device if both devices support concurrent atomic access and both devices also support peer-to-peer atomic access. If one device does not permit concurrent atomic access, but peer-to-peer atomic access is permitted, then the devices support peer-to-peer atomic access but not concurrently to the same buffer.

3. **Shared Single Device Allocations**: Assume a shared allocation across the host & device hDevice created via :ref:`zeMemAllocShared`

    + :ref:`ZE_MEMORY_ACCESS_CAP_FLAG_RW <ze-memory-access-cap-flags-t>`\: Buffer can be accessed (read from as well as written to) from hDevice as well as from the host.
    + :ref:`ZE_MEMORY_ACCESS_CAP_FLAG_ATOMIC <ze-memory-access-cap-flags-t>`\: Buffer can be atomically accessed from hDevice as well as from the host. Atomic operations may include relaxed consistency read-modify-write atomics and atomic operations that enforce memory consistency for non-atomic operations.
    + :ref:`ZE_MEMORY_ACCESS_CAP_FLAG_CONCURRENT <ze-memory-access-cap-flags-t>`\: Buffer can be accessed from hDevice concurrently with the host. Concurrent access is at the granularity of the whole allocation. This capability makes no guarantees about coherency or memory consistency. Undefined behavior occurs if concurrent accesses are made to the allocation from the host and from hDevice if it does not support concurrent access. A devices that supports concurrent access but does not support concurrent atomic access must write to unique non-overlapping (with the host) memory locations to avoid data races and hence undefined behavior.
    + :ref:`ZE_MEMORY_ACCESS_CAP_FLAG_CONCURRENT_ATOMIC <ze-memory-access-cap-flags-t>`\: Buffer can be atomically accessed from hDevice concurrently with the host. Concurrent atomic access is at the granularity of the whole allocation. Memory consistency can be enforced between devices that support concurrent atomic access using atomic operations. Undefined behavior occurs if concurrent atomic accesses are made to the allocation from the host & hDevice if it does not support concurrent atomic access.

4. **Shared Cross Device Allocations**: Assume a shared allocation across the host & the set of devices that support cross-device shared access capabilities created via :ref:`zeMemAllocShared` that is accessed from device hDevice:

    + :ref:`ZE_MEMORY_ACCESS_CAP_FLAG_RW <ze-memory-access-cap-flags-t>`\: Buffer can be accessed (read from as well as written to) from hDevice as well as from the host.
    + :ref:`ZE_MEMORY_ACCESS_CAP_FLAG_ATOMIC <ze-memory-access-cap-flags-t>`\: Buffer can be atomically accessed from hDevice as well as from the host. Atomic operations may include relaxed consistency read-modify-write atomics and atomic operations that enforce memory consistency for non-atomic operations.
    + :ref:`ZE_MEMORY_ACCESS_CAP_FLAG_CONCURRENT <ze-memory-access-cap-flags-t>`\: Buffer can be accessed from hDevice concurrently with another device that also supports concurrent access and from the host. Concurrent access is at the granularity of the whole allocation. This capability makes no guarantees about coherency or memory consistency. Undefined behavior occurs if concurrent accesses are made to an allocation from devices that do not support concurrent access. Devices that support concurrent access but do not support concurrent atomic access must write to unique non-overlapping memory locations to avoid data races and hence undefined behavior.
    + :ref:`ZE_MEMORY_ACCESS_CAP_FLAG_CONCURRENT_ATOMIC <ze-memory-access-cap-flags-t>`\: Buffer can be atomically accessed from hDevice concurrently with another device that also supports concurrent atomic access and from the host. Concurrent atomic access is at the granularity of the whole allocation. Memory consistency can be enforced between devices that support concurrent atomic access using atomic operations. Undefined behavior occurs if concurrent atomic accesses are made to an allocation from devices that do not support concurrent atomic access.

The required matrix of capabilities are:

+----------------------------------+-----------+---------------+-------------------+--------------------------+
| Allocation Type                  | RW Access | Atomic Access | Concurrent Access | Concurrent Atomic Access |
+==================================+===========+===============+===================+==========================+
| **Host**                         | Required  | Optional      | Optional          | Optional                 |
+----------------------------------+-----------+---------------+-------------------+--------------------------+
| **Device**                       | Required  | Optional      | Optional          | Optional                 |
+----------------------------------+-----------+---------------+-------------------+--------------------------+
| **Shared**                       | Required  | Optional      | Optional          | Optional                 |
+----------------------------------+-----------+---------------+-------------------+--------------------------+
| **Shared** (Cross-Device)        | Optional  | Optional      | Optional          | Optional                 |
+----------------------------------+-----------+---------------+-------------------+--------------------------+
| **Shared System** (Cross-Device) | Optional  | Optional      | Optional          | Optional                 |
+----------------------------------+-----------+---------------+-------------------+--------------------------+

Cache Hints, Prefetch, and Memory Advice
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Cacheability hints may be provided via separate host and device allocation flags when memory is allocated.

**Shared** allocations may be prefetched to a supporting device via the :ref:`zeCommandListAppendMemoryPrefetch` API.
Prefetching may allow memory transfers to be scheduled concurrently with other computations and may improve performance.

Additionally, an application may provide memory advice for a **shared** allocation via the :ref:`zeCommandListAppendMemAdvise` API,
to override driver heuristics or migration policies.
Memory advice may avoid unnecessary or unprofitable memory transfers and may improve performance.

Both prefetch and memory advice are asynchronous operations that are appended into command lists.

Reserved Device Allocations
---------------------------

If an application needs finer grained control of physical memory consumption for device allocations then it
can reserve a range of the virtual address space and map this to physical memory as needed. This provides
flexibility for applications to manage large dynamic data structures which can grow and shrink over time
while maintaining optimal physical memory usage.

Reserving Virtual Address Space
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Virtual memory can be reserved using :ref:`zeVirtualMemReserve`\. The reservation starting address
and size must be page aligned. Applications should query the page size for the allocation
using :ref:`zeVirtualMemQueryPageSize`\.

The following pseudo-code demonstrates a basic sequence for reserving virtual memory:

.. parsed-literal::

        // Query page size for our 1MB allocation.
        size_t pageSize;
        size_t allocationSize = 1048576;
        :ref:`zeVirtualMemQueryPageSize`\(hContext, hDevice, allocationSize, &pageSize);

        // Reserve 1MB of virtual address space.
        size_t reserveSize = align(allocationSize, pageSize);

        void* ptr = nullptr;
        :ref:`zeVirtualMemReserve`\(hContext, nullptr, reserveSize, &ptr);

Growing Virtual Address Reservations
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

An application may wish to reserve an address range starting at a specific virtual address.
This may be useful when there is a need to grow a reservation. However, if the
implementation is not able to reserve the new allocation at the requested starting address
then it will find a new suitable range with a different starting address. If the application
requires a specific starting address then the application should ensure that the return
address from :ref:`zeVirtualMemReserve` matches the starting address it wants. If they
are different then the application may want to create a new larger reservation and remap
the physical memory from the first reservation to this new reservation and free the
old reservation.

.. parsed-literal::

        // Reserve another 1MB of virtual address space that is contiguous with previous reservation.
        void* newptr = (uint8_t*)ptr + reserveSize;
        void* retptr;
        :ref:`zeVirtualMemReserve`\(hContext, newptr, reserveSize, &retptr);

        if (retptr != newptr)
        {
            // Free new reservation as it's not what we want due to incorrect starting address.
            :ref:`zeVirtualMemFree`\(hContext, retptr, reserveSize);

            // Make new larger 2MB reservation and remap physical pages to this.
            size_t pageSize;
            size_t largerAllocationSize = 2097152;
            :ref:`zeVirtualMemQueryPageSize`\(hContext, hDevice, largerAllocationSize, &pageSize);

            // Reserve 2MB of virtual address space.
            size_t largerReserveSize = align(largerAllocationSize, pageSize);

            void* ptr = nullptr;
            :ref:`zeVirtualMemReserve`\(hContext, nullptr, largerReserveSize, &ptr);

            // Remap physical pages from original reservation to our new larger reservation.
            ...

            // Free original reservation that we were trying to grow.
            :ref:`zeVirtualMemFree`\(hContext, ptr, reserveSize);
        }

Physical Memory
~~~~~~~~~~~~~~~

Physical memory is explicitly represented in the API as physical memory objects
that are reservations of physical pages. The application will use :ref:`zePhysicalMemCreate`
to create a physical memory object.

The following pseudo-code demonstrates a basic sequence for creating a physical memory object:

.. parsed-literal::

        // Create 1MB physical memory object
        :ref:`ze-physical-mem-handle-t` hPhysicalAlloc;
        size_t physicalSize = align(allocationSize, pageSize);
        :ref:`ze-physical-mem-desc-t` pmemDesc = {
            :ref:`ZE_STRUCTURE_TYPE_PHYSICAL_MEM_DESC <ze-structure-type-t>`\,
            nullptr,
            0, // flags
            physicalSize // size
        };

        :ref:`zePhysicalMemCreate`\(hContext, hDevice, &pmemDesc, &hPhysicalAlloc);

Reading Physical Memory Properties
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

An application can query properties of a physical memory object using :ref:`zePhysicalMemGetProperties`\.

The following pseudo-code demonstrates querying properties of a physical memory object:

.. parsed-literal::

    // Set up the request for an exportable allocation

    ze_external_memory_export_desc_t export_desc = {
        ZE_STRUCTURE_TYPE_EXTERNAL_MEMORY_EXPORT_DESC,
        nullptr, // pNext
        ZE_EXTERNAL_MEMORY_TYPE_FLAG_OPAQUE_FD
    };

    ze_physical_mem_desc_t alloc_desc = {
    .stype = ZE_STRUCTURE_TYPE_PHYSICAL_MEM_DESC,
    .pNext = &export_desc,
    .flags = 0,
    .size = 1024
    };

    ze_physical_mem_handle_t hPhysicalMemory;

    :ref:`zePhysicalMemCreate`\(hContext, hDevice, &alloc_desc, &hPhysicalMemory)

    // Set up the request to export the external memory handle

    ze_external_memory_export_fd_t export_fd = {
        ZE_STRUCTURE_TYPE_EXTERNAL_MEMORY_EXPORT_FD,
        nullptr, // pNext
        ZE_EXTERNAL_MEMORY_TYPE_FLAG_OPAQUE_FD,
        0 // [out] fd
    };

    // Link the export request into the query

    ze_physical_mem_properties_t physicalMemProperties = {
        ZE_STRUCTURE_TYPE_PHYSICAL_MEM_PROPERTIES
    };

    physicalMemProperties.pNext = &export_fd;

    :ref:`zePhysicalMemGetProperties`\(hContext, hPhysicalMemory, &physicalMemProperties)

    // User sends exportFd.fd to a peer process
    int imported_fd = /\* fd received from peer process \*/;
    // For importing reuse existing structs

    ze_external_memory_import_fd_t import_fd = {

    .stype = ZE_STRUCTURE_TYPE_EXTERNAL_MEMORY_IMPORT_FD,

    .pNext = nullptr,

    .flags = ZE_EXTERNAL_MEMORY_TYPE_FLAG_OPAQUE_FD,

    .fd = imported_fd

    };

    ze_physical_mem_desc_t alloc_desc = {

    .stype = ZE_STRUCTURE_TYPE_PHYSICAL_MEM_DESC,

    .pNext = &import_fd,

    .flags = 0,
    .size = 1024
    };

    :ref:`zePhysicalMemCreate`\(hContext, hDevice, &alloc_desc, &physicalMemImporter);

External Memory IPC with Physical Memory — Export Without Local Mapping
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

An application can share a physical memory object with a peer process using only a file
descriptor obtained via :ref:`zePhysicalMemGetProperties`\, without the exporting process needing
to map the memory itself. The exporting process creates the physical memory object with an
export descriptor, retrieves the file descriptor, and passes it to the peer via an OS IPC
mechanism (e.g. a Unix domain socket). The importing process then reconstructs the physical
memory object and maps it into its own virtual address space.

The following pseudo-code demonstrates export without a local mapping on the exporting side:

.. parsed-literal::

    // === Exporting process ===

    // Allocate a page-aligned physical memory object with export capability
    size_t pageSize;
    size_t allocationSize = 1048576; // 1 MB
    :ref:`zeVirtualMemQueryPageSize`\(hContext, hDevice, allocationSize, &pageSize);
    size_t physicalSize = align(allocationSize, pageSize);

    :ref:`ze-external-memory-export-desc-t` exportDesc = {
        :ref:`ZE_STRUCTURE_TYPE_EXTERNAL_MEMORY_EXPORT_DESC <ze-structure-type-t>`\,
        nullptr,
        :ref:`ZE_EXTERNAL_MEMORY_TYPE_FLAG_OPAQUE_FD <ze-external-memory-type-flags-t>`
    };

    :ref:`ze-physical-mem-desc-t` physMemDesc = {
        :ref:`ZE_STRUCTURE_TYPE_PHYSICAL_MEM_DESC <ze-structure-type-t>`\,
        &exportDesc, // pNext chains the export request
        0,           // flags
        physicalSize
    };

    :ref:`ze-physical-mem-handle-t` hPhysicalMemory;
    :ref:`zePhysicalMemCreate`\(hContext, hDevice, &physMemDesc, &hPhysicalMemory);

    // Query properties to retrieve the exportable file descriptor
    :ref:`ze-external-memory-export-fd-t` exportFd = {
        :ref:`ZE_STRUCTURE_TYPE_EXTERNAL_MEMORY_EXPORT_FD <ze-structure-type-t>`\,
        nullptr,
        :ref:`ZE_EXTERNAL_MEMORY_TYPE_FLAG_OPAQUE_FD <ze-external-memory-type-flags-t>`\,
        0 // [out] fd populated by the driver
    };

    :ref:`ze-physical-mem-properties-t` physMemProps = {
        :ref:`ZE_STRUCTURE_TYPE_PHYSICAL_MEM_PROPERTIES <ze-structure-type-t>`\,
        &exportFd
    };

    :ref:`zePhysicalMemGetProperties`\(hContext, hPhysicalMemory, &physMemProps);
    // exportFd.fd now holds a valid OS file descriptor

    // Transfer exportFd.fd to the peer process via an OS IPC mechanism
    // (e.g. Unix domain socket). No local VA mapping is required on this side.

    // === Importing process ===

    // Reconstruct the physical memory object from the received file descriptor
    int imported_fd = /\* fd received from the exporting process \*/;

    :ref:`ze-external-memory-import-fd-t` importFd = {
        :ref:`ZE_STRUCTURE_TYPE_EXTERNAL_MEMORY_IMPORT_FD <ze-structure-type-t>`\,
        nullptr,
        :ref:`ZE_EXTERNAL_MEMORY_TYPE_FLAG_OPAQUE_FD <ze-external-memory-type-flags-t>`\,
        imported_fd
    };

    :ref:`ze-physical-mem-desc-t` importMemDesc = {
        :ref:`ZE_STRUCTURE_TYPE_PHYSICAL_MEM_DESC <ze-structure-type-t>`\,
        &importFd, // pNext chains the import request
        0,         // flags
        physicalSize
    };

    :ref:`ze-physical-mem-handle-t` hPhysicalMemoryImport;
    :ref:`zePhysicalMemCreate`\(hContext, hDevice, &importMemDesc, &hPhysicalMemoryImport);

    // Map the imported physical memory into this process's virtual address space
    void* importPtr = nullptr;
    :ref:`zeVirtualMemReserve`\(hContext, nullptr, physicalSize, &importPtr);
    :ref:`zeVirtualMemMap`\(hContext, importPtr, physicalSize, hPhysicalMemoryImport, 0,
        :ref:`ZE_MEMORY_ACCESS_ATTRIBUTE_READWRITE <ze-memory-access-attribute-t>`\);

    // The importing process can now access the shared physical pages via importPtr.

External Memory IPC with Physical Memory — Export With Local Mapping
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Alternatively, the exporting process may also map the physical memory into its own virtual
address space before sharing the file descriptor. This allows both the exporting and
importing processes to access the same underlying physical pages concurrently via their
respective virtual address mappings.

The following pseudo-code demonstrates export with an optional local mapping on the
exporting side:

.. parsed-literal::

    // === Exporting process ===

    // Allocate a page-aligned physical memory object with export capability
    size_t pageSize;
    size_t allocationSize = 1048576; // 1 MB
    :ref:`zeVirtualMemQueryPageSize`\(hContext, hDevice, allocationSize, &pageSize);
    size_t physicalSize = align(allocationSize, pageSize);

    :ref:`ze-external-memory-export-desc-t` exportDesc = {
        :ref:`ZE_STRUCTURE_TYPE_EXTERNAL_MEMORY_EXPORT_DESC <ze-structure-type-t>`\,
        nullptr,
        :ref:`ZE_EXTERNAL_MEMORY_TYPE_FLAG_OPAQUE_FD <ze-external-memory-type-flags-t>`
    };

    :ref:`ze-physical-mem-desc-t` physMemDesc = {
        :ref:`ZE_STRUCTURE_TYPE_PHYSICAL_MEM_DESC <ze-structure-type-t>`\,
        &exportDesc, // pNext chains the export request
        0,           // flags
        physicalSize
    };

    :ref:`ze-physical-mem-handle-t` hPhysicalMemory;
    :ref:`zePhysicalMemCreate`\(hContext, hDevice, &physMemDesc, &hPhysicalMemory);

    // Query properties to retrieve the exportable file descriptor
    :ref:`ze-external-memory-export-fd-t` exportFd = {
        :ref:`ZE_STRUCTURE_TYPE_EXTERNAL_MEMORY_EXPORT_FD <ze-structure-type-t>`\,
        nullptr,
        :ref:`ZE_EXTERNAL_MEMORY_TYPE_FLAG_OPAQUE_FD <ze-external-memory-type-flags-t>`\,
        0 // [out] fd populated by the driver
    };

    :ref:`ze-physical-mem-properties-t` physMemProps = {
        :ref:`ZE_STRUCTURE_TYPE_PHYSICAL_MEM_PROPERTIES <ze-structure-type-t>`\,
        &exportFd
    };

    :ref:`zePhysicalMemGetProperties`\(hContext, hPhysicalMemory, &physMemProps);
    // exportFd.fd now holds a valid OS file descriptor

    // Optionally map the physical memory into the exporting process's VA space
    void* exportPtr = nullptr;
    :ref:`zeVirtualMemReserve`\(hContext, nullptr, physicalSize, &exportPtr);
    :ref:`zeVirtualMemMap`\(hContext, exportPtr, physicalSize, hPhysicalMemory, 0,
        :ref:`ZE_MEMORY_ACCESS_ATTRIBUTE_READWRITE <ze-memory-access-attribute-t>`\);

    // Transfer exportFd.fd to the peer process via an OS IPC mechanism
    // (e.g. Unix domain socket). The receiving side gets imported_fd.

    // === Importing process ===

    // Reconstruct the physical memory object from the received file descriptor
    int imported_fd = /\* fd received from the exporting process \*/;

    :ref:`ze-external-memory-import-fd-t` importFd = {
        :ref:`ZE_STRUCTURE_TYPE_EXTERNAL_MEMORY_IMPORT_FD <ze-structure-type-t>`\,
        nullptr,
        :ref:`ZE_EXTERNAL_MEMORY_TYPE_FLAG_OPAQUE_FD <ze-external-memory-type-flags-t>`\,
        imported_fd
    };

    :ref:`ze-physical-mem-desc-t` importMemDesc = {
        :ref:`ZE_STRUCTURE_TYPE_PHYSICAL_MEM_DESC <ze-structure-type-t>`\,
        &importFd, // pNext chains the import request
        0,         // flags
        physicalSize
    };

    :ref:`ze-physical-mem-handle-t` hPhysicalMemoryImport;
    :ref:`zePhysicalMemCreate`\(hContext, hDevice, &importMemDesc, &hPhysicalMemoryImport);

    // Map the imported physical memory into this process's virtual address space
    void* importPtr = nullptr;
    :ref:`zeVirtualMemReserve`\(hContext, nullptr, physicalSize, &importPtr);
    :ref:`zeVirtualMemMap`\(hContext, importPtr, physicalSize, hPhysicalMemoryImport, 0,
        :ref:`ZE_MEMORY_ACCESS_ATTRIBUTE_READWRITE <ze-memory-access-attribute-t>`\);

    // Both processes now access the same underlying physical pages via their
    // respective virtual address mappings (exportPtr and importPtr).


Mapping Virtual Memory Pages
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Reserved virtual memory pages can be mapped to physical memory using :ref:`zeVirtualMemMap`\.
An application can map the entire reserved virtual address range or can sparsely map the
reserved virtual address range using one or more physical memory objects. Once mapped, the
physical pages for a physical memory object can be faulted in for devices that support
on-demand paging. In addition, the residency API can be used to control residency of
these physical pages.

The following pseudo-code demonstrates mapping a 1MB reservation into physical memory:

.. parsed-literal::

        // Map entire 1MB reservation and set access to read/write.
        :ref:`zeVirtualMemMap`\(hContext, ptr, reserveSize, hPhysicalAlloc, 0,
            :ref:`ZE_MEMORY_ACCESS_ATTRIBUTE_READWRITE <ze-memory-access-attribute-t>`\);


Access Attributes
~~~~~~~~~~~~~~~~~
Access attributes can be set for a range of pages when mapping virtual memory
pages with :ref:`zeVirtualMemMap` or with :ref:`zeVirtualMemSetAccessAttribute`\.
In addition, an application can query access attributes for a page aligned
virtual memory range.

.. parsed-literal::

        size_t accessRangeSize;
        :ref:`ze-memory-access-attribute-t` access;
        :ref:`zeVirtualMemGetAccessAttribute`\(hContext, ptr, reserveSize, &access, &accessRangeSize);

        // Expecting entire range to have the same access attribute and it be read/write.
        assert(accessRangeSize == reserveSize);
        assert(access == :ref:`ZE_MEMORY_ACCESS_ATTRIBUTE_READWRITE <ze-memory-access-attribute-t>`\);

Sparse Mappings
~~~~~~~~~~~~~~~

Applications may desire to reserve large virtual address ranges to make available
to its custom allocators. These ranges can be sparsely mapped using one or more physical
memory objects. It is recommended that the application queries the page size for each
suballocation to ensure the implementation can use an optimal page size for the mappings
based on the alignments used for starting address and size used.

The following example makes a 1GB reserved allocation and then makes both 128KB and 8MB sub-allocations.

.. image:: ../images/core_reserved_suballocations.png

.. parsed-literal::

        // Reserve 1GB of virtual address space to manage.
        size_t pageSize;
        size_t allocationSize = 1048576000;
        :ref:`zeVirtualMemQueryPageSize`\(hContext, hDevice, allocationSize, &pageSize);

        size_t reserveSize = align(allocationSize, pageSize);

        void* ptr = nullptr;
        :ref:`zeVirtualMemReserve`\(hContext, nullptr, reserveSize, &ptr);

        ...

        // Sub-allocate 128KB of our 1GB allocation.
        size_t subAllocSize = 131072;
        :ref:`zeVirtualMemQueryPageSize`\(hContext, hDevice, subAllocSize, &pageSize);

        // Create physical memory object for our 128KB sub-allocation.
        size_t subAllocAlignedSize = align(subAllocSize, pageSize);
        :ref:`ze-physical-mem-desc-t` pmemDesc = {
            :ref:`ZE_STRUCTURE_TYPE_PHYSICAL_MEM_DESC <ze-structure-type-t>`\,
            nullptr,
            0, // flags
            subAllocAlignedSize // size
        };
        :ref:`ze-physical-mem-handle-t` hPhysicalAlloc;
        :ref:`zePhysicalMemCreate`\(hContext, hDevice, &pmemDesc, &hPhysicalAlloc);

        // Find suitable 128KB sub-allocation that matches page alignments.
        ...

        :ref:`zeVirtualMemMap`\(hContext, subAllocPtr, subAllocAlignedSize, hPhysicalAlloc, 0,
            :ref:`ZE_MEMORY_ACCESS_ATTRIBUTE_READWRITE <ze-memory-access-attribute-t>`\);

        ...

        // Sub-allocate 8MB of our 1GB allocation.
        size_t subAllocDiffSize = 8388608;
        :ref:`zeVirtualMemQueryPageSize`\(hContext, hDevice, subAllocDiffSize, &pageSize);
        ...

.. _Images:

Images
------

An image is used to store multi-dimensional and format-defined memory.
An image's contents may be stored in an implementation-specific encoding
and layout in memory for optimal device access
(e.g., tile swizzle patterns, lossless compression, etc.).
There is no support for direct Host access to an image's content.
However, when an image is copied to a Host-accessible memory allocation,
its contents will be implicitly decoded to be implementation-independent.

.. parsed-literal::

       // Specify single component FLOAT32 format
       :ref:`ze-image-format-t` format = {
           :ref:`ZE_IMAGE_FORMAT_LAYOUT_32 <ze-image-format-layout-t>`\, :ref:`ZE_IMAGE_FORMAT_TYPE_FLOAT <ze-image-format-type-t>`\,
           :ref:`ZE_IMAGE_FORMAT_SWIZZLE_R <ze-image-format-swizzle-t>`\, :ref:`ZE_IMAGE_FORMAT_SWIZZLE_0 <ze-image-format-swizzle-t>`\, :ref:`ZE_IMAGE_FORMAT_SWIZZLE_0 <ze-image-format-swizzle-t>`\, :ref:`ZE_IMAGE_FORMAT_SWIZZLE_1 <ze-image-format-swizzle-t>`
       };

       :ref:`ze-image-desc-t` imageDesc = {
           :ref:`ZE_STRUCTURE_TYPE_IMAGE_DESC <ze-structure-type-t>`\,
           nullptr,
           0, // read-only
           :ref:`ZE_IMAGE_TYPE_2D <ze-image-type-t>`\,
           format,
           128, 128, 0, 0, 0
       };
       :ref:`ze-image-handle-t` hImage;
       :ref:`zeImageCreate`\(hContext, hDevice, &imageDesc, &hImage);

       // upload contents from host pointer
       :ref:`zeCommandListAppendImageCopyFromMemory`\(hCommandList, hImage, nullptr, pImageData, nullptr, 0, nullptr);
       ...

A format descriptor is a combination of a format layout, type, and a swizzle.
The format layout describes the number of components and their corresponding bit
widths. The type describes the data type for all of these components with some
exceptions that are described below. The swizzles associate how the image
components are mapped into XYZW/RGBA channels of the kernel. It is allowed
to replicate components into the channels.

The following table describes which types are required for each layout.

+---------------+-------------+-------------+-------------+-------------+-------------+
| Format layout | UINT        | SINT        | UNORM       | SNORM       | FLOAT       |
+===============+=============+=============+=============+=============+=============+
| 8             | Required    | Required    | Required    | Required    | Unsupported |
+---------------+-------------+-------------+-------------+-------------+-------------+
| 8_8           | Required    | Required    | Required    | Required    | Unsupported |
+---------------+-------------+-------------+-------------+-------------+-------------+
| 8_8_8_8       | Required    | Required    | Required    | Required    | Unsupported |
+---------------+-------------+-------------+-------------+-------------+-------------+
| 16            | Required    | Required    | Required    | Required    | Required    |
+---------------+-------------+-------------+-------------+-------------+-------------+
| 16_16         | Required    | Required    | Required    | Required    | Required    |
+---------------+-------------+-------------+-------------+-------------+-------------+
| 16_16_16_16   | Required    | Required    | Required    | Required    | Required    |
+---------------+-------------+-------------+-------------+-------------+-------------+
| 32            | Required    | Required    | Required    | Required    | Required    |
+---------------+-------------+-------------+-------------+-------------+-------------+
| 32_32         | Required    | Required    | Required    | Required    | Required    |
+---------------+-------------+-------------+-------------+-------------+-------------+
| 32_32_32_32   | Required    | Required    | Required    | Required    | Required    |
+---------------+-------------+-------------+-------------+-------------+-------------+
| 10_10_10_2    | Required    | Required    | Required    | Required    | Required    |
+---------------+-------------+-------------+-------------+-------------+-------------+
| 11_11_10      | Unsupported | Unsupported | Unsupported | Unsupported | Required    |
+---------------+-------------+-------------+-------------+-------------+-------------+
| 5_6_5         | Unsupported | Unsupported | Required    | Unsupported | Unsupported |
+---------------+-------------+-------------+-------------+-------------+-------------+
| 5_5_5_1       | Unsupported | Unsupported | Required    | Unsupported | Unsupported |
+---------------+-------------+-------------+-------------+-------------+-------------+
| 4_4_4_4       | Unsupported | Unsupported | Required    | Unsupported | Unsupported |
+---------------+-------------+-------------+-------------+-------------+-------------+

Device Cache Settings
---------------------

There are two methods for device and kernel cache control:

1. Cache Size Configuration: Ability to configure larger size for SLM vs Data per Kernel instance.
2. Runtime Hint/preference for application to allow access to be Cached or not in Device Caches. For GPU device this is provided via two ways:

       - During Image creation via Flag
       - Kernel instruction

The following pseudo-code demonstrates a basic sequence for Cache size
configuration:

.. parsed-literal::

       // Configure cache to support larger SLM
       // Note: The cache setting is applied to each kernel.
       :ref:`zeKernelSetCacheConfig`\(hKernel, :ref:`ZE_CACHE_CONFIG_FLAG_LARGE_SLM <ze-cache-config-flags-t>`\);


.. _external-memory:

External Memory Import and Export
---------------------------------

External memory handles may be imported from other APIs, or exported for use in other APIs.
Importing and exporting external memory is an optional feature.
Devices may describe the types of external memory handles they support using :ref:`zeDeviceGetExternalMemoryProperties`\.

Importing and exporting external memory is supported for device and host memory allocations and images.

The following pseudo-code demonstrates how to allocate and export an external memory handle for a device memory allocation as a Linux dma_buf:

.. parsed-literal::

        // Set up the request for an exportable allocation
        :ref:`ze-external-memory-export-desc-t` export_desc = {
            :ref:`ZE_STRUCTURE_TYPE_EXTERNAL_MEMORY_EXPORT_DESC <ze-structure-type-t>`\,
            nullptr, // pNext
            :ref:`ZE_EXTERNAL_MEMORY_TYPE_FLAG_DMA_BUF <ze-external-memory-type-flags-t>`
        };

        // Link the request into the allocation descriptor and allocate
        alloc_desc.pNext = &export_desc;
        :ref:`zeMemAllocDevice`\(hContext, &alloc_desc, size, alignment, hDevice, &ptr);

        ...

        // Set up the request to export the external memory handle
        :ref:`ze-external-memory-export-fd-t` export_fd = {
            :ref:`ZE_STRUCTURE_TYPE_EXTERNAL_MEMORY_EXPORT_FD <ze-structure-type-t>`\,
            nullptr, // pNext
            :ref:`ZE_EXTERNAL_MEMORY_TYPE_FLAG_OPAQUE_FD <ze-external-memory-type-flags-t>`\,
            0 // [out] fd
        };

        // Link the export request into the query
        alloc_props.pNext = &export_fd;
        :ref:`zeMemGetAllocProperties`\(hContext, ptr, &alloc_props, nullptr);

The following pseudo-code demonstrates how to import a Linux dma_buf as an external memory handle for a device memory allocation:

.. parsed-literal::

        // Set up the request to import the external memory handle
        :ref:`ze-external-memory-import-fd-t` import_fd = {
            :ref:`ZE_STRUCTURE_TYPE_EXTERNAL_MEMORY_IMPORT_FD <ze-structure-type-t>`\,
            nullptr, // pNext
            :ref:`ZE_EXTERNAL_MEMORY_TYPE_FLAG_DMA_BUF <ze-external-memory-type-flags-t>`\,
            fd
        };

        // Link the request into the allocation descriptor and allocate
        alloc_desc.pNext = &import_fd;
        :ref:`zeMemAllocDevice`\(hContext, &alloc_desc, size, alignment, hDevice, &ptr);

The following pseudo-code demonstrates how to import a Linux dma_buf as an external memory handle for :ref:`Images`:

.. parsed-literal::

        // Set up the request to import the external memory handle
        :ref:`ze-external-memory-import-fd-t` import_fd = {
            :ref:`ZE_STRUCTURE_TYPE_EXTERNAL_MEMORY_IMPORT_FD <ze-structure-type-t>`\,
            nullptr, // pNext
            :ref:`ZE_EXTERNAL_MEMORY_TYPE_FLAG_DMA_BUF <ze-external-memory-type-flags-t>`\,
            fd
        };

        // Link the request into the allocation descriptor and allocate
        image_desc.pNext = &import_fd; // extend ze_image_desc_t

        // Setup matching image properties for imported image.
        image_desc.width = import_width;
        ...

        :ref:`zeImageCreate`\(hContext, hDevice, &image_desc, &hImage);

The following pseudo-code demonstrates how to import a Linux dma_buf as an external memory handle for Physical Memory:

.. parsed-literal::

        // Set up the request to import the external memory handle
        :ref:`ze-external-memory-import-fd-t` import_fd = {
            :ref:`ZE_STRUCTURE_TYPE_EXTERNAL_MEMORY_IMPORT_FD <ze-structure-type-t>`\,
            nullptr, // pNext
            :ref:`ZE_EXTERNAL_MEMORY_TYPE_FLAG_DMA_BUF <ze-external-memory-type-flags-t>`\,
            fd
        };

        ze_physical_mem_desc_t allocDesc = {
        .stype = ZE_STRUCTURE_TYPE_PHYSICAL_MEM_DESC,
        .pNext = &import_fd,
        .flags = 0,
        .size = 1024
        };

        :ref:`zePhysicalMemCreate`\(hContext, hDevice, &allocDesc, &physicalMemImporter);

Command Queues and Command Lists
================================

The following are the motivations for separating a command queue from a command list:

- Command queues are mostly associated with physical device properties, such as the number of input streams.
- Command queues provide (near) zero-latency access to the device.
- Command lists are mostly associated with Host threads for simultaneous construction.
- Command list construction can occur independently of command queue submission.

The following diagram illustrates the hierarchy of command lists and command queues to the device:

.. image:: ../images/core_queue.png

Command Queue Groups
--------------------

A command queue group represents a physical input stream, which represents one or more physical device engines.


Discovery
~~~~~~~~~

- The number and properties of command queue groups is queried by using :ref:`zeDeviceGetCommandQueueGroupProperties`\.
- The number of physical engines within a group is queried from :ref:`ze-command-queue-group-properties-t`\.numQueues.
- The types of commands supported by the group is queried from :ref:`ze-command-queue-group-properties-t`\.flags.
- For example, if a command list is meant to be submitted to a copy-only engine,
  then it must be created using a command queue group ordinal with
  :ref:`ZE_COMMAND_QUEUE_GROUP_PROPERTY_FLAG_COPY <ze-command-queue-group-property-flags-t>` set and :ref:`ZE_COMMAND_QUEUE_GROUP_PROPERTY_FLAG_COMPUTE <ze-command-queue-group-property-flags-t>` not set,
  and submitted to a command queue created using the same ordinal.

The following pseudo-code demonstrates a basic sequence for discovery of command queue groups:

.. parsed-literal::

    // Discover all command queue groups
    uint32_t cmdqueueGroupCount = 0;
    :ref:`zeDeviceGetCommandQueueGroupProperties`\(hDevice, &cmdqueueGroupCount, nullptr);

    :ref:`ze-command-queue-group-properties-t`\* cmdqueueGroupProperties = (:ref:`ze-command-queue-group-properties-t`\*)
        allocate(cmdqueueGroupCount * sizeof(:ref:`ze-command-queue-group-properties-t`\));
    cmdqueueGroupProperties[ i ].stype = :ref:`ZE_STRUCTURE_TYPE_COMMAND_QUEUE_GROUP_PROPERTIES <ze-structure-type-t>`\;
    cmdqueueGroupProperties[ i ].pNext = nullptr;
    :ref:`zeDeviceGetCommandQueueGroupProperties`\(hDevice, &cmdqueueGroupCount, cmdqueueGroupProperties);


    // Find a command queue type that support compute
    uint32_t computeQueueGroupOrdinal = cmdqueueGroupCount;
    for( uint32_t i = 0; i < cmdqueueGroupCount; ++i ) {
        if( cmdqueueGroupProperties[ i ].flags & :ref:`ZE_COMMAND_QUEUE_GROUP_PROPERTY_FLAG_COMPUTE <ze-command-queue-group-property-flags-t>` ) {
            computeQueueGroupOrdinal = i;
            break;
        }
    }

    if(computeQueueGroupOrdinal == cmdqueueGroupCount)
        return; // no compute queues found


Command Queues
--------------

A command queue represents a logical input stream to the device, tied to a physical input stream.

Creation
~~~~~~~~

- At creation time, the command queue is explicitly bound to a command queue group via its ordinal.
- Multiple command queues may be created that use the same command queue group. For example,
  an application may create a command queue per Host thread with different scheduling priorities.
- Multiple command queues created for the same command queue group on the same context,
  may also share the same physical hardware context.
- The maximum number of command queues an application can create is limited by device-specific
  resources; e.g., the maximum number of logical hardware contexts supported by the device.
  This can be queried from :ref:`ze-device-properties-t`\.maxHardwareContexts.
- The physical engine within a command queue group on which a command queue executes is virtualized
  via its index, limited by the number of physical engines of the type of the command queue group,
  i.e. :ref:`ze-command-queue-group-properties-t`\.numQueues.
- The command queue index provides a mechanism for an application to indicate which command queues
  can execute concurrently (different indices).
- Command queues that do not share the same index may launch and execute concurrently.
- Command queues that share the same index launch sequentially but may execute concurrently.
- All command lists executed on a command queue are guaranteed to **only** execute on an engine from the
  command queue group to which it is assigned; e.g., copy commands in a compute command list / queue will
  execute via the compute engine, not the copy engine.
- There is no guarantee that command lists submitted to command queues with different indices will execute concurrently,
  only a possibility that they might execute concurrently.

The following pseudo-code demonstrates a basic sequence for creation of command queues:

.. parsed-literal::

    // Create a command queue
    :ref:`ze-command-queue-desc-t` commandQueueDesc = {
        :ref:`ZE_STRUCTURE_TYPE_COMMAND_QUEUE_DESC <ze-structure-type-t>`\,
        nullptr,
        computeQueueGroupOrdinal,
        0, // index
        0, // flags
        :ref:`ZE_COMMAND_QUEUE_MODE_DEFAULT <ze-command-queue-mode-t>`\,
        :ref:`ZE_COMMAND_QUEUE_PRIORITY_NORMAL <ze-command-queue-priority-t>`
    };
    :ref:`ze-command-queue-handle-t` hCommandQueue;
    :ref:`zeCommandQueueCreate`\(hContext, hDevice, &commandQueueDesc, &hCommandQueue);
    ...

Execution
~~~~~~~~~

- Command lists submitted to a command queue are **immediately** submitted to the device for execution.
- Submitting multiple commands lists in a single submission allows an implementation the opportunity to optimize across command lists.
- Command queue submission is free-threaded, allowing multiple Host threads to share the same command queue.
- If multiple Host threads enter the same command queue simultaneously, then execution order is undefined.
- Command lists can only be executed on a command queue with an identical command queue group ordinal.


Destruction
~~~~~~~~~~~

- The application is responsible for making sure the device is not currently
  executing from a command queue before it is deleted. This is
  typically done by tracking command queue fences, but may also be
  handled by calling :ref:`zeCommandQueueSynchronize`\.

Command Lists
-------------

A command list represents a sequence of commands for execution on a command queue.

.. _creation-1:

Creation
~~~~~~~~

- A command list is created for a device to allow device-specific appending of commands.
- A command list is created for execution on a specific type of command queue, specified using
  the command queue group ordinal.
- A command list can be copied to create another command list. The application may use this
  to copy a command list for use on a different device.

Appending
~~~~~~~~~

- There is no implicit binding of command lists to Host threads. Therefore, an
  application may share a command list handle across multiple Host threads. However,
  the application is responsible for ensuring that multiple Host threads do not access
  the same command list simultaneously.
- By default, commands are started in the same order in which they are appended.
  However, an application may allow the driver to optimize the ordering by using
  :ref:`ZE_COMMAND_LIST_FLAG_RELAXED_ORDERING <ze-command-list-flags-t>`\. Reordering is guaranteed to only occur
  between barriers and synchronization primitives.
- By default, commands submitted to a command list are optimized for execution by
  balancing both device throughput and Host latency.
- For very low-level latency usage-models, applications should use immediate command lists.
- For usage-models where maximum throughput is desired, applications should
  use :ref:`ZE_COMMAND_LIST_FLAG_MAXIMIZE_THROUGHPUT <ze-command-list-flags-t>`\. This flag will indicate to the driver
  it may perform additional device-specific optimizations.

The following pseudo-code demonstrates a basic sequence for creation of command lists:

.. parsed-literal::

       // Create a command list
       :ref:`ze-command-list-desc-t` commandListDesc = {
           :ref:`ZE_STRUCTURE_TYPE_COMMAND_LIST_DESC <ze-structure-type-t>`\,
           nullptr,
           computeQueueGroupOrdinal,
           0 // flags
       };
       :ref:`ze-command-list-handle-t` hCommandList;
       :ref:`zeCommandListCreate`\(hContext, hDevice, &commandListDesc, &hCommandList);
       ...

Submission
~~~~~~~~~~

- There is no implicit association between a command list and a command queue.
  Therefore, a command list may be submitted to any or multiple command queues.
- By definition, a command list cannot be executed concurrently on multiple command queues.
- The application is responsible for calling close before submission to a command queue.
- Command lists do not inherit state from other command lists executed on the same
  command queue.  i.e. each command list begins execution in its own default state.
- A command list may be submitted multiple times.  It is up to the application to ensure
  that the command list can be executed multiple times.
  For example, events must be explicitly reset prior to re-execution.

The following pseudo-code demonstrates submission of commands to a command queue, via a command list:

.. parsed-literal::

       ...
       // finished appending commands (typically done on another thread)
       :ref:`zeCommandListClose`\(hCommandList);

       // Execute command list in command queue
       :ref:`zeCommandQueueExecuteCommandLists`\(hCommandQueue, 1, &hCommandList, nullptr);

       // synchronize host and device
       :ref:`zeCommandQueueSynchronize`\(hCommandQueue, UINT64_MAX);

       // Reset (recycle) command list for new commands
       :ref:`zeCommandListReset`\(hCommandList);
       ...

Submission of a command list to an immediate command list
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- An immediate command list can also execute a command list.
- By definition, a command list cannot be executed concurrently on multiple immediate command lists.
- A command list may be submitted multiple times.  It is up to the application to ensure
  that the command list can be executed multiple times.
- Execution on an immediate command list can use an event to signal completion instead of a fence.
- Execution on an immediate command list can use multiple events to wait on before starting
  execution of a command list.

The following pseudo-code demonstrates executing a command list on an immediate command list:

.. parsed-literal::

       ...
       // finished appending commands
       :ref:`zeCommandListClose`\(hCommandList);

       // Execute command list on an immediate command list
       :ref:`zeCommandListImmediateAppendCommandListsWithParameters`\(hImmediateCommandList, 1, &hCommandList, nullptr, nullptr, 0, nullptr);

       // synchronize host and device
       :ref:`zeCommandListHostSynchronize`\(hImmediateCommandList, UINT64_MAX);

       // Reset (recycle) command list for new commands
       :ref:`zeCommandListReset`\(hCommandList);
       ...

Recycling
~~~~~~~~~

- A command list may be recycled to avoid the overhead of frequent creation and destruction.
- The application is responsible for making sure the device is not currently
  executing from a command list before it is reset. This should be
  handled by tracking a completion event associated with the command list.
- The application is responsible for making sure the device is not currently
  executing from a command list before it is deleted. This should be
  handled by tracking a completion event associated with the command list.

Low-Latency Immediate Command Lists
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

A special type of command list can be used for very low-latency submission usage-models.

- An immediate command list is both a command list and an implicit command queue.
- An immediate command list is created using a command queue descriptor.
- Commands appended into an immediate command list are immediately executed on the device.
- Commands appended into an immediate command list may execute synchronously, by blocking until the command is complete.
- An immediate command list is not required to be closed or reset. However, usage will be honored, and expected behaviors will be followed.
- Some implementations may associate immediate command lists created with the same ordinal and index with the same hardware queue.
  In that case, :ref:`zeCommandListHostSynchronize` on one of these command lists may also wait for commands appended to the
  other command lists before the last command appended to this command list, and may return :ref:`ZE_RESULT_NOT_READY <ze-result-t>`
  while those commands are not complete.

The following pseudo-code demonstrates a basic sequence for creation and usage of immediate command lists:

.. parsed-literal::

       // Create an immediate command list
       :ref:`ze-command-queue-desc-t` commandQueueDesc = {
           :ref:`ZE_STRUCTURE_TYPE_COMMAND_QUEUE_DESC <ze-structure-type-t>`\,
           nullptr,
           computeQueueGroupOrdinal,
           0, // index
           0, // flags
           :ref:`ZE_COMMAND_QUEUE_MODE_DEFAULT <ze-command-queue-mode-t>`\,
           :ref:`ZE_COMMAND_QUEUE_PRIORITY_NORMAL <ze-command-queue-priority-t>`
       };
       :ref:`ze-command-list-handle-t` hCommandList;
       :ref:`zeCommandListCreateImmediate`\(hContext, hDevice, &commandQueueDesc, &hCommandList);

       // Immediately submit a kernel to the device
       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel, &launchArgs, nullptr, 0, nullptr);
       ...

Appending kernels with additional parameters
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- New function is added to pass extra parameters when appending the kernel.
- New parameters can be passed from extension and be vendor specific.
- This function will allow to pass cooperative kernel using dedicated descriptor.
- Multiple additional parameters can be passed as a linked list of descriptors.
- If additional parameter or any combination is not supported, driver can return an error.

The following pseudo-code demonstrates appending both regular and cooperative kernels

.. parsed-literal::

       // existing command list
       :ref:`ze-command-list-handle-t` hCommandList;

       // When appending regular kernel, just pass null pointer to extension argument
       void \*pNext = nullptr;
       :ref:`zeCommandListAppendLaunchKernelWithParameters`\(hCommandList, hKernel, &launchArgs, pNext, nullptr, 0, nullptr);

       // When appending cooperative kernel create cooperative descriptor
       :ref:`ze-command-list-append-launch-kernel-param-cooperative-desc-t` cooperativeDesc = {
           :ref:`ZE_STRUCTURE_TYPE_COMMAND_LIST_APPEND_PARAM_COOPERATIVE_DESC <ze-structure-type-t>`\,
           nullptr,
           true
       };
       void \*pNext = &cooperativeDesc;
       :ref:`zeCommandListAppendLaunchKernelWithParameters`\(hCommandList, hKernel, &launchArgs, pNext, nullptr, 0, nullptr);
       ...

Appending kernels with arguments
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- New function is added to pass group size, arguments and additional extensions when appending the kernel.
- Kernel object state is updated with new work group size and new arguments, as if separate :ref:`zeKernelSetGroupSize` and :ref:`zeKernelSetArgumentValue` functions were called.
- Kernel arguments are passed as a pointer list where each argument represents a pointer to the argument value on specific index.
- All kernel arguments must be provided.
- If argument is SLM (size), then SLM size in bytes for this resource is provided under pointer on specific index and its type is size_t.
- If argument is an immediate type (i.e. structure, non pointer type), then values under pointer must contain full size of immediate type.
- Additional extensions can be passed from extension and be vendor specific.
- Multiple additional extensions can be passed as a linked list of descriptors.
- If additional extension or any combination is not supported, driver must return an error.

The following pseudo-code demonstrates appending kernel with pointer, SLM and immediate type arguments

.. parsed-literal::

        // kernel signature
        __kernel void foo(__global unsigned int \*dstBuff, __local unsigned int \*localArray, unsigned int addValue);

        // existing command list
        :ref:`ze-command-list-handle-t` hCommandList;

        // existing kernel
        :ref:`ze-command-list-handle-t` hKernel;

        // output buffer
        void \*dstBuff;

        // SLM sizes for array
        size_t localArraySizeInBytes;

        // immediate arg
        unsigned int addValue;

        void \*args[] = { &dstBuff, &localArraySizeInBytes, &addValue};
        :ref:`ze-group-count-t` groupCounts = {1,2,3};
        :ref:`ze-group-size-t` groupSizes = {1,2,3};
        :ref:`zeCommandListAppendLaunchKernelWithArguments`\(hCommandList, hKernel, groupCounts, groupSizes, args, nullptr, nullptr, 0, nullptr);

       ...

Appending Host Functions
~~~~~~~~~~~~~~~~~~~~~~~~

Host functions enable inserting host-side function calls into a command list.
When the device reaches a host function entry during command list execution, it invokes the specified callback on the host before proceeding with subsequent commands.
The runtime invokes the callback on the host asynchronously with respect to API calls.

.. note::
    - The host function callback must match the `pfnHostFunction` parameter type accepted by :ref:`zeCommandListAppendHostFunction`\.
    - The host function must **not** call any Level Zero API functions.
    - The host function may access USM shared and USM host allocations.
    - In contrast to event-based synchronization - where the application must call :ref:`zeEventHostSynchronize` and block its own thread until the device reaches that point - a host function lets the runtime invoke the host-side work asynchronously, without blocking any application thread.

The following example demonstrates a simplified producer-consumer pattern using an in-order immediate
command list for image processing. A kernel processes each frame on the GPU, and a host
function notifies a consumer thread that the frame is ready. The consumer thread can begin
displaying or saving the frame while the GPU is already processing the next one:

.. parsed-literal::

        // Host function - signals consumer thread
        void ZE_CALLBACK_CONV onFrameReady(void* pUserData)
        {
            FrameContext* frame = static_cast<FrameContext*>(pUserData);
            frame->ready = true;
            signalConsumer(frame);
        }

        // ...
        // Create in-order immediate command list
        // Create consumer thread that waits for frames

        for (int i = 0; i < nFrames; i++) {
            // GPU processes frame i
            :ref:`zeCommandListAppendLaunchKernel`\(hImmCmdList, hKernel, &launchArgs[i], nullptr, 0, nullptr);

            // Host function notifies consumer thread that frame i is ready
            :ref:`zeCommandListAppendHostFunction`\(hImmCmdList, onFrameReady, &frames[i], nullptr, nullptr, 0, nullptr);
        }

        // Wait for all GPU work to complete
        :ref:`zeCommandListHostSynchronize`\(hImmCmdList, UINT64_MAX);

Synchronization Primitives
==========================

There are two types of synchronization primitives:

1. Fences_ - used to communicate to the host that command queue execution has completed.
2. Events_ - used as fine-grain host-to-device, device-to-host or device-to-device execution and memory dependencies.

The following are the motivations for separating the different types of synchronization primitives:

- Allows device-specific optimizations for certain types of primitives:

    + Fences may share device memory with all other fences within the same command queue.
    + Events may be implemented using pipelined operations as part of the program execution.
    + Fences are implicit, coarse-grain execution and memory barriers.
    + Events optionally cause fine-grain execution and memory barriers.

- Allows distinction on which type of primitive may be shared across devices.

Generally. Events are generic synchronization primitives that can be used across many different usage-models, including those of fences.
However, this generality comes with some cost in memory overhead and efficiency.

.. _Fences:

Fences
------

A fence is a heavyweight synchronization primitive used to communicate to the host that command list execution has completed.

- A fence is associated with a single command queue.
- A fence can only be signaled from a device's command queue (e.g. between execution of command lists) and can only be waited upon from the host.
- A fence guarantees both execution completion and memory coherency, across the device and host, prior to being signaled.
- A fence only has two states: not signaled and signaled.
- A fence doesn't implicitly reset. Signaling a signaled fence (or resetting an unsignaled fence) is valid and has no effect on the state of the fence.
- A fence can only be reset from the Host.
- A fence cannot be shared across processes.

The following pseudo-code demonstrates a sequence for creation, submission and querying of a fence:

.. parsed-literal::

       // Create fence
       :ref:`ze-fence-desc-t` fenceDesc = {
           :ref:`ZE_STRUCTURE_TYPE_FENCE_DESC <ze-structure-type-t>`\,
           nullptr,
           0 // flags
       };
       :ref:`ze-fence-handle-t` hFence;
       :ref:`zeFenceCreate`\(hCommandQueue, &fenceDesc, &hFence);

       // Execute a command list with a signal of the fence
       :ref:`zeCommandQueueExecuteCommandLists`\(hCommandQueue, 1, &hCommandList, hFence);

       // Wait for fence to be signaled
       :ref:`zeFenceHostSynchronize`\(hFence, UINT64_MAX);
       :ref:`zeFenceReset`\(hFence);
       ...

The primary usage model for fences is to notify the Host when a command list has finished execution to allow:

- Recycling of memory and images
- Recycling of command lists
- Recycling of other synchronization primitives
- Explicit memory residency.

The following diagram illustrates fences signaled after command lists on execution:

.. image:: ../images/core_fence.png

.. _Events:

Events
------

An event is used to communicate fine-grain host-to-device, device-to-host or device-to-device dependencies have completed.

- An event can be:

    + Signaled from within a device's command list and waited upon within the same command list
    + Signaled from within a device's command list and waited upon from the host, another command queue or another device
    + Signaled from the host, and waited upon from within a device's command list.

- An event only has two states: not signaled and signaled.
- An event doesn't implicitly reset. Signaling a signaled event (or resetting an unsignaled event) is valid and has no effect on the state of the event.
- An event can be explicitly reset from the Host or device.
- An event can be appended into multiple command lists simultaneously.
- An event can be shared across devices and processes.
- An event can invoke an execution and/or memory barrier; which should be used sparingly to avoid device underutilization.
- There are no protections against events causing deadlocks, such as circular waits scenarios.

    + These problems are left to the application to avoid.

- An event intended to be signaled by the host, another command queue or another device after command list submission to a command queue may prevent subsequent forward progress within the command queue itself.

    + This can create bubbles in the pipeline or deadlock situations if not correctly scheduled.

An event pool is used for creation of individual events:

- An event pool reduces the cost of creating multiple events by allowing underlying device allocations to be shared by events with the same properties
- An event pool can be shared via :ref:`inter-process-communication`; allowing sharing blocks of events rather than sharing each individual event

The following pseudo-code demonstrates a sequence for creation and submission of an event:

.. parsed-literal::

       // Create event pool
       :ref:`ze-event-pool-desc-t` eventPoolDesc = {
           :ref:`ZE_STRUCTURE_TYPE_EVENT_POOL_DESC <ze-structure-type-t>`\,
           nullptr,
           :ref:`ZE_EVENT_POOL_FLAG_HOST_VISIBLE <ze-event-pool-flags-t>`\, // all events in pool are visible to Host
           1 // count
       };
       :ref:`ze-event-pool-handle-t` hEventPool;
       :ref:`zeEventPoolCreate`\(hContext, &eventPoolDesc, 0, nullptr, &hEventPool);

       :ref:`ze-event-desc-t` eventDesc = {
           :ref:`ZE_STRUCTURE_TYPE_EVENT_DESC <ze-structure-type-t>`\,
           nullptr,
           0, // index
           0, // no additional memory/cache coherency required on signal
           :ref:`ZE_EVENT_SCOPE_FLAG_HOST <ze-event-scope-flags-t>`  // ensure memory coherency across device and Host after event completes
       };
       :ref:`ze-event-handle-t` hEvent;
       :ref:`zeEventCreate`\(hEventPool, &eventDesc, &hEvent);

       // Append a signal of an event into the command list after the kernel executes
       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel1, &launchArgs, hEvent, 0, nullptr);

       // Execute the command list with the signal
       :ref:`zeCommandQueueExecuteCommandLists`\(hCommandQueue, 1, &hCommandList, nullptr);

       // Wait on event to complete
       :ref:`zeEventHostSynchronize`\(hEvent, 0);
       ...

The following diagram illustrates a dependency between command lists using events:

.. image:: ../images/core_event.png

Kernel Timestamp Events
~~~~~~~~~~~~~~~~~~~~~~~

A kernel timestamp event is a special type of event that records device timestamps at the start and end of the execution of kernels. The primary motivation for kernel timestamps is to provide a duration of execution.  For consistency and orthogonality, kernel timestamps are also supported for non-kernel operations. Kernel timestamps execute along a device timeline but because of limited range may wrap unexpectedly. Because of this, the temporal order of two kernel timestamps shouldn't be inferred despite coincidental START/END values.
Timestamps from :ref:`zeCommandListAppendWriteGlobalTimestamp` and kernel timestamp events should not be inferred as equivalent even if reported within identical ranges.
timestampValidBits and kernelTimestampValidBits members of :ref:`ze-device-properties-t`\, must be used to determine the maximum value of the respective timestamps to detect roll over.

- The duration of a kernel timestamp for :ref:`zeCommandListAppendSignalEvent` and :ref:`zeEventHostSignal` is undefined. However, for consistency and orthogonality the event will report correctly as signaled when used by other event API functionality.
- A kernel timestamp event result can be queried using either :ref:`zeEventQueryKernelTimestamp` or :ref:`zeCommandListAppendQueryKernelTimestamps`
- The :ref:`ze-kernel-timestamp-result-t` contains both the per-context and global timestamp values at the start and end of the kernel's execution
- The application must detect and handle timestamp roll over when calculating execution time.The kernelTimestampValidBits must be used to determine the maximum value of the timestamp to detect roll over.

.. parsed-literal::

       // Note: :ref:`ZE_STRUCTURE_TYPE_DEVICE_PROPERTIES <ze-structure-type-t>` is deprecated since 1.17 for timer resolution queries.
       // Use :ref:`ZE_STRUCTURE_TYPE_DEVICE_PROPERTIES_1_2 <ze-structure-type-t>` to obtain timerResolution in cycles/sec.
       :ref:`ze-device-properties-t` deviceProperties {};
       deviceProperties.stype = :ref:`ZE_STRUCTURE_TYPE_DEVICE_PROPERTIES_1_2 <ze-structure-type-t>`\;
       :ref:`zeDeviceGetProperties`\(hDevice, &deviceProperties);

       // timerResolution is the timer frequency in cycles/sec (Hz) when
       // stype == :ref:`ZE_STRUCTURE_TYPE_DEVICE_PROPERTIES_1_2 <ze-structure-type-t>`\.
       // Build a mask of kernelTimestampValidBits ones, used to detect counter roll over.
       // (Avoid ~(-1L << bits): shifting a signed value is undefined behavior, and
       //  `long` is only 32 bits on some platforms, e.g. Windows.)
       const uint64_t timestampMaxValue = ( deviceProperties.kernelTimestampValidBits >= 64 )
           ? ~(uint64_t)0
           : ( (uint64_t)1 << deviceProperties.kernelTimestampValidBits ) - 1;

       // Create event pool
       :ref:`ze-event-pool-desc-t` tsEventPoolDesc = {
           :ref:`ZE_STRUCTURE_TYPE_EVENT_POOL_DESC <ze-structure-type-t>`\,
           nullptr,
           :ref:`ZE_EVENT_POOL_FLAG_KERNEL_TIMESTAMP <ze-event-pool-flags-t>`\, // all events in pool are kernel timestamps
           1 // count
       };
       :ref:`ze-event-pool-handle-t` hTSEventPool;
       :ref:`zeEventPoolCreate`\(hContext, &tsEventPoolDesc, 0, nullptr, &hTSEventPool);

       :ref:`ze-event-desc-t` tsEventDesc = {
           :ref:`ZE_STRUCTURE_TYPE_EVENT_DESC <ze-structure-type-t>`\,
           nullptr,
           0, // index
           0, // no additional memory/cache coherency required on signal
           0  // no additional memory/cache coherency required on wait
       };
       :ref:`ze-event-handle-t` hTSEvent;
       :ref:`zeEventCreate`\(hTSEventPool, &tsEventDesc, &hTSEvent);

       // allocate memory for results
       :ref:`ze-device-mem-alloc-desc-t` tsResultDesc = {
           :ref:`ZE_STRUCTURE_TYPE_DEVICE_MEM_ALLOC_DESC <ze-structure-type-t>`\,
           nullptr,
           0, // flags
           0  // ordinal
       };
       :ref:`ze-kernel-timestamp-result-t`\* tsResult = nullptr;
       :ref:`zeMemAllocDevice`\(hContext, &tsResultDesc, sizeof(:ref:`ze-kernel-timestamp-result-t`\), sizeof(uint32_t), hDevice, &tsResult);

       // Append a signal of a timestamp event into the command list after the kernel executes
       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel1, &launchArgs, hTSEvent, 0, nullptr);

       // Append a query of a timestamp event into the command list
       :ref:`zeCommandListAppendQueryKernelTimestamps`\(hCommandList, 1, &hTSEvent, tsResult, nullptr, hEvent, 1, &hTSEvent);

       // Execute the command list with the signal
       :ref:`zeCommandQueueExecuteCommandLists`\(hCommandQueue, 1, &hCommandList, nullptr);

       // Wait on event to complete
       :ref:`zeEventHostSynchronize`\(hEvent, 0);

       // Calculation execution time(s)
       // First compute the elapsed tick count on each timeline, handling counter roll over.
       uint64_t globalElapsed = ( tsResult->global.kernelEnd >= tsResult->global.kernelStart )
           ? ( tsResult->global.kernelEnd - tsResult->global.kernelStart )                          // no wrap
           : ( timestampMaxValue - tsResult->global.kernelStart ) + tsResult->global.kernelEnd + 1; // counter wrapped

       uint64_t contextElapsed = ( tsResult->context.kernelEnd >= tsResult->context.kernelStart )
           ? ( tsResult->context.kernelEnd - tsResult->context.kernelStart )                            // no wrap
           : ( timestampMaxValue - tsResult->context.kernelStart ) + tsResult->context.kernelEnd + 1;   // counter wrapped

       // timerResolution is in cycles/sec (Hz), so nanoseconds = (tick count) / frequency * NS_IN_SEC.
       // Multiply by NS_IN_SEC first to preserve precision.
       const double NS_IN_SEC = 1e9;
       double globalTimeInNs  = (double)globalElapsed  * NS_IN_SEC / (double)deviceProperties.timerResolution;
       double contextTimeInNs = (double)contextElapsed * NS_IN_SEC / (double)deviceProperties.timerResolution;

       ...


Event synchronization mode
~~~~~~~~~~~~~~~~~~~~~~~~~~~

User can adjust Event synchronization modes by passing :ref:`ze-event-sync-mode-desc-t` struct as pNext during Event creation.

Low power wait
^^^^^^^^^^^^^^^

When :ref:`ZE_EVENT_SYNC_MODE_FLAG_LOW_POWER_WAIT <ze-event-sync-mode-flags-t>` flag is enabled, driver will optimize Event host synchronization calls like :ref:`zeEventHostSynchronize` to use CPU threads more efficiently. For example, instead of active polling on memory location, it may use OS methods to sleep CPU thread.
Changing this mode may impact completion latency.

Interrupts
^^^^^^^^^^

When :ref:`ZE_EVENT_SYNC_MODE_FLAG_SIGNAL_INTERRUPT <ze-event-sync-mode-flags-t>` flag is enabled, driver may program additional GPU commands related to signaling Event on the Device. Those commands will generate system interrupt.
Interrupt may be used as additional signal to wake up CPU thread that is waiting for Event completion in low power mode.
Driver may select which API calls are applicable for generating interrupts.

Additionally, user may provide external interrupt id (:ref:`ZE_EVENT_SYNC_MODE_FLAG_EXTERNAL_INTERRUPT_WAIT <ze-event-sync-mode-flags-t>`\). OS methods will be used for Event host synchronization calls, to optimize waiting for completion. Similar to low power mode.
It can be used only with Counter Based Events.

.. _counter-based-events:

Counter Based Events
~~~~~~~~~~~~~~~~~~~~

This type of event, referred to as a Counter Based (CB) Event, does not require an event pool, as the related allocations are managed internally by the driver. This reduces the overhead on the host for managing pool allocations.
The CB Event can only be signaled on the GPU using an in-order command list.

Every in-order command list has an internal submission counter that is updated with each append call. This counter manages internal in-order dependencies. The next append call waits for that counter implicitly.
Note that some operations may be optimized, and the counter value may not directly correspond to the number of append calls.

When a CB Event is passed as a signal event, it points to a specific counter value and memory location. Since the command list manages the counter allocation, this method avoids producing additional GPU memory operations (except timestamps). As a result, users do not need to explicitly control event completion before reusing it.

Key features
^^^^^^^^^^^^^^^^^^^^^
- After creation, a CB Event is initially marked as completed. The completion state changes if the event is assigned as a `signalEvent` to an append call or if external storage is specified during creation.
- CB Event can be waited for from any command list type.
- :ref:`zeEventHostReset` is not allowed. Can be reused on any in-order command list without explicit reset. A new API call just replaces its previous state (counter/allocation)
- :ref:`zeEventHostSignal` is not allowed. Can be signaled only from in-order command list
- No need to wait for completion before reusing/destroying
- CB Event doesn't own any memory allocations. Can be reused/destroyed with low cost. Timestamp allocation is also handled internally by the Driver
- A CB Event's device association is not fixed at creation. It re-associates with the signaling device on each signal operation. See `Device association`_.
- IPC sharing is bi-directional when the device reports :ref:`ZE_DEVICE_EVENT_PROPERTIES_FLAG_COUNTER_BASED_IPC_BIDIRECTIONAL <ze-device-event-properties-flags-t>`\. The opened Event can also be signaled and both processes observe the latest state. Otherwise IPC sharing is one-directional: IPC CB Event opened in a different process can be used only for waiting, and the handle must be opened again to observe a new state. See `IPC sharing`_.
- Regular command list (known as recorded or non-immediate) is a special use case for CB Events. Will be described in separate section
- When Event is reset (assigned as signal event to new append call), new timestamp data storage is provided implicitly. User can immediately query new data, without handling the completion
- Event can be destroyed without waiting for completion, even if profiling is enabled

Regular Event rely on memory state controlled by the user (explicit Reset calls). CB Event represents host programming sequence, without managing the state. For example:

.. parsed-literal::
       :ref:`zeEventCounterBasedCreate`\(context, device, &desc, &event1); // counter not yet assigned

       :ref:`zeCommandListAppendLaunchKernel`\(cmdList1, kernel, &groupCount, &event1, 0, nullptr); // assigned counter=X on memory CL1_alloc
       :ref:`zeCommandListAppendLaunchKernel`\(cmdList2, kernel, &groupCount, nullptr, 1, &event1); // cmdList2 waits for counter=X on memory CL1_alloc

       // reuse without waiting/reset
       :ref:`zeCommandListAppendLaunchKernel`\(cmdList3, kernel, &groupCount, &event1, 0, nullptr); // Replace state. Assigned counter=Y on memory CL3_alloc

       // Event1 is implicitly reset to different state.
       // cmdList2 can be still running on GPU. It waits for counter=X on memory CL1_alloc.
       // Its also safe to delete Event object.

       :ref:`zeEventHostSynchronize`\(event1, UINT64_MAX); // wait for counter=Y on memory CL3_alloc

Device association
^^^^^^^^^^^^^^^^^^^
Unlike Regular Events, a CB Event's device association is not fixed by the device passed to :ref:`zeEventCounterBasedCreate`\. Its association follows the latest signaling point:

- After creation, the Event is associated with the device passed to :ref:`zeEventCounterBasedCreate`\. This initial association does not restrict on which device the Event may later be signaled.
- When the Event is passed as a signal event to an append call, it drops its previous tracking point and re-associates with the device on which that command list was created. The Event may be signaled on any device, regardless of the device used to create it or the device that signaled it previously. No peer-to-peer access between the previous and the new signaling device is required.
- Waiting on the Event (for example :ref:`zeCommandListAppendWaitOnEvents`\) does not change its association. The waiting device must have peer-to-peer access to the device that last had the Event enqueued for signaling (or, if the Event has not been enqueued for signaling yet, the device it is currently associated with).

.. parsed-literal::
       :ref:`zeEventCounterBasedCreate`\(context, deviceA, &desc, &event); // associated with deviceA
       :ref:`zeCommandListAppendSignalEvent`\(cmdListDeviceB, event);       // re-associates with deviceB (no P2P deviceA<->deviceB required)
       :ref:`zeCommandListAppendWaitOnEvents`\(cmdListDeviceC, 1, &event);  // deviceC must have P2P access to deviceB

This is also the basis for IPC sharing: an opened IPC CB Event tracks the device of the signaling point it resolves to (with bi-directional sharing, the latest one, regardless of the process that enqueued it) and can be waited on from any device that has peer-to-peer access to that device.

IPC sharing
^^^^^^^^^^^
Counter Based Event has dedicated API calls to handle IPC operations: :ref:`zeEventCounterBasedGetIpcHandle`\, :ref:`zeEventCounterBasedOpenIpcHandle`\, :ref:`zeEventCounterBasedCloseIpcHandle`

Two sharing modes are defined. The mode of an Event created with :ref:`ZE_EVENT_COUNTER_BASED_FLAG_IPC <ze-event-counter-based-flags-t>` depends on the device used to create it:

- If the device reports :ref:`ZE_DEVICE_EVENT_PROPERTIES_FLAG_COUNTER_BASED_IPC_BIDIRECTIONAL <ze-device-event-properties-flags-t>` in :ref:`ze-device-event-properties-t`\, sharing is bi-directional
- Otherwise sharing is one-directional

**One-directional sharing**

As mentioned previously, signaling CB Event replaces its state. Opened Event can be used only for waiting/querying (on host and on Device).

Both Event objects (original and shared) are independent. There is no need to wait for completion before reusing.
Second process points to the state captured when the IPC handle was obtained, until :ref:`zeEventCounterBasedCloseIpcHandle` is called.
Original Event state may be changed without waiting for completion. Second process is not affected. If it needs to observe that update, the IPC handle must be obtained and opened again.

**Bi-directional sharing**

The Event opened in the second process refers to the same synchronization point as the original Event. It can be used for:

- waiting and querying completion, on host and on Device
- signaling from an in-order command list created in that process

As mentioned previously, signaling a CB Event replaces its state (counter value and memory location). For a shared Event, the new state is propagated to the other process. This means that:

- Both processes observe the latest state, regardless of which process performed the signal operation
- IPC handle obtained with :ref:`zeEventCounterBasedGetIpcHandle` remains valid after the state is replaced. It doesn't have to be obtained again
- Event opened with :ref:`zeEventCounterBasedOpenIpcHandle` remains valid after the state is replaced. It doesn't have to be opened again and stays usable until :ref:`zeEventCounterBasedCloseIpcHandle` is called
- There is still no need to wait for completion before replacing the state or destroying the Event object, in any of the processes
- Observing a state change produced by the other process requires that process to still be running. The application must keep both processes alive for as long as the shared Event is used. Waiting for, querying or signaling a shared Event after the process that produced the latest state has exited results in undefined behavior

Unlike a non-shared CB Event, replacing the state of a shared Event and resolving that new state in the other process both involve additional inter-process work in the Driver. If the resources required to resolve a state produced by the other process can't be acquired, the behavior of the call that resolves it is undefined.

An Event may also be shared before it is signaled for the first time. In that case no state is assigned yet, and the first signal operation (performed by any of the processes) defines the synchronization point observed by both of them.

Since the state is shared, ordering of cross-process operations is the user's responsibility. Waiting for such Event resolves the synchronization point that is known at the time of the wait/append call. If the other process replaces the state concurrently, the resolved point may be an older one that is already complete. The wait then returns immediately and the intended dependency is not enforced.
The same applies to :ref:`zeEventCounterBasedGetDeviceAddress`\: a previously returned memory location and value may be replaced by a signal operation performed in the other process, without any API call in this process, and must be obtained again.

**Timestamps are not allowed for IPC sharing.**

Obtaining counter memory and value
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
User may obtain counter memory location and value using :ref:`zeEventCounterBasedGetDeviceAddress`\. For example, waiting for completion outside the L0 Driver. If Event state is replaced by new append call or :ref:`zeCommandQueueExecuteCommandLists` that signals such Event, below API must be called again to obtain new data.

Multi directional dependencies on Regular command lists
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
Regular command list with overlapping dependencies may be executed multiple times. For example, two command lists are executed in parallel with bi-directional dependencies.
Its important to understand counter (Event) state transition, to correctly reflect users intention.


.. parsed-literal::
       regularCmdList1:       (A)      ------------->   (wait for B)   ----->   (C)
                               |                            ^
                               |                            |
                               V                            |
       regularCmdList2:   (wait for A)  ------------->     (B)         ----->   (D)

In this example, all Events are synchronized to "ready" state after the first execution.
It means that second execution of `regularCmdList1` waits again for "ready" `{1->2->3}` state of `regularCmdList2` (first execution) instead of `{4->5->6}`.
This is because `regularCmdList2` was not yet executed for the second time. And their counters were not updated.

First execution:

.. parsed-literal::
       // All Events are in "not ready" state
       :ref:`zeCommandQueueExecuteCommandLists`\(cmdQueue1, 1, &regularCmdList1, nullptr); // Counter updated to {1->2->3}
       :ref:`zeCommandQueueExecuteCommandLists`\(cmdQueue2, 1, &regularCmdList2, nullptr); // Counter updated to {1->2->3}

       // All Events are "ready" now
       :ref:`zeCommandQueueSynchronize`\(cmdQueue1, timeout); // wait for counter=3
       :ref:`zeCommandQueueSynchronize`\(cmdQueue2, timeout); // wait for counter=3

Second execution:

.. parsed-literal::
       // regularCmdList1 waits for "ready" {1->2->3} Events from first execution of regularCmdList2
       // regularCmdList1 changes Events state to "not ready"
       :ref:`zeCommandQueueExecuteCommandLists`\(cmdQueue1, 1, &regularCmdList1, nullptr); // Counter updated to {4->5->6}

       // regularCmdList2 waits for "not ready" {4->5->6} Events from second execution of regularCmdList1
       :ref:`zeCommandQueueExecuteCommandLists`\(cmdQueue2, 1, &regularCmdList2, nullptr); // Counter updated to {4->5->6}

Different approach:

To avoid above situation, user must remove all bi-directional dependencies. By using single command list (if possible) or split the workload into different command lists with single-directional dependencies.

Using Counter Based Events for such scenarios is not always the most optimal usage mode. It may be better to use Regular Events with explicit Reset calls.

External synchronization allocation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
User may optionally specify externally managed counter allocation and value. This can be done by passing :ref:`ze-event-counter-based-external-sync-allocation-desc-t` as extension of :ref:`ze-event-counter-based-desc-t`

Requirements:

- Counter allocation is managed by the user
- User must ensure device allocation (`deviceAddress`) residency (:ref:`zeContextMakeMemoryResident`\). It must be GPU accessible USM allocation
- Host allocation (`hostAddress`) must be CPU accessible USM allocation (eg. waiting for completion)
- User is responsible for updating both memory locations to >= `completionValue` to signal Event completion
- Using such event for signaling on new API call, replaces the state (as described previously)
- Driver defines a maximum value supported for externally managed counter storage. User must query it via :ref:`zeDeviceGetCounterBasedEventMaxValue` prior to event creation.
- `completionValue` provided in :ref:`ze-event-counter-based-external-sync-allocation-desc-t` must not exceed the value returned by :ref:`zeDeviceGetCounterBasedEventMaxValue`\. Otherwise :ref:`zeEventCounterBasedCreate` returns :ref:`ZE_RESULT_ERROR_INVALID_ARGUMENT <ze-result-t>`\.
- Any value written by the user to `deviceAddress` or `hostAddress` (including explicit signaling writes) must also not exceed the value returned by :ref:`zeDeviceGetCounterBasedEventMaxValue`\. Exceeding this maximum results in undefined behavior.


External aggregate storage
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Aggregated storage event is a special use case for CB Events. It can be signaled from multiple append calls, but waiting requires only one memory compare operation.
It can be created by passing :ref:`ze-event-counter-based-external-aggregate-storage-desc-t` as extension of :ref:`ze-event-counter-based-desc-t`\.

Requirements:

- This extension cannot be used with "external storage" extension
- User must ensure device allocation (`deviceAddress`) residency. It must be accessible by GPU
- Driver will use `deviceAddress` for host synchronization as USM allocation
- If Driver is not able to lock provided device allocation for CPU access, host waits are not possible
- Apart from signaling operation, driver will not write anything else to the memory. Initial value is fully under users responsiblility
- Signaling such event, will not replace its state (as described previously). It can be passed to multiple append calls and each append will increment the storage by `incrementValue` (atomically) on GPU
- Signaling is implemented as an atomic increment (atomic_add) of `deviceAddress`. When signaling append calls originate on more than one device (targeting the same aggregate storage), these atomics cross device boundaries. Not all devices support cross-device atomic operations. The user must ensure that atomics are supported between the involved devices, for example by querying :ref:`ZE_DEVICE_P2P_PROPERTY_FLAG_ATOMICS <ze-device-p2p-property-flags-t>` via :ref:`zeDeviceGetP2PProperties` (and/or the cross-device capabilities returned by :ref:`zeDeviceGetMemoryAccessProperties`\). Signaling the same aggregate storage from devices that do not support cross-device atomics results in undefined behavior.
- Using aggregated event as dependency, requires only one memory compare operation against final value: `*deviceAddress` >= `completionValue`
- Device storage is under users control. It must be reset by the user if needed
- Profiling is not possible if producers originate on different GPUs (different timestamp domains)
- User can programmatically obtain increment value that would work even if underlying append API would be distributed to multiple engines via :ref:`zeDeviceGetAggregatedCopyOffloadIncrementValue` query.
- `completionValue` provided in :ref:`ze-event-counter-based-external-aggregate-storage-desc-t` must not exceed the value returned by :ref:`zeDeviceGetCounterBasedEventMaxValue`\. Otherwise :ref:`zeEventCounterBasedCreate` returns :ref:`ZE_RESULT_ERROR_INVALID_ARGUMENT <ze-result-t>`\.
- User is responsible for ensuring that the value aggregated under `deviceAddress` (initial value plus any number of `incrementValue` additions performed by signaling append calls or by the user directly) does not exceed the value returned by :ref:`zeDeviceGetCounterBasedEventMaxValue` at any point in time. Exceeding this maximum results in undefined behavior.

Barriers
========

There are two types of barriers:

1. **Execution Barriers** - used to communicate execution dependencies between commands within a command list or across command queues, devices and/or Host.
2. **Memory Barriers** - used to communicate memory coherency dependencies between commands within a command list or across command queues, devices and/or Host.

The following pseudo-code demonstrates a sequence for submission of a brute-force execution and global memory barrier:

.. parsed-literal::

       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel, &launchArgs, nullptr, 0, nullptr);

       // Append a barrier into a command list to ensure hKernel1 completes before hKernel2 begins
       :ref:`zeCommandListAppendBarrier`\(hCommandList, nullptr, 0, nullptr);

       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel, &launchArgs, nullptr, 0, nullptr);
       ...

Execution Barriers
------------------

Commands executed on a command list are only guaranteed to start in the same order in which they are submitted; i.e. there is no implicit definition of the order of completion.

- Fences provide implicit, coarse-grain control to indicate that all previous commands must complete prior to the fence being signaled.
- Events provide explicit, fine-grain control over execution dependencies between commands; allowing more opportunities for concurrent execution and higher device utilization.

The following pseudo-code demonstrates a sequence for submission of a fine-grain execution-only dependency using events:

.. parsed-literal::

       :ref:`ze-event-desc-t` event1Desc = {
           :ref:`ZE_STRUCTURE_TYPE_EVENT_DESC <ze-structure-type-t>`\,
           nullptr,
           0, // index
           0, // no additional memory/cache coherency required on signal
           0  // no additional memory/cache coherency required on wait
       };
       :ref:`ze-event-handle-t` hEvent1;
       :ref:`zeEventCreate`\(hEventPool, &event1Desc, &hEvent1);

       // Ensure hKernel1 completes before signaling hEvent1
       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel1, &launchArgs, hEvent1, 0, nullptr);

       // Ensure hEvent1 is signaled before starting hKernel2
       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel2, &launchArgs, nullptr, 1, &hEvent1);
       ...

Memory Barriers
---------------

Commands executed on a command list are *not* guaranteed to maintain memory coherency with other commands;
i.e. there is no implicit memory or cache coherency.

- Fences provide implicit, coarse-grain control to indicate that all caches and memory are coherent across the device and Host prior to the fence being signaled.
- Events provide explicit, fine-grain control over cache and memory coherency dependencies between commands; allowing more opportunities for concurrent execution and higher device utilization.

The following pseudo-code demonstrates a sequence for submission of a fine-grain memory dependency using events:

.. parsed-literal::

       :ref:`ze-event-desc-t` event1Desc = {
           :ref:`ZE_STRUCTURE_TYPE_EVENT_DESC <ze-structure-type-t>`\,
           nullptr,
           0, // index
           :ref:`ZE_EVENT_SCOPE_FLAG_DEVICE <ze-event-scope-flags-t>`\, // ensure memory coherency across device before event signaled
           0  // no additional memory/cache coherency required on wait
       };
       :ref:`ze-event-handle-t` hEvent1;
       :ref:`zeEventCreate`\(hEventPool, &event1Desc, &hEvent1);

       // Ensure hKernel1 memory writes are fully coherent across the device before signaling hEvent1
       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel1, &launchArgs, hEvent1, 0, nullptr);

       // Ensure hEvent1 is signaled before starting hKernel2
       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel2, &launchArgs, nullptr, 1, &hEvent1);
       ...

Range-based Memory Barriers
---------------------------

Range-based memory barriers provide explicit control of which cachelines
require coherency.

The following pseudo-code demonstrates a sequence for submission of a range-based memory barrier:

.. parsed-literal::

       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel1, &launchArgs, nullptr, 0, nullptr);

       // Ensure memory range is fully coherent across the device after hKernel1 and before hKernel2
       :ref:`zeCommandListAppendMemoryRangesBarrier`\(hCommandList, 1, &size, &ptr, nullptr, 0, nullptr);

       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel2, &launchArgs, nullptr, 0, nullptr);
       ...

Modules and Kernels
===================

There are multiple levels of constructs needed for executing kernels on the device:

1. Modules_ represent a single translation unit that consists of kernels that have been compiled together.
2. Kernels_ represent the kernel within the module that will be launched directly from a command list.

The following diagram provides a high-level overview of the major parts
of the system.

.. image:: ../images/core_module.png

.. _Modules:

Modules
-------

Modules can be created from an IL, from `PISA`_ assembly text, from OpenCL C source, or directly from native format using :ref:`zeModuleCreate`\.

- :ref:`zeModuleCreate` takes a format argument that specifies the input format.
- :ref:`zeModuleCreate` performs a compilation step when format is IL, PISA assembly text (:ref:`ZE_MODULE_FORMAT_PISA <ze-module-format-t>`\) or OpenCL C source (:ref:`ZE_MODULE_FORMAT_OCLC <ze-module-format-t>`\).

.. _PISA: https://intel.github.io/pisa/

The following pseudo-code demonstrates a sequence for creating a module from an OpenCL kernel:

.. parsed-literal::

       __kernel void image_scaling( __read_only  image2d_t src_img,
                                    __write_only image2d_t dest_img,
                                                 uint WIDTH,     // resized width
                                                 uint HEIGHT )   // resized height
       {
           int2       coor = (int2)( get_global_id(0), get_global_id(1) );
           float2 normCoor = convert_float2(coor) / (float2)( WIDTH, HEIGHT );

           float4    color = read_imagef( src_img, SMPL_PREF, normCoor );

           write_imagef( dest_img, coor, color );
       }
       ...

.. parsed-literal::

       // OpenCL C kernel has been compiled to SPIRV IL (pImageScalingIL)
       :ref:`ze-module-desc-t` moduleDesc = {
           :ref:`ZE_STRUCTURE_TYPE_MODULE_DESC <ze-structure-type-t>`\,
           nullptr,
           :ref:`ZE_MODULE_FORMAT_IL_SPIRV <ze-module-format-t>`\,
           ilSize,
           pImageScalingIL,
           nullptr,
           nullptr
       };
       :ref:`ze-module-handle-t` hModule;
       :ref:`zeModuleCreate`\(hContext, hDevice, &moduleDesc, &hModule, nullptr);
       ...

Module Build Options
~~~~~~~~~~~~~~~~~~~~

Module build options can be passed with :ref:`ze-module-desc-t` as a string.

+--------------------------------------------+------------------------------------------------------------------------------------------------------------------------------------------------------+----------+----------------+
| Build Option                               | Description                                                                                                                                          | Default  | Device Support |
+============================================+======================================================================================================================================================+==========+================+
| -ze-opt-disable                            | Disable optimizations.                                                                                                                               | Disabled | All            |
+--------------------------------------------+------------------------------------------------------------------------------------------------------------------------------------------------------+----------+----------------+
| -ze-opt-level                              | Specifies optimization level for compiler. Levels are implementation specific.                                                                       | 2        | All            |
|                                            |                                                                                                                                                      |          |                |
|                                            |    * 0 is no optimizations (equivalent to ze-opt-disable)                                                                                            |          |                |
|                                            |    * 1 is optimize minimally (may be the same as 2)                                                                                                  |          |                |
|                                            |    * 2 is optimize more (default)                                                                                                                    |          |                |
+--------------------------------------------+------------------------------------------------------------------------------------------------------------------------------------------------------+----------+----------------+
| -ze-opt-greater-than-4GB-buffer-required   | Use 64-bit offset calculations for buffers.                                                                                                          | Disabled | GPU            |
+--------------------------------------------+------------------------------------------------------------------------------------------------------------------------------------------------------+----------+----------------+
| -ze-opt-large-register-file                | Increase number of registers available to threads.                                                                                                   | Disabled | GPU            |
+--------------------------------------------+------------------------------------------------------------------------------------------------------------------------------------------------------+----------+----------------+
| -ze-opt-has-buffer-offset-arg              | Extend stateless to stateful optimization to more cases with the use of additional offset (e.g. 64-bit pointer to binding table with 32-bit offset). | Disabled | GPU            |
+--------------------------------------------+------------------------------------------------------------------------------------------------------------------------------------------------------+----------+----------------+
| -g                                         | Include debugging information.                                                                                                                       | Disabled | GPU            |
+--------------------------------------------+------------------------------------------------------------------------------------------------------------------------------------------------------+----------+----------------+


.. _compiler-info-query:

Compiler-Info Query
~~~~~~~~~~~~~~~~~~~

The SPIR-V capabilities, SPIR-V extensions, and build options supported by a device can be queried
with compiler-scoped device queries. :ref:`zeDeviceGetCompilerInfo` returns a full list; the value
selected by :ref:`ze-device-compiler-info-t` determines which compiler-info list is returned (see the
enumeration for the available selectors and their payload layout). List queries use the standard
two-call convention with a single in/out size parameter: query the size with ``pData`` null, allocate,
then call again to fill. :ref:`zeDeviceGetCompilerInfoSupported` complements it by checking support for a
single, application-supplied element without allocating or walking the full list.

SPIR-V capabilities are returned as an array of ``uint32_t`` numeric identifiers. First query the 
size, it will return the total number of bytes in the array. You will then need to calculate the 
number of elements by dividing by the type, size / sizeof(uint32_t), using an appropriately sized 
array to then issue the read:

.. parsed-literal::

       size_t size = 0;
       :ref:`zeDeviceGetCompilerInfo`\(hDevice, :ref:`ZE_DEVICE_COMPILER_INFO_SPIRV_CAPABILITIES <ze-device-compiler-info-t>`\, nullptr, &size, nullptr);
       std::vector<uint32_t> caps(size / sizeof(uint32_t));
       :ref:`zeDeviceGetCompilerInfo`\(hDevice, :ref:`ZE_DEVICE_COMPILER_INFO_SPIRV_CAPABILITIES <ze-device-compiler-info-t>`\, nullptr, &size, caps.data());

SPIR-V extensions are returned as fixed-width, null-terminated names, each ZE_MAX_EXTENSION_NAME bytes.
Allocate a byte buffer of the reported size and iterate name by name:

.. parsed-literal::

       size_t size = 0;
       :ref:`zeDeviceGetCompilerInfo`\(hDevice, :ref:`ZE_DEVICE_COMPILER_INFO_SPIRV_EXTENSIONS <ze-device-compiler-info-t>`\, nullptr, &size, nullptr);
       std::vector<char> buffer(size);
       :ref:`zeDeviceGetCompilerInfo`\(hDevice, :ref:`ZE_DEVICE_COMPILER_INFO_SPIRV_EXTENSIONS <ze-device-compiler-info-t>`\, nullptr, &size, buffer.data());
       for (size_t offset = 0; offset < size; offset += ZE_MAX_EXTENSION_NAME) {
           // buffer.data() + offset points to a null-terminated extension name
       }

Compiler options are returned as a single null-terminated string of space-separated tokens. Driver
options use :ref:`ZE_DEVICE_COMPILER_INFO_DRIVER_OPTIONS <ze-device-compiler-info-t>` with the exact same allocation and read pattern:

.. parsed-literal::

       size_t size = 0;
       :ref:`zeDeviceGetCompilerInfo`\(hDevice, :ref:`ZE_DEVICE_COMPILER_INFO_COMPILER_OPTIONS <ze-device-compiler-info-t>`\, nullptr, &size, nullptr);
       std::vector<char> options(size);
       :ref:`zeDeviceGetCompilerInfo`\(hDevice, :ref:`ZE_DEVICE_COMPILER_INFO_COMPILER_OPTIONS <ze-device-compiler-info-t>`\, nullptr, &size, options.data());
       // options.data() is one null-terminated string, e.g. "-ze-opt-a -ze-opt-b"

To check a single element instead of listing all of them, use :ref:`zeDeviceGetCompilerInfoSupported`\. It
reports the result through ``pSupported``, so no size query or buffer is needed. The element type
follows paramName: a null-terminated name for the extension and option categories, a ``uint32_t``
numeric identifier for SPIR-V capabilities. For the option categories, ``pValue`` optionally narrows
the check to a specific option value:

.. parsed-literal::

       :ref:`ze-bool-t` bf16Supported = false;
       :ref:`zeDeviceGetCompilerInfoSupported`\(hDevice, :ref:`ZE_DEVICE_COMPILER_INFO_SPIRV_EXTENSIONS <ze-device-compiler-info-t>`\, nullptr, "SPV_INTEL_bfloat16_conversion", nullptr, &bf16Supported);
       :ref:`ze-bool-t` optionSupported = false;
       :ref:`zeDeviceGetCompilerInfoSupported`\(hDevice, :ref:`ZE_DEVICE_COMPILER_INFO_COMPILER_OPTIONS <ze-device-compiler-info-t>`\, nullptr, "-ze-opt-large-register-file", nullptr, &optionSupported);

Module Specialization Constants
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

SPIR-V supports specialization constants that allow certain constants to be updated to new
values during runtime execution. Each specialization constant in SPIR-V has an identifier
and default value. The :ref:`zeModuleCreate` function allows for an array of constants and their
corresponding identifiers to be passed in to override the constants in the SPIR-V module.

.. parsed-literal::

       // Spec constant overrides for group size.
       :ref:`ze-module-constants-t` specConstants = {
           3,
           pGroupSizeIds,
           pGroupSizeValues
       };
       // OpenCL C kernel has been compiled to SPIRV IL (pImageScalingIL)
       :ref:`ze-module-desc-t` moduleDesc = {
           :ref:`ZE_STRUCTURE_TYPE_MODULE_DESC <ze-structure-type-t>`\,
           nullptr,
           :ref:`ZE_MODULE_FORMAT_IL_SPIRV <ze-module-format-t>`\,
           ilSize,
           pImageScalingIL,
           nullptr,
           &specConstants
       };
       :ref:`ze-module-handle-t` hModule;
       :ref:`zeModuleCreate`\(hContext, hDevice, &moduleDesc, &hModule, nullptr);
       ...

Note: Specialization constants are only handled at module create time and therefore if
you need to change them then you'll need to compile a new module.

Module Build Log
~~~~~~~~~~~~~~~~

The :ref:`zeModuleCreate` function can optionally generate a build log object :ref:`ze-module-build-log-handle-t`\.

.. parsed-literal::

       ...
       :ref:`ze-module-build-log-handle-t` buildlog;
       :ref:`ze-result-t` result = :ref:`zeModuleCreate`\(hContext, hDevice, &desc, &module, &buildlog);

       // Only save build logs for module creation errors.
       if (result != :ref:`ZE_RESULT_SUCCESS <ze-result-t>`\)
       {
           size_t szLog = 0;
           :ref:`zeModuleBuildLogGetString`\(buildlog, &szLog, nullptr);

           char_t* strLog = allocate(szLog);
           :ref:`zeModuleBuildLogGetString`\(buildlog, &szLog, strLog);

           // Save log to disk.
           ...

           free(strLog);
       }

       :ref:`zeModuleBuildLogDestroy`\(buildlog);

Dynamically Linked Modules
~~~~~~~~~~~~~~~~~~~~~~~~~~~

Modules may be interdependent, i.e., a module may contain functions and global variables that are used and defined by different modules. Such a module is said to have both import as well as export linkage requirements. Private variables are not transferable between linked modules, i.e., their visibility is limited to the module in which they are defined. Only global variables or static values passed to linked functions are visible between linked modules. All the import linkage requirements of a module must be satisfied before a kernel can be created from that module. Modules that have no imports do not need to be linked. Dynamically linking modules together is performed using :ref:`zeModuleDynamicLink`\. Modules cannot have ambiguous import dependencies, i.e., imported functions and global variables must only be defined once in any given set of modules passed to :ref:`zeModuleDynamicLink`\. Imports are linked only once. Once all the import dependencies of a module have been linked, the use of that fully import-linked module in subsequent calls to :ref:`zeModuleDynamicLink` will not cause the imports of the module to be re-linked.

The :ref:`zeModuleDynamicLink` function can optionally generate a link log object :ref:`ze-module-build-log-handle-t`\.



.. parsed-literal::

       ...
       :ref:`ze-module-build-log-handle-t` linklog;
       :ref:`ze-result-t` result = :ref:`zeModuleDynamicLink`\(numModules, &hModules, &hLinklog);

       // Check if there are linking errors
       if (result == :ref:`ZE_RESULT_ERROR_MODULE_LINK_FAILURE <ze-result-t>`\) {
         size_t szLog = 0;
         :ref:`zeModuleBuildLogGetString`\(linklog, &szLog, nullptr);

         char_t* strLog = allocate(szLog);
         :ref:`zeModuleBuildLogGetString`\(linklog, &szLog, strLog);

         // Save log to disk.
         ...

         free(strLog);
       }

       :ref:`zeModuleBuildLogDestroy`\(linklog);

Module Caching with Native Binaries
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Disk caching of modules is not supported by the driver. If a disk cache for modules is desired, then it is the
responsibility of the application to implement this using :ref:`zeModuleGetNativeBinary`\.

.. parsed-literal::

       ...
       // compute hash for pIL and check cache.
       ...

       if (cacheUpdateNeeded)
       {
           size_t szBinary = 0;
           :ref:`zeModuleGetNativeBinary`\(hModule, &szBinary, nullptr);

           uint8_t* pBinary = allocate(szBinary);
           :ref:`zeModuleGetNativeBinary`\(hModule, &szBinary, pBinary);

           // cache pBinary for corresponding IL
           ...

           free(pBinary);
       }

Also, note that the native binary will retain all debug information that is associated with the module. This allows debug
capabilities for modules that are created from native binaries.

Module Compatibility
~~~~~~~~~~~~~~~~~~~~

An application or runtime may need to know whether an input module is compatible with a device without
creating the module, e.g. to select between alternative device binaries. :ref:`zeModuleCheckCompatibility`
checks the same module descriptor that would be passed to :ref:`zeModuleCreate`\, without compiling the module.

- :ref:`ZE_RESULT_SUCCESS <ze-result-t>` indicates that the check was performed; the result is returned in
  :ref:`ze-module-compatibility-properties-t`\::result.
- :ref:`ZE_MODULE_COMPATIBILITY_RESULT_COMPATIBLE <ze-module-compatibility-result-t>` guarantees that :ref:`zeModuleCreate` with the same arguments does not fail
  due to an incompatibility between the module and the device; it may still fail for other reasons.
- :ref:`ZE_MODULE_COMPATIBILITY_RESULT_INCOMPATIBLE <ze-module-compatibility-result-t>` indicates that :ref:`zeModuleCreate` with the same arguments fails.

.. parsed-literal::

       :ref:`ze-module-desc-t` moduleDesc = {
           :ref:`ZE_STRUCTURE_TYPE_MODULE_DESC <ze-structure-type-t>`\,
           nullptr,
           :ref:`ZE_MODULE_FORMAT_NATIVE <ze-module-format-t>`\,
           binarySize,
           pBinary,
           nullptr,
           nullptr
       };

       :ref:`ze-module-compatibility-properties-t` compatibilityProperties = {};
       compatibilityProperties.stype = :ref:`ZE_STRUCTURE_TYPE_MODULE_COMPATIBILITY_PROPERTIES <ze-structure-type-t>`\;
       compatibilityProperties.pNext = nullptr;

       :ref:`ze-result-t` result = :ref:`zeModuleCheckCompatibility`\(hContext, hDevice, &moduleDesc, &compatibilityProperties);
       if ((:ref:`ZE_RESULT_SUCCESS <ze-result-t>` == result) &&
           (:ref:`ZE_MODULE_COMPATIBILITY_RESULT_COMPATIBLE <ze-module-compatibility-result-t>` == compatibilityProperties.result))
       {
           :ref:`ze-module-handle-t` hModule;
           :ref:`zeModuleCreate`\(hContext, hDevice, &moduleDesc, &hModule, nullptr);
           ...
       }

Built-in Kernels
~~~~~~~~~~~~~~~~

Built-in kernels are not supported but can be implemented by an upper level runtime or library using the native binary
interface.

.. _Kernels:

Kernels
-------

A Kernel is a reference to a kernel within a module and it supports both explicit and implicit kernel
arguments along with data needed for launch.

The following pseudo-code demonstrates a sequence for creating a kernel from a module:

.. parsed-literal::

       :ref:`ze-kernel-desc-t` kernelDesc = {
           :ref:`ZE_STRUCTURE_TYPE_KERNEL_DESC <ze-structure-type-t>`\,
           nullptr,
           0, // flags
           "image_scaling"
       };
       :ref:`ze-kernel-handle-t` hKernel;
       :ref:`ze-result-t` result = :ref:`zeKernelCreate`\(hModule, &kernelDesc, &hKernel);

       // Check if there are unresolved imports
       if (result == :ref:`ZE_RESULT_ERROR_INVALID_MODULE_UNLINKED <ze-result-t>`\) {
          // Un-resolvable import dependencies found in module!
          ...
       }

       // Check to see if the kernel "image_scaling" was found in the supplied module
       if (result == :ref:`ZE_RESULT_ERROR_INVALID_KERNEL_NAME <ze-result-t>`\) {
          // Kernel "image_scaling" not found in module!
          ...
       }

       ...

Kernel Properties
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Use :ref:`zeKernelGetProperties` to query invariant properties from a Kernel object.

.. parsed-literal::

    ...
    :ref:`ze-kernel-properties-t` kernelProperties;
    :ref:`zeKernelGetProperties`\(hKernel, &kernelProperties);
    ...

See :ref:`ze-kernel-properties-t` for more information for kernel properties.

.. _execution-1:

Execution
---------

Kernel Group Size
~~~~~~~~~~~~~~~~~

The group size for a kernel can be set using :ref:`zeKernelSetGroupSize`\. If a group size is not
set prior to appending a kernel into a command list then a default will be chosen.
The group size can be updated over a series of append operations. The driver will copy the
group size information when appending the kernel into the command list.

.. parsed-literal::

       :ref:`zeKernelSetGroupSize`\(hKernel, groupSizeX, groupSizeY, 1);

       ...

The API supports a query for suggested group size when providing the global size. This function ignores the
group size that was set on the kernel using :ref:`zeKernelSetGroupSize`\.

.. parsed-literal::

       // Find suggested group size for processing image.
       uint32_t groupSizeX;
       uint32_t groupSizeY;
       :ref:`zeKernelSuggestGroupSize`\(hKernel, imageWidth, imageHeight, 1, &groupSizeX, &groupSizeY, nullptr);

       :ref:`zeKernelSetGroupSize`\(hKernel, groupSizeX, groupSizeY, 1);

       ...

Kernel Arguments
~~~~~~~~~~~~~~~~

Kernel arguments represent only the explicit kernel arguments that are within brackets e.g. func(arg1, arg2, ...).

- Use :ref:`zeKernelSetArgumentValue` to setup arguments for a kernel launch.
- The :ref:`zeCommandListAppendLaunchKernel` et al. functions will make a copy of the kernel arguments to send to the device.
- Kernel arguments can be updated at any time and used across multiple append calls.

Note that when using images as arguments, implementation can check whether the image format is valid as an
argument to a SPIRv module. If the image format is invalid, implementation may return ZE_RESULT_ERROR_UNSUPPORTED_IMAGE_FORMAT.

If the image type allocated is valid, implementation cannot return unsupported during image creation.
The images may be used in kernels that are not limited to the SPIRv image types,
for example VC Runtime built Native binaries that support more image types than SPIRv and do not use the channel data type argument.

Since `SPIRv channel type`_ and `OpenCL images`_ share the same channel data type restrictions,
implementation can reuse the OpenCL type check to verify if the image can be set as argument for a kernel in SPIRv Module.

.. _SPIRv channel type:
   https://registry.khronos.org/SPIR-V/specs/unified1/SPIRV.html#_image_channel_data_type

.. _OpenCL images: https://registry.khronos.org/OpenCL/sdk/2.1/docs/man/xhtml/cl_image_format.html

The following pseudo-code demonstrates a sequence for setting kernel arguments and launching the kernel:

.. parsed-literal::

       // Bind arguments
       :ref:`zeKernelSetArgumentValue`\(hKernel, 0, sizeof(:ref:`ze-image-handle-t`\), &src_image);
       :ref:`zeKernelSetArgumentValue`\(hKernel, 1, sizeof(:ref:`ze-image-handle-t`\), &dest_image);
       :ref:`zeKernelSetArgumentValue`\(hKernel, 2, sizeof(uint32_t), &width);
       :ref:`zeKernelSetArgumentValue`\(hKernel, 3, sizeof(uint32_t), &height);

       :ref:`ze-group-count-t` launchArgs = { numGroupsX, numGroupsY, 1 };

       // Append launch kernel
       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel, &launchArgs, nullptr, 0, nullptr);

       // Update image pointers to copy and scale next image.
       :ref:`zeKernelSetArgumentValue`\(hKernel, 0, sizeof(:ref:`ze-image-handle-t`\), &src2_image);
       :ref:`zeKernelSetArgumentValue`\(hKernel, 1, sizeof(:ref:`ze-image-handle-t`\), &dest2_image);

       // Append launch kernel
       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel, &launchArgs, nullptr, 0, nullptr);

       ...

Kernel Launch
~~~~~~~~~~~~~

In order to launch a kernel on the device an application must call one of the AppendLaunchKernel-style functions for
a command list. The most basic version of these is :ref:`zeCommandListAppendLaunchKernel` which takes a
command list, kernel handle, launch arguments, and an optional synchronization event used to signal completion.
The launch arguments contain thread group dimensions.

.. parsed-literal::

       // compute number of groups to launch based on image size and group size.
       uint32_t numGroupsX = imageWidth / groupSizeX;
       uint32_t numGroupsY = imageHeight / groupSizeY;

       :ref:`ze-group-count-t` launchArgs = { numGroupsX, numGroupsY, 1 };

       // Append launch kernel
       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel, &launchArgs, nullptr, 0, nullptr);

The function :ref:`zeCommandListAppendLaunchKernelIndirect` allows the launch parameters to be supplied indirectly in a
buffer that the device reads instead of the command itself. This allows for the previous operations on the
device to generate the parameters.

.. parsed-literal::

       :ref:`ze-group-count-t`\* pIndirectArgs;

       ...
       :ref:`zeMemAllocDevice`\(hContext, &desc, sizeof(:ref:`ze-group-count-t`\), sizeof(uint32_t), hDevice, &pIndirectArgs);

       // Append launch kernel - indirect
       :ref:`zeCommandListAppendLaunchKernelIndirect`\(hCommandList, hKernel, &pIndirectArgs, nullptr, 0, nullptr);

Cooperative Kernels
~~~~~~~~~~~~~~~~~~~

Cooperative kernels allow sharing of data and synchronization across all launched groups in a safe manner. To support this
there is a :ref:`zeCommandListAppendLaunchCooperativeKernel` that allows launching groups that can cooperate with each other.
The command list must be submitted to a command queue that was created with an ordinal of a command queue group
that has the :ref:`ZE_COMMAND_QUEUE_GROUP_PROPERTY_FLAG_COOPERATIVE_KERNELS <ze-command-queue-group-property-flags-t>` flags set. The maximum number of groups for a
cooperative kernel launch may be determined by calling :ref:`zeKernelSuggestMaxCooperativeGroupCount`\.

.. parsed-literal::

       // query and set kernel work-group size
       uint32_t groupSizeX;
       uint32_t groupSizeY;
       :ref:`zeKernelSuggestGroupSize`\(hKernel, imageWidth, imageHeight, 1, &groupSizeX, &groupSizeY, nullptr);
       :ref:`zeKernelSetGroupSize`\(hKernel, groupSizeX, groupSizeY, 1);

       // query the maximum cooperative kernel launch for the kernel
       uint32_t maxGroupCount;
       :ref:`zeKernelSuggestMaxCooperativeGroupCount`\(hKernel, &maxGroupCount);

       // the total group count must be smaller than the queried maximum
       assert(numGroupsX * numGroupsY * numGroupsZ < maxGroupCount);

       :ref:`ze-group-count-t` launchArgs = { numGroupsX, numGroupsY, numGroupsZ };

       // Append launch cooperative kernel
       :ref:`zeCommandListAppendLaunchCooperativeKernel`\(hCommandList, hKernel, &launchArgs, nullptr, 0, nullptr);


Sampler
-------

The API supports Sampler objects that represent state needed for sampling images from within
kernels. The :ref:`zeSamplerCreate` function takes a sampler descriptor (:ref:`ze-sampler-desc-t`\):

+-----------------------------------+-----------------------------------------+
| Sampler Field                     | Description                             |
+===================================+=========================================+
| Address Mode                      | Determines how out-of-bounds            |
|                                   | accesses are handled. See               |
|                                   | :ref:`ze-sampler-address-mode-t`\.      |
+-----------------------------------+-----------------------------------------+
| Filter Mode                       | Specifies which filtering mode to       |
|                                   | use. See                                |
|                                   | :ref:`ze-sampler-filter-mode-t`\.       |
+-----------------------------------+-----------------------------------------+
| Normalized                        | Specifies whether coordinates for       |
|                                   | addressing image are normalized         |
|                                   | [0,1] or not.                           |
+-----------------------------------+-----------------------------------------+

The following pseudo-code demonstrates the creation of a sampler object and passing it as a kernel argument:

.. parsed-literal::

       // Setup sampler for linear filtering and clamp out of bounds accesses to edge.
       :ref:`ze-sampler-desc-t` desc = {
           :ref:`ZE_STRUCTURE_TYPE_SAMPLER_DESC <ze-structure-type-t>`\,
           nullptr,
           :ref:`ZE_SAMPLER_ADDRESS_MODE_CLAMP <ze-sampler-address-mode-t>`\,
           :ref:`ZE_SAMPLER_FILTER_MODE_LINEAR <ze-sampler-filter-mode-t>`\,
           false
           };
       :ref:`ze-sampler-handle-t` sampler;
       :ref:`zeSamplerCreate`\(hContext, hDevice, &desc, &sampler);
       ...

       // The sampler can be passed as a kernel argument.
       :ref:`zeKernelSetArgumentValue`\(hKernel, 0, sizeof(:ref:`ze-sampler-handle-t`\), &sampler);

       // Append launch kernel
       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel, &launchArgs, nullptr, 0, nullptr);

Formatted Output
----------------

The API supports the ability to print formatted output from a kernel using functions such as ``printf``.
Calls to print formatted output will cause data to be written to an internal buffer, where the size of the internal buffer is given by :ref:`ze-device-module-properties-t`\.printfBufferSize.
When the internal buffer becomes full, additional calls to print formatted output will return an error code.

There is no ordering guarantee for the formatted output.
If multiple work-items make multiple calls to ``printf``, the output from one work-item may appear intermixed with output from other work-items.

On some devices, the internal buffer may not contain the formatted output itself, and instead the formatting may occur on the host.
Additionally, the final formatting may not occur and the output may not be flushed to the output stream until the event associated with the kernel launch is complete.
To ensure all output has been flushed to the output stream, wait on the event associated with the kernel launch, or wait for the kernel launch to complete using a coarser-grained synchronization method such as :ref:`zeFenceHostSynchronize` or :ref:`zeCommandQueueSynchronize`\.

Advanced
========

Environment Variables
---------------------

The following table documents the supported knobs for overriding default functional behavior.



.. list-table:: Environment Variables
   :widths: 15 35 20 30
   :header-rows: 1

   * - Category
     - Name
     - Values
     - Description
   * - Device
     - ZE_FLAT_DEVICE_HIERARCHY
     - {**COMPOSITE**, FLAT, COMBINED}
     - Defines device hierarchy model exposed by Level Zero driver implementation
   * -
     - ZE_AFFINITY_MASK
     - list
     - Forces driver to only report devices (and sub-devices) as specified by values
   * -
     - ZE_ENABLE_PCI_ID_DEVICE_ORDER
     - {**0**, 1}
     - Forces driver to report devices from lowest to highest PCI bus ID
   * - Memory
     - ZE_SHARED_FORCE_DEVICE_ALLOC
     - {**0**, 1}
     - Forces all shared allocations into device memory
   * - Drivers
     - ZEL_DRIVERS_ORDER
     - string
     - Defines ordering of drivers reported to user. See Driver Ordering section for syntax details.

.. _driver-ordering:

Driver Ordering
~~~~~~~~~~~~~~~~

The Level Zero Runtime provides the ability to change the default driver used in "zer" Level Zero Runtime APIs through an environment variable to enable flexible driver selection and ordering.

This environment variable is read by the Level Zero Loader to determine the order in which drivers are initialized and used.

A robust driver selector is created considering multiple drivers of different types with the following supported syntax:

1. **Specify specific type and index within that type:**
   ``ZEL_DRIVERS_ORDER=<driver_type>:<driver_index>[,<driver_type>:<driver_index>]``

2. **Specify specific type:**
   ``ZEL_DRIVERS_ORDER=<driver_type>[,<driver_type>]``

3. **Specify only the driver index (Refers to the original global driver index):**
   ``ZEL_DRIVERS_ORDER=<driver_index>[,<driver_index>]``

**Supported Driver Types:**

- ``DISCRETE_GPU_ONLY``
- ``GPU``
- ``INTEGRATED_GPU_ONLY``
- ``NPU``

This allows ordering all the drivers or reordering the drivers with those specified at the front. Due to reliance of other libraries that drivers are not "masked", one cannot mask drivers and devices through an environment variable read at the loader level.
Devices or driver types not explicitly specified in the ``ZEL_DRIVERS_ORDER`` environment variable will still be exposed by the Level Zero Loader, but will appear at the end of the driver list in their default order.

**Example Usage**

1. ``ZEL_DRIVERS_ORDER = DISCRETE_GPU_ONLY:1, NPU``

   On a system with 2 GPU Drivers (discrete:0, discrete:1) and 1 NPU Driver, where the default order is : Discrete:0, Discrete:1, NPU, this setting will change the order to:

   - Discrete:1, NPU:0, Discrete:0
   - Index 0 used in zer == Discrete:1

2. ``ZEL_DRIVERS_ORDER = 2,0``

   On a system with 2 GPU Drivers (discrete, integrated) and 1 NPU Driver, where the default order is : Discrete, integrated, NPU, this setting will change the order to:

   - NPU, Discrete, Integrated
   - Index 0 used in zer == NPU

3. ``ZEL_DRIVERS_ORDER = GPU:1, NPU:0``

   On a system with 2 GPU Drivers (discrete, integrated) and 1 NPU Driver, where the default order is : Discrete, Integrated, NPU, and the indexes per type are:

   - GPU: Discrete, Integrated
   - NPU: NPU

   Resulting order:

   - Integrated, NPU, Discrete
   - Index 0 used in zer == Integrated

4. ``ZEL_DRIVERS_ORDER = NPU``

   On a system with 2 GPU Drivers (discrete, integrated) and 1 NPU Driver, where the default order is : Discrete, integrated, NPU, this setting will change the order to:

   - NPU, Discrete, Integrated
   - Index 0 used in zer == NPU

**Device Discovery Tool**

For debugging and system inspection purposes, you can use the ``show_devices_l0`` tool from the Intel compute-benchmarks repository to easily view driver information and device properties on your system:

.. parsed-literal::

   # Clone and build the compute-benchmarks repository
   git clone https://github.com/intel/compute-benchmarks.git
   cd compute-benchmarks
   mkdir build && cd build
   cmake ..
   make show_devices_l0

   # Run the tool to display driver index, driver type, and device information
   ./source/tools/show_devices_l0

This tool will display:

- Driver index and driver type for each Level-Zero driver
- Device properties including device type, name, and capabilities
- Sub-device information if available
- Memory properties and other device-specific details

The ``show_devices_l0`` tool provides a convenient way to inspect the Level-Zero driver and device hierarchy, which is particularly useful when configuring driver ordering with the ``ZEL_DRIVERS_ORDER`` environment variable.


Device Hierarchy
~~~~~~~~~~~~~~~~

ZE_FLAT_DEVICE_HIERARCHY allows users to select the device hierarchy model with which the underlying hardware is exposed and the types of devices returned with :ref:`zeDeviceGet`\.

When setting to `COMPOSITE`, :ref:`zeDeviceGet` returns all the devices that do not have a root-device. Traversing the device hierarchy is possible by querying sub-devices with :ref:`zeDeviceGetSubDevices` and root-devices with :ref:`zeDeviceGetRootDevice`\. Driver implementation may perform implicit optimizations to submissions and allocations done in the root-devices.

When setting to `FLAT`, :ref:`zeDeviceGet` returns all the devices that do not have sub-devices. Traversing the device hierarchy is **not** possible, with :ref:`zeDeviceGetSubDevices` returning always a count of 0 device handles and :ref:`zeDeviceGetRootDevice` returning nullptr. This mode allows Level Zero driver implementations to optimize execution and memory allocations by removing any overhead required to account for simultaneous use of root-devices and sub-devices in the same application.

When setting to `COMBINED`, :ref:`zeDeviceGet` returns all the devices that do not have sub-devices. Traversing the device hierarchy is possible by querying sub-devices with :ref:`zeDeviceGetSubDevices` and root-devices with :ref:`zeDeviceGetRootDevice`\. Driver implementation may perform implicit optimizations to submissions and allocations done in the root-devices.

Devices returned by SYSMAN APIs are not affected by ZE_FLAT_DEVICE_HIERARCHY and always return the top-level device handles corresponding to the physical devices.


Affinity Mask
~~~~~~~~~~~~~

The affinity mask allows an application or tool to restrict which devices, and sub-devices, are visible to 3rd-party libraries or applications in another process, respectively.
The affinity mask affects the number of handles returned from :ref:`zeDeviceGet` and :ref:`zeDeviceGetSubDevices`\.
The affinity mask is specified via an environment variable as a comma-separated list of device and/or subdevice ordinals.
The values are specific to system configuration; e.g., the number of devices and the number of sub-devices for each device.
The values are specific to the order in which devices are reported by the driver; i.e., the first device maps to ordinal 0, the second device to ordinal 1, and so forth.
If the affinity mask is not set, then all devices and sub-devices are reported; as is the default behavior.

The affinity mask masks the devices as defined by value set in the ZE_FLAT_DEVICE_HIERARCHY environment variable, i.e., a Level Zero driver shall read
first ZE_FLAT_DEVICE_HIERARCHY to determine the device handles to be used by the application and then interpret the values passed in ZE_AFFINITY_MASK
based on the device model selected.

The order of the devices reported by the :ref:`zeDeviceGet` is implementation-specific and not affected by the order of devices in the affinity mask.

The order of the devices reported by the :ref:`zeDeviceGet` can be forced to be consistent by setting the ZE_ENABLE_PCI_ID_DEVICE_ORDER environment variable.


The following examples demonstrate proper usage for a system configuration composed of two physical devices, each of which can be further
sub-divided into four smaller devices. For the purpose of these examples, we will refer to the two physical devices as `parent devices`
and to the smaller sub-devices as `tiles`.

When setting the ZE_AFFINITY_MASK with different values, and ZE_FLAT_DEVICE_HIERARCHY to `COMPOSITE`, the following scenarios may occur:

ZE_AFFINITY_MASK = `0, 1`: all parent devices and tiles are reported (same as default):

+---------------+------+---------+----------------------------------------+
| Parent Device | Tile | Exposed | Device Handle Used                     |
+===============+======+=========+========================================+
|       0       |  0   |  Yes    | Device handle 0, sub-device handle 0   |
+---------------+------+---------+----------------------------------------+
|       0       |  1   |  Yes    | Device handle 0, sub-device handle 1   |
+---------------+------+---------+----------------------------------------+
|       0       |  2   |  Yes    | Device handle 0, sub-device handle 2   |
+---------------+------+---------+----------------------------------------+
|       0       |  3   |  Yes    | Device handle 0, sub-device handle 3   |
+---------------+------+---------+----------------------------------------+
|       1       |  0   |  Yes    | Device handle 1, sub-device handle 0   |
+---------------+------+---------+----------------------------------------+
|       1       |  1   |  Yes    | Device handle 1, sub-device handle 1   |
+---------------+------+---------+----------------------------------------+
|       1       |  2   |  Yes    | Device handle 1, sub-device handle 2   |
+---------------+------+---------+----------------------------------------+
|       1       |  3   |  Yes    | Device handle 1, sub-device handle 3   |
+---------------+------+---------+----------------------------------------+

ZE_AFFINITY_MASK = `0`: only parent device 0 is reported as device handle 0, with all its tiles reported as sub-device handles:

+---------------+------+---------+----------------------------------------+
| Parent Device | Tile | Exposed | Device Handle Used                     |
+===============+======+=========+========================================+
|       0       |  0   |  Yes    | Device handle 0, sub-device handle 0   |
+---------------+------+---------+----------------------------------------+
|       0       |  1   |  Yes    | Device handle 0, sub-device handle 1   |
+---------------+------+---------+----------------------------------------+
|       0       |  2   |  Yes    | Device handle 0, sub-device handle 2   |
+---------------+------+---------+----------------------------------------+
|       0       |  3   |  Yes    | Device handle 0, sub-device handle 3   |
+---------------+------+---------+----------------------------------------+
|       1       |  0   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  1   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  2   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  3   |  No     |                                        |
+---------------+------+---------+----------------------------------------+


ZE_AFFINITY_MASK = `1`: only parent device 1 is reported as device handle 0, with all its tiles reported as sub-device handles:

+---------------+------+---------+----------------------------------------+
| Parent Device | Tile | Exposed | Device Handle Used                     |
+===============+======+=========+========================================+
|       0       |  0   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  1   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  2   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  3   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  0   |  Yes    | Device handle 0, sub-device handle 0   |
+---------------+------+---------+----------------------------------------+
|       1       |  1   |  Yes    | Device handle 0, sub-device handle 1   |
+---------------+------+---------+----------------------------------------+
|       1       |  2   |  Yes    | Device handle 0, sub-device handle 2   |
+---------------+------+---------+----------------------------------------+
|       1       |  3   |  Yes    | Device handle 0, sub-device handle 3   |
+---------------+------+---------+----------------------------------------+


ZE_AFFINITY_MASK = `0.0`: only tile 0 in parent device 0 is reported as device handle 0:

+---------------+------+---------+----------------------------------------+
| Parent Device | Tile | Exposed | Device Handle Used                     |
+===============+======+=========+========================================+
|       0       |  0   |  Yes    | Device handle 0                        |
+---------------+------+---------+----------------------------------------+
|       0       |  1   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  2   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  3   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  0   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  1   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  2   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  3   |  No     |                                        |
+---------------+------+---------+----------------------------------------+


ZE_AFFINITY_MASK = `1.1, 1.2`: only parent device 1 is reported as device handle 0; with its tiles 1 and 2 reported as its sub-devices 0 and 1, respectively:

+---------------+------+---------+----------------------------------------+
| Parent Device | Tile | Exposed | Device Handle Used                     |
+===============+======+=========+========================================+
|       0       |  0   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  1   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  2   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  3   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  0   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  1   |  Yes    | Device handle 0, sub-device handle 0   |
+---------------+------+---------+----------------------------------------+
|       1       |  2   |  Yes    | Device handle 0, sub-device handle 1   |
+---------------+------+---------+----------------------------------------+
|       1       |  3   |  No     |                                        |
+---------------+------+---------+----------------------------------------+


ZE_AFFINITY_MASK = `0.2, 1.3, 1.0, 0.3`: both parent devices 0 and 1 are reported as device handles 0 and 1, respectively; parent device 0 reports its tiles 2 and 3 as sub-devices 0 and 1, respectively; parent device 1 reports tiles 0 and 3 as sub-devices 0 and 1, respectively; the order is unchanged:

+---------------+------+---------+----------------------------------------+
| Parent Device | Tile | Exposed | Device Handle Used                     |
+===============+======+=========+========================================+
|       0       |  0   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  1   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  2   |  Yes    | Device handle 0, sub-device handle 0   |
+---------------+------+---------+----------------------------------------+
|       0       |  3   |  Yes    | Device handle 0, sub-device handle 1   |
+---------------+------+---------+----------------------------------------+
|       1       |  0   |  Yes    | Device handle 1, sub-device handle 0   |
+---------------+------+---------+----------------------------------------+
|       1       |  1   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  2   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  3   |  Yes    | Device handle 1, sub-device handle 1   |
+---------------+------+---------+----------------------------------------+


The following examples show the use of different values in the ZE_AFFINITY_MASK when setting ZE_FLAT_DEVICE_HIERARCHY to `FLAT`, in the
same system with two parent devices and four tiles each. When setting ZE_FLAT_DEVICE_HIERARCHY to `FLAT`, only the tiles are reported by
:ref:`zeDeviceGet`\, which means that in this system :ref:`zeDeviceGet` would report up to 8 device handles, with device handles 0 to 3 corresponding
to the four tiles in parent device 0, and device handles 4 to 7 corresponding to the four tiles in parent device 1:

ZE_AFFINITY_MASK = `0, 1, 2, 3, 4, 5, 6, 7`: all tiles are reported as device handles by :ref:`zeDeviceGet` (same as default):

+---------------+------+---------+----------------------------------------+
| Parent Device | Tile | Exposed | Device Handle Used                     |
+===============+======+=========+========================================+
|       0       |  0   |  Yes    | Device handle 0                        |
+---------------+------+---------+----------------------------------------+
|       0       |  1   |  Yes    | Device handle 1                        |
+---------------+------+---------+----------------------------------------+
|       0       |  2   |  Yes    | Device handle 2                        |
+---------------+------+---------+----------------------------------------+
|       0       |  3   |  Yes    | Device handle 3                        |
+---------------+------+---------+----------------------------------------+
|       1       |  0   |  Yes    | Device handle 4                        |
+---------------+------+---------+----------------------------------------+
|       1       |  1   |  Yes    | Device handle 5                        |
+---------------+------+---------+----------------------------------------+
|       1       |  2   |  Yes    | Device handle 6                        |
+---------------+------+---------+----------------------------------------+
|       1       |  3   |  Yes    | Device handle 7                        |
+---------------+------+---------+----------------------------------------+


ZE_AFFINITY_MASK = `0`: only tile 0 in parent device 0 is reported as device handle 0:

+---------------+------+---------+----------------------------------------+
| Parent Device | Tile | Exposed | Device Handle Used                     |
+===============+======+=========+========================================+
|       0       |  0   |  Yes    | Device handle 0                        |
+---------------+------+---------+----------------------------------------+
|       0       |  1   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  2   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  3   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  0   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  1   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  2   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  3   |  No     |                                        |
+---------------+------+---------+----------------------------------------+


ZE_AFFINITY_MASK = `1`: only tile 1 in parent device 0 is reported as device handle 0.

+---------------+------+---------+----------------------------------------+
| Parent Device | Tile | Exposed | Device Handle Used                     |
+===============+======+=========+========================================+
|       0       |  0   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  1   |  Yes    | Device handle 0                        |
+---------------+------+---------+----------------------------------------+
|       0       |  2   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  3   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  0   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  1   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  2   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  3   |  No     |                                        |
+---------------+------+---------+----------------------------------------+


ZE_AFFINITY_MASK = `0, 4`: tile 0 from parent device 0 is reported as device handle 0 and tile 0 in parent device 1 is reported as device handle 1:

+---------------+------+---------+----------------------------------------+
| Parent Device | Tile | Exposed | Device Handle Used                     |
+===============+======+=========+========================================+
|       0       |  0   |  Yes    | Device handle 0                        |
+---------------+------+---------+----------------------------------------+
|       0       |  1   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  2   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  3   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  0   |  Yes    | Device handle 1                        |
+---------------+------+---------+----------------------------------------+
|       1       |  1   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  2   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  3   |  No     |                                        |
+---------------+------+---------+----------------------------------------+


ZE_AFFINITY_MASK = `1, 2, 7`: tile 1 from parent device 0 is reported as device handle 0, tile 2 in parent device 0 is reported as device handle 1, and tile 3 in parent device 1 is reported as device handle 2:

+---------------+------+---------+----------------------------------------+
| Parent Device | Tile | Exposed | Device Handle Used                     |
+===============+======+=========+========================================+
|       0       |  0   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       0       |  1   |  Yes    | Device handle 0                        |
+---------------+------+---------+----------------------------------------+
|       0       |  2   |  Yes    | Device handle 1                        |
+---------------+------+---------+----------------------------------------+
|       0       |  3   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  0   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  1   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  2   |  No     |                                        |
+---------------+------+---------+----------------------------------------+
|       1       |  3   |  Yes    | Device handle 2                        |
+---------------+------+---------+----------------------------------------+

ZE_AFFINITY_MASK = `0.0`: is not valid, as with ZE_FLAT_DEVICE_HIERARCHY set to `FLAT`, the device handles reported by :ref:`zeDeviceGet` are those which do not contain further sub-devices.

Sub-Device Support
------------------

The API allows support for sub-devices which can enable finer-grained control of scheduling and memory allocation to a sub-partition of the device.
There are functions to query and obtain sub-devices, but outside of these functions there are no distinctions between sub-devices and devices.
Sub-devices are not required to represent unique partitions of a device; i.e. multiple sub-devices may share the same physical hardware.
Furthermore, a sub-device can be partitioned into more sub-devices; e.g. down to a single slice.

Use :ref:`zeDeviceGetSubDevices` to confirm sub-devices are supported and to obtain a sub-device handle.
There are additional device properties in :ref:`ze-device-properties-t` for sub-devices.
These can be used to confirm a device is a sub-device and to query the sub-device id.
This may be used by libraries to determine if an input device handle represents a device or sub-device.

A driver is required to make device memory allocations on the parent device visible to its sub-devices.
However, when using a sub-device handle, the driver will attempt to place any device memory allocations in the local memory that is attached to the sub-device.
These allocations are only visible to the sub-device, its sub-devices, and so forth.
If the API call returns :ref:`ZE_RESULT_ERROR_OUT_OF_DEVICE_MEMORY <ze-result-t>`\, then the application may attempt to retry using the parent device.

When creating command queues for a sub-device,
the application must determine the ordinal from calling :ref:`zeDeviceGetCommandQueueGroupProperties` using the sub-device handle.
See :ref:`ze-command-queue-desc-t` for more details.

A 16-byte unique device identifier (uuid) can be obtained for a device
or sub-device using :ref:`zeDeviceGetProperties`\.

.. parsed-literal::

       // Query for all sub-devices of the device
       uint32_t subdeviceCount = 0;
       :ref:`zeDeviceGetSubDevices`\(hDevice, &subdeviceCount, nullptr);

       :ref:`ze-device-handle-t`\* allSubDevices = allocate(subdeviceCount * sizeof(:ref:`ze-device-handle-t`\));
       :ref:`zeDeviceGetSubDevices`\(hDevice, &subdeviceCount, &allSubDevices);

       // Desire is to allocate and dispatch work to sub-device 2.
       assert(subdeviceCount >= 3);
       :ref:`ze-device-handle-t` hSubdevice = allSubDevices[2];

       // Query sub-device properties.
       :ref:`ze-device-properties-t` subdeviceProps {};
       subDeviceProps.stype = :ref:`ZE_STRUCTURE_TYPE_DEVICE_PROPERTIES_1_2 <ze-structure-type-t>`\; // :ref:`ZE_STRUCTURE_TYPE_DEVICE_PROPERTIES <ze-structure-type-t>` deprecated since 1.17
       :ref:`zeDeviceGetProperties`\(hSubdevice, &subdeviceProps);

       assert(subdeviceProps.flags & :ref:`ZE_DEVICE_PROPERTY_FLAG_SUBDEVICE <ze-device-property-flags-t>`\); // Ensure that we have a handle to a sub-device.
       assert(subdeviceProps.subdeviceId == 2);    // Ensure that we have a handle to the sub-device we asked for.

       void* pMemForSubDevice2;
       :ref:`zeMemAllocDevice`\(hContext, &desc, memSize, sizeof(uint32_t), hSubdevice, &pMemForSubDevice2);
       ...

.. _device-residency:

Device Residency
----------------

For devices that do not support page-faults, the driver must ensure that all pages that will be accessed by the kernel are resident before program execution.
This can be determined by checking :ref:`ze-device-properties-t`\.flags for :ref:`ZE_DEVICE_PROPERTY_FLAG_ONDEMANDPAGING <ze-device-property-flags-t>`\.

In most cases, the driver implicitly handles residency of allocations for device access.
This can be done by inspecting API parameters, including kernel arguments.
However, in cases where the devices does **not** support page-faulting *and* the driver is incapable of determining whether an allocation will be accessed by the device,
such as multiple levels of indirection, there are two methods available:

1. The application may set the :ref:`ZE_KERNEL_FLAG_FORCE_RESIDENCY <ze-kernel-flags-t>` flag during program creation to force all device allocations of the device that executes the kernel to be resident during execution.

    + The application should specify which allocation types will be indirectly accessed, using :ref:`zeKernelSetIndirectAccess` and the following flags, to optimize which allocations are made resident.

        * :ref:`ZE_KERNEL_INDIRECT_ACCESS_FLAG_HOST <ze-kernel-indirect-access-flags-t>`
        * :ref:`ZE_KERNEL_INDIRECT_ACCESS_FLAG_DEVICE <ze-kernel-indirect-access-flags-t>`
        * :ref:`ZE_KERNEL_INDIRECT_ACCESS_FLAG_SHARED <ze-kernel-indirect-access-flags-t>`

    + If the driver is unable to make all allocations resident, then the call to :ref:`zeCommandQueueExecuteCommandLists` will return :ref:`ZE_RESULT_ERROR_OUT_OF_DEVICE_MEMORY <ze-result-t>`

2. Explicit :ref:`zeContextMakeMemoryResident` APIs are included for the application to dynamically change residency as needed.

    + If the application over-commits device memory, then a call to :ref:`zeContextMakeMemoryResident` will return :ref:`ZE_RESULT_ERROR_OUT_OF_DEVICE_MEMORY <ze-result-t>`

If the application does not properly manage residency for these cases then the device may experience unrecoverable page-faults.

Implicit residency does not extend to device and shared allocations of another device, including memory opened with :ref:`zeMemOpenIpcHandle` on another device.
The driver makes such an allocation resident on the device that executes the command only for pointers passed to an append operation or set by :ref:`zeCommandListUpdateMutableCommandsExt`\, such as a kernel argument or a copy operand.
Setting :ref:`ZE_KERNEL_FLAG_FORCE_RESIDENCY <ze-kernel-flags-t>` or the :ref:`zeKernelSetIndirectAccess` flags does not make such allocations resident.
For indirect access to such an allocation, the application must call :ref:`zeContextMakeMemoryResident`\(hContext, hDevice, ptr, size) with ``hDevice`` set to the device that executes the kernel.

The following pseudo-code demonstrates a sequence for using coarse-grain residency control for indirect arguments:

.. parsed-literal::

       struct node {
           node* next;
       };
       node* begin = nullptr;
       :ref:`zeMemAllocHost`\(hContext, &desc, sizeof(node), 1, &begin);
       :ref:`zeMemAllocHost`\(hContext, &desc, sizeof(node), 1, &begin->next);
       :ref:`zeMemAllocHost`\(hContext, &desc, sizeof(node), 1, &begin->next->next);

       // 'begin' is passed as kernel argument and appended into command list
       :ref:`zeKernelSetIndirectAccess`\(hKernel, :ref:`ZE_KERNEL_INDIRECT_ACCESS_FLAG_HOST <ze-kernel-indirect-access-flags-t>`\);
       :ref:`zeKernelSetArgumentValue`\(hKernel, 0, sizeof(node*), &begin);
       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel, &launchArgs, nullptr, 0, nullptr);

       ...

       :ref:`zeCommandQueueExecuteCommandLists`\(hCommandQueue, 1, &hCommandList, nullptr);
       ...

The following pseudo-code demonstrates a sequence for using fine-grain residency control for indirect arguments:

.. parsed-literal::

       struct node {
           node* next;
       };
       node* begin = nullptr;
       :ref:`zeMemAllocHost`\(hContext, &desc, sizeof(node), 1, &begin);
       :ref:`zeMemAllocHost`\(hContext, &desc, sizeof(node), 1, &begin->next);
       :ref:`zeMemAllocHost`\(hContext, &desc, sizeof(node), 1, &begin->next->next);

       // 'begin' is passed as kernel argument and appended into command list
       :ref:`zeKernelSetArgumentValue`\(hKernel, 0, sizeof(node*), &begin);
       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel, &launchArgs, nullptr, 0, nullptr);
       ...

       // Make indirect allocations resident before enqueuing
       :ref:`zeContextMakeMemoryResident`\(hContext, hDevice, begin->next, sizeof(node));
       :ref:`zeContextMakeMemoryResident`\(hContext, hDevice, begin->next->next, sizeof(node));

       :ref:`zeCommandQueueExecuteCommandLists`\(hCommandQueue, 1, &hCommandList, hFence);

       // wait until complete
       :ref:`zeFenceHostSynchronize`\(hFence, UINT64_MAX);

       // Finally, evict to free device resources
       :ref:`zeContextEvictMemory`\(hContext, hDevice, begin->next, sizeof(node));
       :ref:`zeContextEvictMemory`\(hContext, hDevice, begin->next->next, sizeof(node));
       ...

Interoperability with Other APIs
--------------------------------
Level-Zero includes general-purpose interoperability mechanisms for
memory allocations (both images and device memory) and modules.

Memory allocations may be shared between Level-Zero and other APIs via
:ref:`external-memory`.
Level-Zero supports exporting memory allocations for use in other APIs
and importing memory allocations from other APIs.

Modules may be shared between Level-Zero and other APIs via native
format binaries, see :ref:`zeModuleGetNativeBinary` and :ref:`ZE_MODULE_FORMAT_NATIVE <ze-module-format-t>`\.

The following pseudo-code demonstrates interoperability with OpenCL *from* a OpenCL cl_program *to* a Level-Zero Kernel:

.. parsed-literal::

        void* clDeviceBinary;
        size_t clDeviceBinarySize;
        clGetProgramInfo(cl_program, CL_PROGRAM_BINARIES, clDeviceBinary, &clDeviceBinarySize);

        :ref:`ze-module-desc-t` desc = {
            :ref:`ZE_STRUCTURE_TYPE_MODULE_DESC <ze-structure-type-t>`\,
            nullptr,
            :ref:`ZE_MODULE_FORMAT_NATIVE <ze-module-format-t>`\,
            clDeviceBinarySize,
            clDeviceBinary
        };
        :ref:`zeModuleCreate`\(hContext, hDevice, &desc, &hModule, nullptr);
        :ref:`zeKernelCreate`\(hModule, nullptr, hKernel); // same Kernel as OpenCL in Level-Zero


.. _inter-process-communication:

Inter-Process Communication
---------------------------

The API allows sharing of memory objects across different device
processes. Since each process has its own virtual address space, there
is no guarantee that the same virtual address will be available when the
memory object is shared in new process. There are a set of APIs that
makes it easier to share the memory objects with ease.

There are two types of Inter-Process Communication (IPC) APIs for using
Level-Zero allocations across processes:

1. :ref:`Memory<memory-1>`
2. :ref:`Events<events-1>`

.. _memory-1:

Memory
~~~~~~

Physical memory handles (``:ref:`ze-physical-mem-handle-t`\``) may be used as the source for IPC handles
in both :ref:`zeMemGetIpcHandle` and :ref:`zeMemGetIpcHandleWithProperties`\. There are two ways to obtain an
IPC handle backed by physical memory:

1. **Direct from a mapped virtual address**: After mapping a physical memory object to a virtual
   address using :ref:`zeVirtualMemMap`\, the mapped virtual address pointer can be passed directly to
   :ref:`zeMemGetIpcHandle` or :ref:`zeMemGetIpcHandleWithProperties`\. Only one physical memory object may
   be associated with a single IPC handle at a time, unless a
   ``:ref:`ze-ipc-phys-mem-handle-range-ext-desc-t`\`` is chained via ``pNext`` to capture a range
   spanning multiple physical memory objects into a single IPC handle (see the
   :ref:`IPC Physical Memory Range Extension <ZE_extension_ipc_phys_mem_handle_range>`).

2. **From a physical memory handle allocated via** ``:ref:`zePhysicalMemCreate`\``: The handle returned
   from :ref:`zePhysicalMemCreate` can be used to obtain an IPC handle via :ref:`zeMemGetIpcHandleWithProperties`\.

When an IPC handle backed by physical memory is opened in the receiving process via
:ref:`zeMemOpenIpcHandle`\, the driver assigns a new virtual address in the importing process that maps
to the underlying physical memory. No prior :ref:`zeVirtualMemReserve` or :ref:`zeVirtualMemMap` call is
required in the importing process.

.. note::
   The driver must not release the underlying physical memory until all IPC handles referencing
   it have been closed via :ref:`zeMemCloseIpcHandle` or returned via :ref:`zeMemPutIpcHandle`\. Applications
   should ensure that all receiving processes close their IPC handles before the originating process
   frees the allocation.

The following code examples demonstrate how to use the memory IPC APIs:

1. First, the allocation is made, packaged, and sent on the sending
   process:

.. parsed-literal::

       void* dptr = nullptr;
       :ref:`zeMemAllocDevice`\(hContext, &desc, size, alignment, hDevice, &dptr);

       :ref:`ze-ipc-mem-handle-t` hIPC;
       :ref:`zeMemGetIpcHandle`\(hContext, dptr, &hIPC);

       // NOTE: Transferring IPC handles is not a Level Zero API. The application is responsible
       // for sending the handle to the receiving process using its preferred out of band method
       // (e.g., Shared memory, TCP/IP, fabric, etc.)


2. Next, the allocation is received and un-packaged on the receiving
   process:

.. parsed-literal::

       // NOTE: Receiving IPC handles is not a Level Zero API. The application is responsible
       // for receiving the handle from the sending process using its preferred out of band method
       // (e.g., Shared memory, TCP/IP, fabric, etc.)
       :ref:`ze-ipc-mem-handle-t` hIPC;

       void* dptr = nullptr;
       :ref:`zeMemOpenIpcHandle`\(hContext, hDevice, hIPC, 0, &dptr);


3. Each process may now refer to the same device memory allocation via its ``dptr``.
   Note, there is no guaranteed address equivalence for the values of ``dptr`` in each process.

4. To cleanup, first close the handle in the receiving process:

.. parsed-literal::

       :ref:`zeMemCloseIpcHandle`\(hContext, dptr);


5. Finally, return the IPC handle to the driver with  :ref:`zeMemPutIpcHandle` and
   free the device pointer in the sending process. If :ref:`zeMemPutIpcHandle` is not called,
   any actions performed by that call are eventually done by :ref:`zeMemFree`\.

.. parsed-literal::

       :ref:`zeMemPutIpcHandle`\(hContext, hIpc);
       :ref:`zeMemFree`\(hContext, dptr);

IPC with Physical Memory — Direct Handle
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

This example demonstrates passing a physical memory handle directly to :ref:`zeMemGetIpcHandle` without
any prior virtual address reservation or mapping. The physical handle is cast to ``void*`` and
passed directly as the ``ptr`` argument. No VA mapping is needed in the sending process.
The receiving process gets a virtual address assigned automatically when it opens the handle.

**Sending process:**

.. parsed-literal::

       // Create a physical memory object on the sending device
       size_t pageSize;
       size_t allocationSize = 1048576; // 1MB
       :ref:`zeVirtualMemQueryPageSize`\(hContext, hDevice, allocationSize, &pageSize);
       size_t physicalSize = align(allocationSize, pageSize);

       :ref:`ze-physical-mem-desc-t` pmemDesc = {
           :ref:`ZE_STRUCTURE_TYPE_PHYSICAL_MEM_DESC <ze-structure-type-t>`\,
           nullptr,
           0, // flags
           physicalSize
       };
       :ref:`ze-physical-mem-handle-t` hPhysicalMem;
       :ref:`zePhysicalMemCreate`\(hContext, hDevice, &pmemDesc, &hPhysicalMem);

       // Cast the physical memory handle directly to void* — no VirtualMemReserve
       // or VirtualMemMap is required in the sending process.
       :ref:`ze-ipc-mem-handle-t` hIPC;
       :ref:`zeMemGetIpcHandle`\(hContext, (void*)hPhysicalMem, &hIPC);

       // NOTE: Transferring IPC handles is not a Level Zero API. The application is responsible
       // for sending the handle to the receiving process using its preferred out of band method
       // (e.g., Shared memory, TCP/IP, fabric, etc.)

       // Cleanup in sending process (after receiving process has closed its handle)
       :ref:`zeMemPutIpcHandle`\(hContext, hIPC);
       :ref:`zePhysicalMemDestroy`\(hContext, hPhysicalMem);

**Receiving process:**

.. parsed-literal::

       // NOTE: Receiving IPC handles is not a Level Zero API. The application is responsible
       // for receiving the handle from the sending process using its preferred out of band method
       // (e.g., Shared memory, TCP/IP, fabric, etc.)
       :ref:`ze-ipc-mem-handle-t` hIPC;

       // Opening the handle assigns a new VA in this process for the physical memory.
       // No VirtualMemReserve/VirtualMemMap is needed in the receiving process.
       void* dptr = nullptr;
       :ref:`zeMemOpenIpcHandle`\(hContext, hDevice, hIPC, 0, &dptr);

       // dptr is now a valid device pointer backed by the sender's physical memory

       // Cleanup in receiving process
       :ref:`zeMemCloseIpcHandle`\(hContext, dptr);

IPC with Physical Memory — Mapped VA as IPC Source
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

This example demonstrates a scenario where the sending process maps physical memory to a virtual
address and then creates an IPC handle from that mapped VA. The IPC handle represents the single
underlying physical memory object; only one physical memory object may be associated with an
IPC handle at a time.

**Sending process:**

.. parsed-literal::

       // Create a physical memory object
       size_t pageSize;
       size_t allocationSize = 1048576; // 1MB
       :ref:`zeVirtualMemQueryPageSize`\(hContext, hDevice, allocationSize, &pageSize);
       size_t physicalSize = align(allocationSize, pageSize);

       :ref:`ze-physical-mem-desc-t` pmemDesc = {
           :ref:`ZE_STRUCTURE_TYPE_PHYSICAL_MEM_DESC <ze-structure-type-t>`\,
           nullptr,
           0, // flags
           physicalSize
       };
       :ref:`ze-physical-mem-handle-t` hPhysicalMem;
       :ref:`zePhysicalMemCreate`\(hContext, hDevice, &pmemDesc, &hPhysicalMem);

       // Reserve VA and map the physical memory to it in this (parent) process
       void* mappedPtr = nullptr;
       :ref:`zeVirtualMemReserve`\(hContext, nullptr, physicalSize, &mappedPtr);
       :ref:`zeVirtualMemMap`\(hContext, mappedPtr, physicalSize, hPhysicalMem, 0,
           :ref:`ZE_MEMORY_ACCESS_ATTRIBUTE_READWRITE <ze-memory-access-attribute-t>`\);

       // Create an IPC handle from the mapped VA in this process.
       // The IPC handle encapsulates the physical memory object that mappedPtr is backed by.
       :ref:`ze-ipc-mem-handle-t` hIPC;
       :ref:`zeMemGetIpcHandle`\(hContext, mappedPtr, &hIPC);

       // mappedPtr can be used for local compute work while also being shared via IPC
       // NOTE: Transferring IPC handles is not a Level Zero API. The application is responsible
       // for sending the handle to the receiving process using its preferred out of band method
       // (e.g., Shared memory, TCP/IP, fabric, etc.)

       // ... use mappedPtr locally ...

       // Cleanup: wait for receiving process to close its handle first,
       // then release the IPC handle and free local resources.
       :ref:`zeMemPutIpcHandle`\(hContext, hIPC);
       :ref:`zeVirtualMemUnmap`\(hContext, mappedPtr, physicalSize);
       :ref:`zeVirtualMemFree`\(hContext, mappedPtr, physicalSize);
       :ref:`zePhysicalMemDestroy`\(hContext, hPhysicalMem);

**Receiving process:**

.. parsed-literal::

       // NOTE: Receiving IPC handles is not a Level Zero API. The application is responsible
       // for receiving the handle from the sending process using its preferred out of band method
       // (e.g., Shared memory, TCP/IP, fabric, etc.)
       :ref:`ze-ipc-mem-handle-t` hIPC;

       // The driver assigns a new VA in the receiving process for the shared physical memory.
       void* dptr = nullptr;
       :ref:`zeMemOpenIpcHandle`\(hContext, hDevice, hIPC, 0, &dptr);

       // dptr is now accessible in this process and backed by the sender's physical memory

       // Cleanup
       :ref:`zeMemCloseIpcHandle`\(hContext, dptr);

.. _events-1:

Events
~~~~~~

The following code examples demonstrate how to use the event IPC APIs:

1. First, the event pool is created, packaged, and sent on the sending process:

.. parsed-literal::

       // create event pool
       :ref:`ze-event-pool-desc-t` eventPoolDesc = {
           :ref:`ZE_STRUCTURE_TYPE_EVENT_POOL_DESC <ze-structure-type-t>`\,
           nullptr,
           :ref:`ZE_EVENT_POOL_FLAG_IPC <ze-event-pool-flags-t>` | :ref:`ZE_EVENT_POOL_FLAG_HOST_VISIBLE <ze-event-pool-flags-t>`\,
           10 // count
       };
       :ref:`ze-event-pool-handle-t` hEventPool;
       :ref:`zeEventPoolCreate`\(hContext, &eventPoolDesc, 1, &hDevice, &hEventPool);

       // get IPC handle and send to another process
       :ref:`ze-ipc-event-pool-handle-t` hIpcEvent;
       :ref:`zeEventPoolGetIpcHandle`\(hEventPool, &hIpcEventPool);
       // NOTE: Transferring IPC handles is not a Level Zero API. The application is responsible
       // for sending the handle to the receiving process using its preferred out of band method
       // (e.g., Shared memory, TCP/IP, fabric, etc.)

2. Next, the event pool is received and un-packaged on the receiving process:

.. parsed-literal::

       // NOTE: Receiving IPC handles is not a Level Zero API. The application is responsible
       // for receiving the handle from the sending process using its preferred out of band method
       // (e.g., Shared memory, TCP/IP, fabric, etc.)
       :ref:`ze-ipc-event-pool-handle-t` hIpcEventPool;

       // open event pool
       :ref:`ze-event-pool-handle-t` hEventPool;
       :ref:`zeEventPoolOpenIpcHandle`\(hContext, hIpcEventPool, &hEventPool);

3. Each process may now refer to the same device event allocation via its handle:

Receiving process creates event at location

.. parsed-literal::

       :ref:`ze-event-handle-t` hEvent;
       :ref:`ze-event-desc-t` eventDesc = {
           :ref:`ZE_STRUCTURE_TYPE_EVENT_DESC <ze-structure-type-t>`\,
           nullptr,
           5, // index
           0, // no additional memory/cache coherency required on signal
           :ref:`ZE_EVENT_SCOPE_FLAG_HOST <ze-event-scope-flags-t>`\, // ensure memory coherency across device and Host after event signaled
       };
       :ref:`zeEventCreate`\(hEventPool, &eventDesc, &hEvent);

       // submit kernel and signal event when complete
       :ref:`zeCommandListAppendLaunchKernel`\(hCommandList, hKernel, &args, hEvent, 0, nullptr);
       :ref:`zeCommandListClose`\(hCommandList);
       :ref:`zeCommandQueueExecuteCommandLists`\(hCommandQueue, 1, &hCommandList, nullptr);

Sending process creates event at same location

.. parsed-literal::

       :ref:`ze-event-handle-t` hEvent;
       :ref:`ze-event-desc-t` eventDesc = {
           :ref:`ZE_STRUCTURE_TYPE_EVENT_DESC <ze-structure-type-t>`\,
           nullptr,
           5,
           0, // no additional memory/cache coherency required on signal
           :ref:`ZE_EVENT_SCOPE_FLAG_HOST <ze-event-scope-flags-t>`\, // ensure memory coherency across device and Host after event signaled
       };
       :ref:`zeEventCreate`\(hEventPool, &eventDesc, &hEvent);

       :ref:`zeEventHostSynchronize`\(hEvent, UINT64_MAX);


Note, there is no guaranteed address equivalence for the values of ``hEvent`` in each process.

4. To cleanup, first close the pool handle in the receiving process:

.. parsed-literal::

       :ref:`zeEventDestroy`\(hEvent);
       :ref:`zeEventPoolCloseIpcHandle`\(&hEventPool);

5. Finally, return the IPC handle to the driver with :ref:`zeEventPoolPutIpcHandle` and
   free the event pool in the sending process. If :ref:`zeEventPoolPutIpcHandle` is not called,
   any actions performed by that call are eventually done by :ref:`zeEventPoolDestroy`\.

.. parsed-literal::

       :ref:`zeEventDestroy`\(hEvent);
       :ref:`zeEventPoolPutIpcHandle`\(hContext, hIpcEventPool);
       :ref:`zeEventPoolDestroy`\(hEventPool);

Peer-to-Peer Access and Queries
-------------------------------

Peer to Peer API's provide capabilities to marshal data across Host to
Device, Device to Host and Device to Device. The data marshalling API
can be scheduled as asynchronous operations or can be synchronized with
kernel execution through command queues. Data coherency is maintained by
the driver without any explicit involvement from the application.

Cards may be linked together within a node by a scale-up fabric and depending on the configuration,
the fabric can support remote access, atomics, and data copies.

The following Peer-to-Peer functionalities are provided through the API:

- Check for remote memory access capability between two devices/subdevices: :ref:`zeDeviceCanAccessPeer`

       The following rules apply to :ref:`zeDeviceCanAccessPeer` queries

       + A device/subdevice is always its own peer, i.e. it can always access itself.

- Query remote memory access, atomic capabilities, logical & physical bandwidth & latency for peer-to-peer: :ref:`zeDeviceGetP2PProperties` + :ref:`ZE_experimental_bandwidth_properties`.

       The following rules apply to :ref:`zeDeviceGetP2PProperties` queries

       + A device/subdevice is always its own peer, i.e. it can always access itself and also do so atomically.

- Copy data between devices over peer-to-peer fabric: :ref:`zeCommandListAppendMemoryCopy`

Both :ref:`zeDeviceCanAccessPeer` & :ref:`zeDeviceGetP2PProperties` return the same information - do two devices support peer-to-peer access? :ref:`zeDeviceGetP2PProperties` provides more detail than :ref:`zeDeviceCanAccessPeer`\, such as support for atomics, bandwidths, latencies, etc...

Residency of Allocations of Another Device
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

With implicit residency management, a device or shared allocation of another device, including memory opened with :ref:`zeMemOpenIpcHandle` on another device,
is made resident by the driver on the accessing device only for pointers passed to an append operation or set by :ref:`zeCommandListUpdateMutableCommandsExt`\,
such as a kernel argument or a copy operand (e.g., :ref:`zeCommandListAppendLaunchKernel`\, :ref:`zeCommandListAppendMemoryCopy`\).

Setting :ref:`ZE_KERNEL_FLAG_FORCE_RESIDENCY <ze-kernel-flags-t>` or the :ref:`zeKernelSetIndirectAccess` flags does not make allocations of another device resident.
For indirect access, for example through a pointer the kernel loads from memory, the application must call
:ref:`zeContextMakeMemoryResident`\(hContext, hDevice, ptr, size) with ``hDevice`` set to the device that executes the kernel,
before the kernel is executed. See :ref:`device-residency`.

P2P Access to Physical Memory on Another Device
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

When a physical memory object resides on one device and needs to be accessed from another device,
the physical memory must first be mapped to a virtual address before it can be used in an append
operation (e.g., :ref:`zeCommandListAppendMemoryCopy`\, :ref:`zeCommandListAppendLaunchKernel`\) or in a
residency call (:ref:`zeContextMakeMemoryResident`\).

This cross-device physical memory access is only valid if :ref:`zeDeviceCanAccessPeer` returns success
for the two devices involved. Attempting to use physical memory from a device without verified P2P
access results in undefined behavior.

The following example demonstrates accessing physical memory allocated on ``hDevice1`` from a
command list created on ``hDevice0``, where P2P access between the two devices is supported:

.. parsed-literal::

       // Verify P2P access from hDevice0 to hDevice1
       ze_bool_t canAccess = ZE_FALSE;
       :ref:`zeDeviceCanAccessPeer`\(hDevice0, hDevice1, &canAccess);
       assert(canAccess == ZE_TRUE);

       // Create a physical memory object on hDevice1
       size_t pageSize;
       size_t allocationSize = 1048576; // 1MB
       :ref:`zeVirtualMemQueryPageSize`\(hContext, hDevice1, allocationSize, &pageSize);
       size_t physicalSize = align(allocationSize, pageSize);

       :ref:`ze-physical-mem-desc-t` pmemDesc1 = {
           :ref:`ZE_STRUCTURE_TYPE_PHYSICAL_MEM_DESC <ze-structure-type-t>`\,
           nullptr,
           0, // flags
           physicalSize
       };
       :ref:`ze-physical-mem-handle-t` hPhysicalMem1;
       :ref:`zePhysicalMemCreate`\(hContext, hDevice1, &pmemDesc1, &hPhysicalMem1);

       // Reserve a VA range and map the physical memory from hDevice1 to a VA
       // accessible from hDevice0 (requires P2P support).
       void* peerPtr = nullptr;
       :ref:`zeVirtualMemReserve`\(hContext, nullptr, physicalSize, &peerPtr);
       :ref:`zeVirtualMemMap`\(hContext, peerPtr, physicalSize, hPhysicalMem1, 0,
           :ref:`ZE_MEMORY_ACCESS_ATTRIBUTE_READWRITE <ze-memory-access-attribute-t>`\);

       // Allocate a local buffer on hDevice0 for the copy destination
       void* localPtr = nullptr;
       :ref:`zeMemAllocDevice`\(hContext, &deviceAllocDesc, physicalSize, 0, hDevice0, &localPtr);

       // peerPtr can now be used in a command list on hDevice0 via P2P access
       :ref:`zeCommandListAppendMemoryCopy`\(hCommandList0, localPtr, peerPtr, physicalSize,
           nullptr, 0, nullptr);
       :ref:`zeCommandListClose`\(hCommandList0);
       :ref:`zeCommandQueueExecuteCommandLists`\(hCommandQueue0, 1, &hCommandList0, nullptr);
       :ref:`zeCommandQueueSynchronize`\(hCommandQueue0, UINT64_MAX);

       // Cleanup
       :ref:`zeVirtualMemUnmap`\(hContext, peerPtr, physicalSize);
       :ref:`zeVirtualMemFree`\(hContext, peerPtr, physicalSize);
       :ref:`zePhysicalMemDestroy`\(hContext, hPhysicalMem1);
       :ref:`zeMemFree`\(hContext, localPtr);

P2P with Multiple Physical Memory Objects from Different Devices Mapped to the Same VA
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

An application may map physical memory objects from different devices into a contiguous or
adjacent virtual address range. The device that owns the command list or command queue determines
which device is the "home" device for each access:

- Accesses to VA regions backed by physical memory on the command list's own device are serviced
  locally.
- Accesses to VA regions backed by physical memory on another device are serviced via P2P, and
  are only valid if :ref:`zeDeviceCanAccessPeer` returns success for those two devices.

This pattern is useful for applications that want to present a unified VA space over heterogeneous
physical memory, letting the hardware transparently route each access based on the backing device.

The following example creates a contiguous VA range backed by physical memory from two different
devices (``hDevice0`` and ``hDevice1``). A command list on ``hDevice0`` operates on the combined
range; the first half is local, and the second half is remote (P2P):

.. parsed-literal::

       // Verify P2P access between the two devices
       ze_bool_t canAccess = ZE_FALSE;
       :ref:`zeDeviceCanAccessPeer`\(hDevice0, hDevice1, &canAccess);
       assert(canAccess == ZE_TRUE);

       size_t pageSize;
       size_t halfSize = 1048576; // 1MB per segment
       :ref:`zeVirtualMemQueryPageSize`\(hContext, hDevice0, halfSize, &pageSize);
       size_t segmentSize = align(halfSize, pageSize);
       size_t totalSize = segmentSize * 2;

       // Create physical memory on hDevice0 (local segment)
       :ref:`ze-physical-mem-desc-t` pmemDesc0 = {
           :ref:`ZE_STRUCTURE_TYPE_PHYSICAL_MEM_DESC <ze-structure-type-t>`\, nullptr, 0, segmentSize
       };
       :ref:`ze-physical-mem-handle-t` hPhysMem0;
       :ref:`zePhysicalMemCreate`\(hContext, hDevice0, &pmemDesc0, &hPhysMem0);

       // Create physical memory on hDevice1 (remote segment, accessed via P2P)
       :ref:`ze-physical-mem-desc-t` pmemDesc1 = {
           :ref:`ZE_STRUCTURE_TYPE_PHYSICAL_MEM_DESC <ze-structure-type-t>`\, nullptr, 0, segmentSize
       };
       :ref:`ze-physical-mem-handle-t` hPhysMem1;
       :ref:`zePhysicalMemCreate`\(hContext, hDevice1, &pmemDesc1, &hPhysMem1);

       // Reserve a contiguous VA range large enough to hold both segments
       void* vaBase = nullptr;
       :ref:`zeVirtualMemReserve`\(hContext, nullptr, totalSize, &vaBase);

       // Map first half of the VA range to hDevice0's physical memory (local)
       :ref:`zeVirtualMemMap`\(hContext, vaBase, segmentSize, hPhysMem0, 0,
           :ref:`ZE_MEMORY_ACCESS_ATTRIBUTE_READWRITE <ze-memory-access-attribute-t>`\);

       // Map second half of the VA range to hDevice1's physical memory (P2P)
       void* vaSecondHalf = (uint8_t*)vaBase + segmentSize;
       :ref:`zeVirtualMemMap`\(hContext, vaSecondHalf, segmentSize, hPhysMem1, 0,
           :ref:`ZE_MEMORY_ACCESS_ATTRIBUTE_READWRITE <ze-memory-access-attribute-t>`\);

       // A command list created on hDevice0 can use both halves of the VA range.
       // - Accesses to vaBase..vaBase+segmentSize are local to hDevice0.
       // - Accesses to vaSecondHalf..vaSecondHalf+segmentSize go via P2P to hDevice1.
       // This is valid because canAccess == ZE_TRUE for (hDevice0, hDevice1).
       :ref:`zeCommandListAppendMemoryFill`\(hCommandList0, vaBase, &pattern, sizeof(pattern),
           totalSize, nullptr, 0, nullptr);
       :ref:`zeCommandListClose`\(hCommandList0);
       :ref:`zeCommandQueueExecuteCommandLists`\(hCommandQueue0, 1, &hCommandList0, nullptr);
       :ref:`zeCommandQueueSynchronize`\(hCommandQueue0, UINT64_MAX);

       // Cleanup
       :ref:`zeVirtualMemUnmap`\(hContext, vaBase, segmentSize);
       :ref:`zeVirtualMemUnmap`\(hContext, vaSecondHalf, segmentSize);
       :ref:`zeVirtualMemFree`\(hContext, vaBase, totalSize);
       :ref:`zePhysicalMemDestroy`\(hContext, hPhysMem0);
       :ref:`zePhysicalMemDestroy`\(hContext, hPhysMem1);


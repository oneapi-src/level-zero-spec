
:orphan:

.. _ZES_extension_device_page_offline:

=========================================
 Device Memory Page Offline Extension
=========================================

.. rst-class:: ext-version

*Introduced in Level Zero version 1.22*

API
----
* Enumerations
    * :ref:`zes-device-page-offline-ext-version-t`
    * :ref:`zes-device-page-status-ext-t`
    * :ref:`zes-device-page-offline-cause-ext-t`

* Structures

    * :ref:`zes-device-page-info-ext-t`
    * :ref:`zes-device-page-offline-ext-properties-t`

* Functions

    * :ref:`zesDeviceGetMemoryPageOfflineStateExt`

Memory Page Offline Overview
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Memory page offlining is a reliability feature that allows the system to isolate faulty memory pages
from active use. When a memory page experiences errors (e.g., ECC errors), it can be marked as offline
to prevent further use.

Applications can query the maximum number of pages that can be offlined using the device properties
extension, and retrieve detailed information about every page that is offline or pending offline.

:ref:`zesDeviceGetMemoryPageOfflineStateExt` returns all such pages in a single enumeration. Each returned
:ref:`zes-device-page-info-ext-t` reports the status of that page in ``pageStatus`` and the cause for which
it was offlined in ``pageOfflineCause``, so the application filters the pages it cares about on those
members rather than through query parameters.

The following are the usage patterns for the memory page offline APIs:

* Query memory page offline properties via :ref:`zesDeviceGetProperties` using :ref:`zes-device-page-offline-ext-properties-t`
* Retrieve detailed information about offline or pending-offline memory pages
* Support for page-level granularity with addresses and sizes

The following pseudo-code demonstrates common usage patterns for the memory page offline APIs.

**Querying Maximum Offline Page Capability**

.. parsed-literal::

    // Query device properties with memory page offline extension
    :ref:`zes-device-properties-t` deviceProps = {};
    deviceProps.stype = :ref:`ZES_STRUCTURE_TYPE_DEVICE_PROPERTIES <zes-structure-type-t>`\;

    :ref:`zes-device-page-offline-ext-properties-t` memPageOfflineProps = {};
    memPageOfflineProps.stype = :ref:`ZES_STRUCTURE_TYPE_DEVICE_PAGE_OFFLINE_EXT_PROPERTIES <zes-structure-type-t>`\;
    memPageOfflineProps.pNext = nullptr;

    deviceProps.pNext = &memPageOfflineProps;

    :ref:`zesDeviceGetProperties`\(hDevice, &deviceProps);

    if (memPageOfflineProps.maxLimitOfflinePages > 0) {
        output("Memory page offline supported: max %llu pages\\n", memPageOfflineProps.maxLimitOfflinePages);
    } else {
        output("Memory page offline not supported\\n");
    }

**Enumerating Offline and Pending-Offline Pages**

.. parsed-literal::

    // Query the number of pages that are offline or pending offline
    uint64_t pageCount = 0;
    :ref:`zesDeviceGetMemoryPageOfflineStateExt`\(hDevice, &pageCount, nullptr);

    if (pageCount == 0) {
        output("No pages offline or pending offline\\n");
        return;
    }

    :ref:`zes-device-page-info-ext-t`\* pPages = (:ref:`zes-device-page-info-ext-t`\*)
        allocate(pageCount * sizeof(:ref:`zes-device-page-info-ext-t`\));

    // Initialize structures
    for (uint64_t i = 0; i < pageCount; i++) {
        pPages[i].stype = :ref:`ZES_STRUCTURE_TYPE_DEVICE_PAGE_INFO_EXT <zes-structure-type-t>`\;
        pPages[i].pNext = nullptr;
    }

    // Gather the page information
    :ref:`zesDeviceGetMemoryPageOfflineStateExt`\(hDevice, &pageCount, pPages);

    output("Pages offline or pending offline: %llu\\n", pageCount);
    for (uint64_t i = 0; i < pageCount; i++) {
        output("  Page %llu: Address=0x%llx, Size=%llu bytes, status=%u, cause=%u\\n",
               i, pPages[i].pageAddress, pPages[i].pageSize,
               pPages[i].pageStatus, pPages[i].pageOfflineCause);
    }

**Filtering the Returned Pages by Status and Cause**

.. parsed-literal::

    // Count the pages of interest, using the members reported for each page
    uint64_t offlineCount = 0;
    uint64_t pendingCount = 0;
    uint64_t dblBitEccCount = 0;

    for (uint64_t i = 0; i < pageCount; i++) {
        switch (pPages[i].pageStatus) {
        case :ref:`ZES_DEVICE_PAGE_STATUS_EXT_OFFLINE <zes-device-page-status-ext-t>`\:
            offlineCount++;
            break;
        case :ref:`ZES_DEVICE_PAGE_STATUS_EXT_PENDING_OFFLINE <zes-device-page-status-ext-t>`\:
            // These pages will be offlined after the next reset
            pendingCount++;
            break;
        default:
            // Includes values added by a later version of this extension
            break;
        }

        if (pPages[i].pageOfflineCause ==
            :ref:`ZES_DEVICE_PAGE_OFFLINE_CAUSE_EXT_DOUBLE_BIT_ECC_ERROR <zes-device-page-offline-cause-ext-t>`\) {
            dblBitEccCount++;
        }
    }

    output("Offline: %llu, pending offline: %llu\\n", offlineCount, pendingCount);
    output("Offlined due to double-bit ECC errors: %llu\\n", dblBitEccCount);

    free(pPages);

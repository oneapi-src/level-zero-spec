
:orphan:

.. _ZE_extension_igca_target:

================================================
 IGCA Target Extension
================================================

.. rst-class:: ext-version

*Introduced in Level Zero version 1.22*

API
----

* Macros

    * ZE_IGCA_TARGET_EXT_NAME

* Enumerations

    * :ref:`ze-igca-target-ext-version-t`
    * :ref:`ze-igca-feature-set-ext-flags-t`

* Structures

    * :ref:`ze-device-igca-target-ext-properties-t`
    * :ref:`ze-module-igca-target-ext-properties-t`

IGCA Target
~~~~~~~~~~~

The Intel Graphics Compute Architecture (IGCA) is a virtual architecture
that device code is compiled for. An IGCA target identifies the set of device
code features that a device supports or that a module requires. Applications
and runtimes, such as SYCL, may use it to select or generate device code
compatible with the device.

An IGCA target consists of:

- A numeric ``target``. A higher value denotes a newer IGCA target, which
  is backward compatible with all lower IGCA targets. Valid values are
  defined by the compiler toolchain, not by this specification.
- Zero or more feature sets, reported as :ref:`ze-igca-feature-set-ext-flags-t`\:
  :ref:`ZE_IGCA_FEATURE_SET_EXT_FLAG_COMPUTE <ze-igca-feature-set-ext-flags-t>` for the compute (datacenter
  graphics) feature set and :ref:`ZE_IGCA_FEATURE_SET_EXT_FLAG_RENDER <ze-igca-feature-set-ext-flags-t>` for the
  render (client graphics) feature set.
- For modules only, :ref:`ZE_IGCA_FEATURE_SET_EXT_FLAG_EXACT <ze-igca-feature-set-ext-flags-t>`\, set when the
  module uses features specific to its IGCA target. Such a module is not
  backward compatible with any other IGCA target and may only be used on a
  device reporting the same ``target``.

The IGCA target layer model is described in the
`Portable ISA (PISA) specification <https://intel.github.io/pisa/compatibility.html#layer-model>`__.

Device IGCA Target
~~~~~~~~~~~~~~~~~~

:ref:`ze-device-igca-target-ext-properties-t` is returned via the ``pNext`` member
of :ref:`ze-device-module-properties-t` from :ref:`zeDeviceGetModuleProperties`\.

- ``target`` reports the numeric IGCA target supported by the device.
- ``featureSets`` reports a bitmask of the IGCA feature sets supported by the
  device. A device may support zero or more IGCA feature sets. A device that
  reports 0 supports only the core IGCA features.
  :ref:`ZE_IGCA_FEATURE_SET_EXT_FLAG_EXACT <ze-igca-feature-set-ext-flags-t>` is never reported for a device.

Module IGCA Target
~~~~~~~~~~~~~~~~~~

:ref:`ze-module-igca-target-ext-properties-t` is returned via the ``pNext`` member
of :ref:`ze-module-properties-t` from :ref:`zeModuleGetProperties`\.

- ``target`` and ``featureSets`` report the IGCA target of the compiled
  binary. The reported IGCA target may differ from the IGCA target of the
  device, since the driver may compile the module from an IL module with a
  compatible but not identical IGCA target.
- :ref:`ZE_IGCA_FEATURE_SET_EXT_FLAG_EXACT <ze-igca-feature-set-ext-flags-t>` is set in ``featureSets`` if the module
  uses features specific to its IGCA target.
- If the module has no IGCA target, both ``target`` and ``featureSets`` are
  set to 0.

The following pseudo-code demonstrates querying the IGCA target of a device
and of a module:

.. parsed-literal::

       :ref:`ze-device-igca-target-ext-properties-t` deviceIgcaProps = {};
       deviceIgcaProps.stype = :ref:`ZE_STRUCTURE_TYPE_DEVICE_IGCA_TARGET_EXT_PROPERTIES <ze-structure-type-t>`\;
       deviceIgcaProps.pNext = nullptr;

       :ref:`ze-device-module-properties-t` deviceModuleProps = {};
       deviceModuleProps.stype = :ref:`ZE_STRUCTURE_TYPE_DEVICE_MODULE_PROPERTIES <ze-structure-type-t>`\;
       deviceModuleProps.pNext = &deviceIgcaProps;

       :ref:`zeDeviceGetModuleProperties`\(hDevice, &deviceModuleProps);

       if (deviceIgcaProps.featureSets & :ref:`ZE_IGCA_FEATURE_SET_EXT_FLAG_COMPUTE <ze-igca-feature-set-ext-flags-t>`\) {
           // device supports the compute feature set of IGCA target deviceIgcaProps.target
       }

       :ref:`ze-module-igca-target-ext-properties-t` moduleIgcaProps = {};
       moduleIgcaProps.stype = :ref:`ZE_STRUCTURE_TYPE_MODULE_IGCA_TARGET_EXT_PROPERTIES <ze-structure-type-t>`\;
       moduleIgcaProps.pNext = nullptr;

       :ref:`ze-module-properties-t` moduleProps = {};
       moduleProps.stype = :ref:`ZE_STRUCTURE_TYPE_MODULE_PROPERTIES <ze-structure-type-t>`\;
       moduleProps.pNext = &moduleIgcaProps;

       :ref:`zeModuleGetProperties`\(hModule, &moduleProps);

       if (moduleIgcaProps.featureSets & :ref:`ZE_IGCA_FEATURE_SET_EXT_FLAG_EXACT <ze-igca-feature-set-ext-flags-t>`\) {
           // select metadata built for exactly IGCA target moduleIgcaProps.target
       } else if (moduleIgcaProps.target != 0) {
           // select metadata built for IGCA target moduleIgcaProps.target or lower
       }

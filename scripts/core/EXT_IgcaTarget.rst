<%
import re
from templates import helper as th
%><%
    OneApi=tags['$OneApi']
    x=tags['$x']
    X=x.upper()
%>
:orphan:

.. _ZE_extension_igca_target:

================================================
 IGCA Target Extension
================================================

API
----

* Macros

    * ${X}_IGCA_TARGET_EXT_NAME

* Enumerations

    * ${x}_igca_target_ext_version_t
    * ${x}_igca_feature_set_ext_flags_t

* Structures

    * ${x}_device_igca_target_ext_properties_t
    * ${x}_module_igca_target_ext_properties_t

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
- Zero or more feature sets, reported as ${x}_igca_feature_set_ext_flags_t:
  ${X}_IGCA_FEATURE_SET_EXT_FLAG_COMPUTE for the compute (datacenter
  graphics) feature set and ${X}_IGCA_FEATURE_SET_EXT_FLAG_RENDER for the
  render (client graphics) feature set.
- For modules only, ${X}_IGCA_FEATURE_SET_EXT_FLAG_EXACT, set when the
  module uses features specific to its IGCA target. Such a module is not
  backward compatible with any other IGCA target and may only be used on a
  device reporting the same ``target``.

The IGCA target layer model is described in the
`Portable ISA (PISA) specification <https://intel.github.io/pisa/compatibility.html#layer-model>`__.

Device IGCA Target
~~~~~~~~~~~~~~~~~~

${x}_device_igca_target_ext_properties_t is returned via the ``pNext`` member
of ${x}_device_module_properties_t from ${x}DeviceGetModuleProperties.

- ``target`` reports the numeric IGCA target supported by the device.
- ``featureSets`` reports a bitmask of the IGCA feature sets supported by the
  device. A device may support zero or more IGCA feature sets. A device that
  reports 0 supports only the core IGCA features.
  ${X}_IGCA_FEATURE_SET_EXT_FLAG_EXACT is never reported for a device.

Module IGCA Target
~~~~~~~~~~~~~~~~~~

${x}_module_igca_target_ext_properties_t is returned via the ``pNext`` member
of ${x}_module_properties_t from ${x}ModuleGetProperties.

- ``target`` and ``featureSets`` report the IGCA target of the compiled
  binary. The reported IGCA target may differ from the IGCA target of the
  device, since the driver may compile the module from an IL module with a
  compatible but not identical IGCA target.
- ${X}_IGCA_FEATURE_SET_EXT_FLAG_EXACT is set in ``featureSets`` if the module
  uses features specific to its IGCA target.
- If the module has no IGCA target, both ``target`` and ``featureSets`` are
  set to 0.

The following pseudo-code demonstrates querying the IGCA target of a device
and of a module:

.. parsed-literal::

       ${x}_device_igca_target_ext_properties_t deviceIgcaProps = {};
       deviceIgcaProps.stype = ${X}_STRUCTURE_TYPE_DEVICE_IGCA_TARGET_EXT_PROPERTIES;
       deviceIgcaProps.pNext = nullptr;

       ${x}_device_module_properties_t deviceModuleProps = {};
       deviceModuleProps.stype = ${X}_STRUCTURE_TYPE_DEVICE_MODULE_PROPERTIES;
       deviceModuleProps.pNext = &deviceIgcaProps;

       ${x}DeviceGetModuleProperties(hDevice, &deviceModuleProps);

       if (deviceIgcaProps.featureSets & ${X}_IGCA_FEATURE_SET_EXT_FLAG_COMPUTE) {
           // device supports the compute feature set of IGCA target deviceIgcaProps.target
       }

       ${x}_module_igca_target_ext_properties_t moduleIgcaProps = {};
       moduleIgcaProps.stype = ${X}_STRUCTURE_TYPE_MODULE_IGCA_TARGET_EXT_PROPERTIES;
       moduleIgcaProps.pNext = nullptr;

       ${x}_module_properties_t moduleProps = {};
       moduleProps.stype = ${X}_STRUCTURE_TYPE_MODULE_PROPERTIES;
       moduleProps.pNext = &moduleIgcaProps;

       ${x}ModuleGetProperties(hModule, &moduleProps);

       if (moduleIgcaProps.featureSets & ${X}_IGCA_FEATURE_SET_EXT_FLAG_EXACT) {
           // select metadata built for exactly IGCA target moduleIgcaProps.target
       } else if (moduleIgcaProps.target != 0) {
           // select metadata built for IGCA target moduleIgcaProps.target or lower
       }

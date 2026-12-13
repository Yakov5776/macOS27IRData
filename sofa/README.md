# SOFA coefficient banks

All eleven files are generated from the original IRs with `tools/ir2sofa.py` using an IDA-verified mapping. They use GeneralFIR, SOFA azimuth handedness, renderer coefficient scaling, additional delays, and custom AppleCoordinates/AppleStoredDelay fields.

These preserve filter banks, not a complete spatial renderer or a fabricated physical measurement setup. Consumers of SEIR must retain its InputChannel coordinate. The original metadata and source SHA-256 are embedded. Regenerate from the repository root with:

```powershell
Get-ChildItem *.ir | ForEach-Object { py tools/ir2sofa.py $_.FullName sofa }
```

For SEIR, use AppleCoordinates to recover the original three-axis grid. The exporter copies the stored Elevation values (0 through 180) directly to SourcePosition and wraps the sign-reversed azimuth modulo 360, so the 0 and 360 endpoints coincide there. The mapping preserves the raw axes in AppleCoordinates. The physical interpretation of SEIR elevation and its native rendering route remain unverified. [IR inventory](../research/ir-inventory.md) and [exporter](../tools/ir2sofa.py)

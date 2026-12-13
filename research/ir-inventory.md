# IR inventory

All are 48,000 Hz, int16 coefficients, float32 stored delays. Every record was decoded and checked for finite values; exact payload sizes match. A dash indicates that the metadata key is absent.

| File | Records | Channels | Taps/channel | Axes in storage order | Baked delay | Modeling delay (samples) |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| BRIR_APAC_BCM.ir | 72 | 2 | 1536 | Azimuth | 1 | - |
| BRIR_FT.ir | 72 | 2 | 768 | Azimuth | 1 | - |
| BRIR_General_2026.ir | 72 | 2 | 1536 | Azimuth | 1 | - |
| BRIR_Movie_2026.ir | 72 | 2 | 1024 | Azimuth | 1 | - |
| HRIR_General.ir | 2842 | 2 | 128 | Elevation, Azimuth | 1 | 48 |
| HRIR_Movie.ir | 2842 | 2 | 64 | Elevation, Azimuth | - | - |
| Reverb_APAC_BCM.ir | 1 | 2 | 8192 | Azimuth | 1 | - |
| Reverb_FT.ir | 1 | 2 | 3072 | Azimuth | 1 | - |
| Reverb_General_2026.ir | 1 | 2 | 8192 | Azimuth | 1 | - |
| Reverb_Movie_2026.ir | 1 | 2 | 16384 | Azimuth | 1 | - |
| SEIR_APAC_BCM.ir | 380 | 1 | 1024 | Elevation, Azimuth, InputChannel | - | - |

Only HRIR_Movie has nonzero serialized delay values. The other ten banks contain an explicit float32 zero after every channel's taps. All four BRIR banks span azimuths 0 through 355 in 5-degree steps. Each Reverb bank contains a single stereo record at azimuth 0.

SEIR stores 10 Elevation values (0 through 180), 19 Azimuth values (0 through 360), and InputChannel values 1 and 2. Both angular axes step by 20. This gives 380 records, including the two azimuth endpoints. Its UserData contains SourceExtentFilterDelay = 0 and SourceExtentSizeWeight = 0.4.

## Relationships between banks

`BRIR_APAC_BCM.ir` and `BRIR_General_2026.ir` are identical from the first header byte through the last delay field. Both hash to SHA-256 `dd500038564afe129ad76ea371e06dadce5800a99680f5c2caaf1d0f2dc43ad3`. Their corresponding Reverb banks have the same dimensions but different coefficient data. The duplicate early bank alone cannot establish an identical acoustic result.

The General and Movie HRIRs store the same 2,842 coordinate tuples in the same order. Their decoded `TriangulationData` and `ExtendedMetadata` dictionaries also match, including the vertex indices, bin data, and spherical grid metadata. This lets a reader compare the two categories at a given record index directly. Apply each bank's own coefficient scale and delay policy when comparing amplitudes or timing. [Reproducible comparisons](../tools/verify_archive.py)

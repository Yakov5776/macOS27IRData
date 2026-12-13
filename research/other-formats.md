# Related binary formats in the research project

This archive now includes AU presets and the extracted Scotty table package in addition to IRs. Other researched streams are indexed here without confusing them with interchangeable IR file types.

## SCTYTB01 (included)

`tables/scotty-tables.bin` is a **project-defined** extraction wrapper:

| Offset | Bytes | Contents |
| ---: | ---: | --- |
| 0 | 8 | ASCII SCTYTB01 |
| 8 | 29,484 | 91 rows x 81 columns little-endian float32 front steering table |
| 29,492 | 29,484 | 91 rows x 81 columns little-endian float32 surround steering table |
| 58,976 | 24 | Six little-endian uint32 allpass delays: 105,116,17,117,81,13 |

The package is 59,000 bytes. Within either table, phase selects the row and ratio selects the column. The float at a given pair starts at `table_offset + 4 * (81 * phase_index + ratio_index)`. The portable lookup maps phase 0 through pi to rows 0 through 90 and normalized ratio 0 through 1 to columns 0 through 80. It builds a center table at setup from preset parameters. The package stores only front and surround tables. [Scotty table setup and lookup](https://github.com/Yakov5776/win-airpods-spatial/blob/03050054313fc049d47621ba6f4c82ceb94aa726/audio/scotty/scotty_stft_upmixer.cpp)

The extraction manifest records the ARM64 addresses for the front table (0x557578), surround table (0x55E8A4), and delay table (0x55755C), alongside SHA-256 hashes of the source binary and derived package. [Extraction manifest](https://github.com/Yakov5776/win-airpods-spatial/blob/03050054313fc049d47621ba6f4c82ceb94aa726/audio/assets/apple-native/manifest.json)

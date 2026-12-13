# Scotty and the headphone signal path

A stereo recording supplies two signals. A headphone renderer can place those signals at two virtual speakers using only a pair of directional filters per speaker. Apple's reconstructed spatialized-stereo route does something extra. Its Scotty Audio Unit (`aufx/scty`) estimates how much of the mix to send to virtual left, right, center, and surround speakers, with a separate bass feed when enabled. The 3D mixer (`aumx/3dem`) then renders those feeds to the listener's two ears. This division explains why an HRIR export alone cannot reproduce the spatialized-stereo effect.

```text
Stereo PCM  ──► Scotty upmixer ──► derived 5.1 feeds ──┐
                                                     ├──► 3D mixer ──► two ear signals
Multichannel PCM with assigned speaker channels ─────┘
```

Scotty is needed to reproduce the *derived speaker feeds* in this stereo route. For a discrete 5.1 mix, the producer has already supplied a center and surrounds. The reconstructed multichannel path preserves those channel assignments and enters at the mixer. For object-based content, a decoder and object renderer can first place audio into a target speaker layout using authored position metadata. Scotty works from the stereo waveform alone. Many different original scenes can produce the same stereo mix, so its channel assignments are estimates.

## What Scotty hears in a stereo pair

Imagine a dry vocal mixed equally into left and right, with a reverberant tail that differs between the channels. In a frequency band dominated by the vocal, the two waveforms agree in level and phase. That favors center extraction. In a band dominated by the tail, one waveform is a poorer predictor of the other. That can supply the ambient surround feeds. A guitar mixed hard left has a different signature again: most of the power is on the left. These decisions operate on overlapping frequency bands. A vocal and a guitar occupying the same band influence the same decision.

1. **Measure level and phase.** At 48 kHz the reconstructed processor analyzes 2,048 samples at a time, advancing by 1,024 samples. A square-root Hann window and a short-time Fourier transform give a complex spectrum for each input. Scotty measures left power, right power, and complex cross-power (`conj(L) × R`). It smooths these measurements across neighboring frequencies and successive frames so one transient bin cannot instantly redirect a whole channel.
2. **Estimate the ambient component.** The two powers and the cross-power form a two-by-two covariance matrix. Scotty uses its smaller eigenvalue as an ambient-power estimate. For identical left and right signals the ideal estimate is zero. For equally powerful, uncorrelated signals it equals the power of either channel. The extractor also uses coherence and a preset-controlled crossfeed term to construct separate left and right ambient signals. This is why “send left minus right to the back” misses part of the algorithm: two exact polarity inverses are highly correlated and also give a zero ideal ambient-power estimate.
3. **Steer the direct component.** Relative left/right power and the magnitude of the interchannel phase angle select steering gains. A balanced in-phase signal and a balanced opposite-phase signal have the same power ratio but select different phase rows. The package supplies front and surround tables. General builds its center steering curve from preset parameters. Movie instead estimates a common component from the front pair, gates it by phase agreement, subtracts it from both fronts, and sends it to center. The gains are smoothed before synthesis. [Steering table layout](other-formats.md)
4. **Assemble the speaker feeds.** Inverse transforms and overlap-add return the steered signals to the time domain. The processor has eight internal slots. Four carry front left, front right, center, and the LFE slot. The other four carry steered surround left/right and ambient left/right. After allpass processing, shelf filtering, and surround gain, the adapter adds each ambient signal to its corresponding surround. That produces six speaker feeds. When bass extraction is enabled, a separate crossover supplies the delayed LFE signal.

## What General and Movie change

These are values in the two archived stereo presets. The IDs are scoped to Scotty's global parameter group. The interpretations describe the reconstructed 48 kHz branch. [General preset decode](aufx-scty-appl-headphone-general-stereo.json) · [Movie preset decode](aufx-scty-appl-headphone-movie-stereo.json)

| Control (parameter ID) | General | Movie | Consequence |
| --- | ---: | ---: | --- |
| Direct surround steering (3) | 0 | 2 | Movie enables the surround lookup. General still has ambient surround feeds. |
| Ambience amount (12) | 0.5 | 0.8 | Movie applies a larger extraction factor. The audible rear level also depends on the input and the downstream mixer. |
| Common-center extraction (29, 30) | Off, 75% stored | On, 100% | Movie applies its phase-gated center extractor. General uses its center steering curve. |
| Surround high-shelf gain (25) | 0 dB | −4.5 dB | Movie attenuates the upper surround spectrum with a shelf designed at 7 kHz. Both presets apply +3 dB surround gain (31). |
| Crossover mode and frequency (4, 27) | 2, 80 Hz | 0, 160 Hz | General splits out low frequencies. Movie bypasses the crossover, so its stored 160 Hz setting is inactive. |
| LFE enable and gain (32, 33) | On, +6 dB | Off, 0 dB | General sums the two low bands with a factor of √0.1 and the preset gain. Movie's generated LFE feed is silent. Its bass stays in the full-band inputs. |

## From six speaker feeds to two ears

**Speaker placement.** The mixer assigns a direction and gain to each labeled speaker feed. The original input layout matters even after upmixing. For example, General stereo places the front pair at −49° and +49°, while General multichannel uses −36° and +36°. In tracked playback the renderer updates directions relative to the listener's head. Scotty can keep generating the same speaker feeds as the listener turns. [Mixer properties and routing](aupreset.md)

**Direct sound.** For a directional speaker, the mixer selects nearby directions in the HRIR mesh and interpolates a filter for each ear. The two filtered signals carry the level, spectral, and timing differences associated with that speaker direction. General carries its directional delay in its coefficients. Movie also requires the stored fractional per-ear delay. The zero-distance LFE feed takes a separate internalized path. The mixer's 150 Hz LFE low-pass is downstream of Scotty's optional bass crossover. [IR scaling and timing](../SPEC.md#scaling-and-timing) · [Mixer properties](aupreset.md)

**Room sound.** Each directional feed can also excite early reflections using a directional BRIR. Channel sends for the late tail are decorrelated and summed into a shared stereo Reverb bank. This explains how a single late-reverb record can serve many virtual speakers. The mixer balances the direct and room paths using the preset's direct-to-reverberant ratio and channel adjustments, then aligns their timing. A surround feed from Scotty is already a speaker signal and can itself excite the simulated room. [Room windows and alignment](../SPEC.md#applying-the-general-and-movie-banks)

**Playback level.** On the traced AudioQueue route that enables spatial dynamics, the two ear signals pass through pre-gain, the loudness normalizer, the ControlFreak limiter, and post-gain. The normalizer measures level over time and adjusts gain. The limiter detects peaks across both ears and applies linked gain reduction with lookahead. Host pre-gain changes the level reaching both detectors, so the final output also depends on the active route and volume. [Dynamics presets and host conditions](aupreset.md#how-the-reconstructed-mixer-uses-these-values)

## Evidence and scope

The public preset decodes show the serialized values. The signal flow and parameter meanings above come from reconstruction of the analyzed ARM64 AudioDSP branch. Useful locations in that build include Scotty block processing at `0x437B30`, spectral processing at `0x438884`, common-center extraction at `0x43A7D8`, steering lookup at `0x43AFA4`, and AU output mapping at `0x4AD23C`. The listening examples illustrate the math. Sample-for-sample agreement with an Apple playback capture remains unverified.
